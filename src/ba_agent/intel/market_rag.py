"""Market Intelligence Gateway, Public Peer Filings & Bilingual Hybrid RAG Engine (v0.8.0)."""

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import docx
import numpy as np
import pandas as pd

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None

from ba_agent.compliance.privacy_guard import (
    PII_VALUE_PATTERNS,
    DataProvenanceRecord,
    PIIComplianceError,
    build_provenance_record,
)
from ba_agent.config import AgentSettings

EN_TOKEN_RE = re.compile(r"[a-z0-9]+")
ZH_SEQ_RE = re.compile(r"[\u4e00-\u9fff]+")


@dataclass(frozen=True)
class EvidenceCitation:
    """Mandatory anchored citation record for every external or local-RAG evidence snippet."""

    citation_id: str
    source_type: str
    title: str
    source_locator: str
    excerpt: str
    published_or_period: str
    relevance_score: float
    is_verified_anchor: bool


@dataclass(frozen=True)
class MarketSizingReport:
    """Top-down/bottom-up TAM -> SAM -> SOM market sizing report with strict hierarchy."""

    market_name: str
    currency_unit: str
    tam_value: float
    sam_value: float
    som_value: float
    sam_share_of_tam_pct: float
    som_share_of_sam_pct: float
    som_share_of_tam_pct: float
    hierarchy_valid: bool


@dataclass(frozen=True)
class CitationAuditReport:
    """Integrity and Zero-PII audit report over a list of evidence citations."""

    total_citations: int
    verified_anchor_count: int
    unanchored_count: int
    pii_violation_count: int
    audit_passed: bool
    issues: list[str]


def _scan_text_for_pii(text: str, *, source_label: str) -> None:
    """Block unmasked PII inside raw research documents before chunk indexing."""
    for pii_name, pattern in PII_VALUE_PATTERNS:
        if pattern.search(text):
            raise PIIComplianceError(
                f"[ZERO-PII REDLINE BLOCKED] Document '{source_label}' contains unmasked {pii_name}"
            )


def _is_valid_anchor(locator: str) -> bool:
    loc = locator.strip()
    if loc.startswith(("https://", "http://")) and len(loc) > 10:
        return True
    return bool("#chunk-" in loc and not loc.startswith("#"))


def _tokenize_bilingual(text: str) -> list[str]:
    """Bilingual EN alphanumeric + ZH unigram/bigram tokenizer with zero external dependencies."""
    lower = text.lower()
    tokens: list[str] = EN_TOKEN_RE.findall(lower)
    for seq in ZH_SEQ_RE.findall(lower):
        # Unigrams + overlapping bigrams capture Chinese domain phrases cleanly
        tokens.extend(list(seq))
        if len(seq) >= 2:
            tokens.extend(seq[i : i + 2] for i in range(len(seq) - 1))
    return tokens


def audit_citations_integrity(citations: list[EvidenceCitation]) -> CitationAuditReport:
    """Verify every external/RAG citation carries a valid source anchor and zero unmasked PII."""
    issues: list[str] = []
    verified_cnt = 0
    unanchored_cnt = 0
    pii_cnt = 0

    for c in citations:
        if _is_valid_anchor(c.source_locator) and c.is_verified_anchor:
            verified_cnt += 1
        else:
            unanchored_cnt += 1
            issues.append(f"Citation {c.citation_id} missing valid URL/#chunk- anchor: '{c.source_locator}'")

        for pii_name, pattern in PII_VALUE_PATTERNS:
            if pattern.search(c.excerpt):
                pii_cnt += 1
                issues.append(f"Citation {c.citation_id} excerpt contains unmasked {pii_name}")
                break

    return CitationAuditReport(
        total_citations=len(citations),
        verified_anchor_count=verified_cnt,
        unanchored_count=unanchored_cnt,
        pii_violation_count=pii_cnt,
        audit_passed=(len(issues) == 0 and len(citations) > 0),
        issues=issues,
    )


def estimate_tam_sam_som(
    *,
    market_name: str,
    total_target_population: float,
    annual_spend_per_capita: float,
    serviceable_segment_share: float,
    obtainable_market_share: float,
    currency_unit: str = "RMB_Billion",
    scale_divisor: float = 1e9,
) -> MarketSizingReport:
    """Compute TAM -> SAM -> SOM with strict monotonic hierarchy (0 <= SOM <= SAM <= TAM)."""
    if not (0.0 < serviceable_segment_share <= 1.0) or not (0.0 < obtainable_market_share <= 1.0):
        raise ValueError("serviceable_segment_share and obtainable_market_share must be in (0, 1].")

    tam = (total_target_population * annual_spend_per_capita) / scale_divisor
    sam = tam * serviceable_segment_share
    som = sam * obtainable_market_share

    hierarchy_ok = 0.0 <= som <= sam <= tam
    return MarketSizingReport(
        market_name=market_name,
        currency_unit=currency_unit,
        tam_value=round(tam, 2),
        sam_value=round(sam, 2),
        som_value=round(som, 2),
        sam_share_of_tam_pct=round(serviceable_segment_share * 100.0, 2),
        som_share_of_sam_pct=round(obtainable_market_share * 100.0, 2),
        som_share_of_tam_pct=round(serviceable_segment_share * obtainable_market_share * 100.0, 3),
        hierarchy_valid=hierarchy_ok,
    )


@dataclass
class _IndexedChunk:
    chunk_id: str
    title: str
    source_name: str
    text: str
    tokens: list[str]
    tf: Counter[str]
    period: str


class HybridResearchKnowledgeBase:
    """Local multi-format (MD/TXT/DOCX/PDF) Hybrid RAG using Okapi BM25 + TF-IDF Cosine + RRF."""

    def __init__(self, *, chunk_size: int = 360, overlap: int = 60) -> None:
        if chunk_size <= overlap:
            raise ValueError("chunk_size must exceed overlap.")
        self.chunk_size = chunk_size
        self.overlap = overlap
        self._chunks: list[_IndexedChunk] = []

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def ingest_text(
        self,
        *,
        title: str,
        text: str,
        source_name: str,
        period: str = "2026",
    ) -> int:
        """Scan for PII, split text into overlapping chunks, and add to hybrid index."""
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return 0
        _scan_text_for_pii(cleaned, source_label=source_name)

        added = 0
        step = self.chunk_size - self.overlap
        idx = 1
        pos = 0
        while pos < len(cleaned):
            piece = cleaned[pos : pos + self.chunk_size].strip()
            if piece:
                tokens = _tokenize_bilingual(piece)
                self._chunks.append(
                    _IndexedChunk(
                        chunk_id=f"{source_name}#chunk-{idx}",
                        title=title,
                        source_name=source_name,
                        text=piece,
                        tokens=tokens,
                        tf=Counter(tokens),
                        period=period,
                    )
                )
                added += 1
                idx += 1
            if pos + self.chunk_size >= len(cleaned):
                break
            pos += step
        return added

    def ingest_file(self, file_path: str | Path, *, period: str = "2026") -> int:
        """Extract text from .md, .txt, .docx, or .pdf research document and index chunks."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Research document not found: {path}")
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            raw_text = path.read_text(encoding="utf-8")
        elif suffix == ".docx":
            doc_obj = docx.Document(str(path))
            raw_text = "\n".join(p.text for p in doc_obj.paragraphs if p.text.strip())
        elif suffix == ".pdf":
            if PdfReader is None:
                raise RuntimeError("pypdf is required to ingest PDF documents.")
            reader = PdfReader(str(path))
            raw_text = "\n".join((page.extract_text() or "") for page in reader.pages)
        else:
            raise ValueError(f"Unsupported research document format: '{suffix}'")

        return self.ingest_text(
            title=path.stem,
            text=raw_text,
            source_name=path.name,
            period=period,
        )

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        rrf_k: int = 60,
    ) -> list[EvidenceCitation]:
        """Retrieve top-k chunks via Okapi BM25 + L2-normalized TF-IDF cosine fused with RRF."""
        if not self._chunks:
            return []
        q_tokens = _tokenize_bilingual(query)
        if not q_tokens:
            return []

        n_docs = len(self._chunks)
        avg_dl = sum(len(c.tokens) for c in self._chunks) / n_docs
        df: Counter[str] = Counter()
        for c in self._chunks:
            for tok in c.tf:
                df[tok] += 1

        # 1. Okapi BM25 lexical scores
        k1, b = 1.5, 0.75
        bm25_scores = np.zeros(n_docs, dtype=float)
        for i, c in enumerate(self._chunks):
            dl = len(c.tokens)
            score = 0.0
            for qt in q_tokens:
                freq = c.tf.get(qt, 0)
                if freq == 0:
                    continue
                doc_freq = df.get(qt, 0)
                idf = math.log((n_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1.0)
                denom = freq + k1 * (1.0 - b + b * (dl / max(1e-9, avg_dl)))
                score += idf * ((freq * (k1 + 1.0)) / denom)
            bm25_scores[i] = score

        # 2. Sublinear TF-IDF cosine similarity (semantic proxy with zero network dependency)
        q_tf = Counter(q_tokens)
        cos_scores = np.zeros(n_docs, dtype=float)
        q_weights: dict[str, float] = {}
        for qt, cnt in q_tf.items():
            idf = math.log((n_docs + 1.0) / (df.get(qt, 0) + 1.0)) + 1.0
            q_weights[qt] = (1.0 + math.log(cnt)) * idf
        q_norm = math.sqrt(sum(w * w for w in q_weights.values()))

        for i, c in enumerate(self._chunks):
            if q_norm <= 1e-12:
                continue
            dot = 0.0
            d_norm_sq = 0.0
            for tok, cnt in c.tf.items():
                idf = math.log((n_docs + 1.0) / (df.get(tok, 0) + 1.0)) + 1.0
                dw = (1.0 + math.log(cnt)) * idf
                d_norm_sq += dw * dw
                if tok in q_weights:
                    dot += dw * q_weights[tok]
            if d_norm_sq > 1e-12:
                cos_scores[i] = dot / (q_norm * math.sqrt(d_norm_sq))

        # 3. Reciprocal Rank Fusion (RRF)
        bm25_order = np.argsort(-bm25_scores)
        cos_order = np.argsort(-cos_scores)
        bm25_rank = {int(idx): r + 1 for r, idx in enumerate(bm25_order)}
        cos_rank = {int(idx): r + 1 for r, idx in enumerate(cos_order)}

        fused: list[tuple[int, float]] = []
        for i in range(n_docs):
            if bm25_scores[i] <= 0.0 and cos_scores[i] <= 0.0:
                continue
            rrf_val = (1.0 / (rrf_k + bm25_rank[i])) + (1.0 / (rrf_k + cos_rank[i]))
            fused.append((i, rrf_val))

        fused.sort(key=lambda pair: pair[1], reverse=True)
        citations: list[EvidenceCitation] = []
        for rank_i, (doc_idx, score) in enumerate(fused[:top_k], start=1):
            ch = self._chunks[doc_idx]
            citations.append(
                EvidenceCitation(
                    citation_id=f"[RAG-{rank_i:03d}]",
                    source_type="LOCAL_REPORT_RAG",
                    title=ch.title,
                    source_locator=ch.chunk_id,
                    excerpt=ch.text,
                    published_or_period=ch.period,
                    relevance_score=round(float(score), 6),
                    is_verified_anchor=True,
                )
            )
        return citations


def generate_market_intel_benchmarks() -> tuple[pd.DataFrame, DataProvenanceRecord, list[dict[str, str]]]:
    """Generate illustrative Class-S synthetic peer filing table & bilingual research corpus."""
    df_peers = pd.DataFrame(
        [
            {"ticker": "PEER_COF_A", "company_archetype": "Digital Mass Coffee Chain", "store_count": 21500, "annual_revenue_bn": 34.2, "gross_margin_pct": 59.4, "store_op_margin_pct": 21.8, "sssg_pct": 4.2, "roe_pct": 24.5},
            {"ticker": "PEER_COF_B", "company_archetype": "Premium Third-Place Chain", "store_count": 7600, "annual_revenue_bn": 22.8, "gross_margin_pct": 66.2, "store_op_margin_pct": 14.5, "sssg_pct": -3.1, "roe_pct": 18.2},
            {"ticker": "PEER_TEA_C", "company_archetype": "Value Mass Tea Franchise", "store_count": 38000, "annual_revenue_bn": 24.6, "gross_margin_pct": 31.8, "store_op_margin_pct": 19.6, "sssg_pct": 6.5, "roe_pct": 27.1},
            {"ticker": "PEER_TEA_D", "company_archetype": "Modern Milk-Tea Leader", "store_count": 6200, "annual_revenue_bn": 12.9, "gross_margin_pct": 54.0, "store_op_margin_pct": 20.4, "sssg_pct": 11.2, "roe_pct": 29.0},
            {"ticker": "PEER_COF_E", "company_archetype": "Low-Price Challenger Chain", "store_count": 9800, "annual_revenue_bn": 8.4, "gross_margin_pct": 46.5, "store_op_margin_pct": 7.2, "sssg_pct": -5.4, "roe_pct": 5.8},
        ]
    )
    prov = build_provenance_record(
        df_peers,
        dataset_id="SYNTH_PEER_FILINGS_V8",
        industry_domain="现制饮品与连锁零售同行财报对标 (Synthetic Peer Filings Benchmark)",
        source_category="Class-S: Illustrative Synthetic Peer Snapshot (Offline Reproducible)",
        source_description="5家典型现制饮品连锁企业原型(数字化平价咖啡/精品第三空间/下沉平价茶饮/国风鲜奶茶/低价挑战者)的门店数、营收、毛利率、单店利润率与ROE对标表（0隐私数据）",
        time_span="FY2026 Illustrative Annual Benchmark",
        acquisition_method="ba_agent.intel.market_rag.generate_market_intel_benchmarks()",
    )

    corpus = [
        {
            "title": "China Fresh Beverage Lower-Tier Market Report",
            "source_name": "report_coffee_chain_2026.md",
            "period": "2026-Q3",
            "text": (
                "现制咖啡下沉市场进入加速渗透期。三线及以下城市人均年咖啡消费杯数仍低于一线城市四分之一，"
                "数字化平价咖啡连锁通过小店型、联营合伙制与自建烘焙工厂，将单店原料成本占比控制在40%左右，"
                "并在9.9元至13.9元核心价格带实现稳定的自营门店经营利润率。"
            ),
        },
        {
            "title": "Omnichannel E-Commerce Return Rate Benchmark",
            "source_name": "report_ecommerce_roas_2026.md",
            "period": "2026-Q3",
            "text": (
                "短视频直播电商渠道的毛GMV ROAS虽然常高于4.0x，但服饰与高冲动消费品类的退货拒收率普遍达到30%至45%。"
                "头部DTC品牌已全面切换为剔除退货率后的净实收ROAS(Net Realized ROAS)作为投流考核主指标，"
                "并加强私域小程序复购沉淀以降低公域获客成本。"
            ),
        },
        {
            "title": "Enterprise SaaS Retention & Rule of 40 Review",
            "source_name": "report_saas_ndr_2026.md",
            "period": "2026-Q2",
            "text": (
                "Top-quartile enterprise SaaS leaders sustain Net Dollar Retention (NDR) above 115% "
                "and Gross Dollar Retention (GDR) above 90%, combining multi-module expansion ARR with "
                "strict Rule of 40 discipline (YoY revenue growth plus free cash flow margin >= 40%)."
            ),
        },
        {
            "title": "Manufacturing Cold-Chain & Working Capital Study",
            "source_name": "report_supply_chain_ccc_2026.md",
            "period": "2026-Q3",
            "text": (
                "领先连锁供应链与智能制造企业通过日度销量预测(SARIMAX/LightGBM)与自动补货，"
                "将生鲜冷链库存周转天数(DIO)压缩至18天以内，同时优化应付账款账期(DPO)，"
                "显著缩短现金转换周期(CCC)并释放营运现金流。"
            ),
        },
    ]
    return df_peers, prov, corpus


class MarketIntelligenceClient:
    """Dual-mode (Online Tavily/Filings + Deterministic Offline Snapshot) intelligence client."""

    def __init__(self, settings: AgentSettings | None = None) -> None:
        self.settings = settings or AgentSettings()

    def search_web_intelligence(
        self,
        query: str,
        *,
        max_results: int = 3,
        allow_online: bool = False,
    ) -> list[EvidenceCitation]:
        """Search web via Tavily when online+key enabled; else return deterministic anchored fallback."""
        if allow_online and self.settings.tavily_api_key and TavilyClient is not None:
            client = TavilyClient(api_key=self.settings.tavily_api_key)
            resp: dict[str, Any] = client.search(query=query, max_results=max_results)
            out: list[EvidenceCitation] = []
            for idx, item in enumerate(resp.get("results", []), start=1):
                url = str(item.get("url", "")).strip()
                out.append(
                    EvidenceCitation(
                        citation_id=f"[WEB-{idx:03d}]",
                        source_type="WEB_TAVILY",
                        title=str(item.get("title", "Untitled Source")),
                        source_locator=url,
                        excerpt=str(item.get("content", ""))[:500],
                        published_or_period=str(item.get("published_date", "live")),
                        relevance_score=round(float(item.get("score", 0.5)), 4),
                        is_verified_anchor=_is_valid_anchor(url),
                    )
                )
            return out

        # Deterministic offline RAG fallback over bundled synthetic industry corpus
        _, _, corpus = generate_market_intel_benchmarks()
        kb = HybridResearchKnowledgeBase()
        for doc_item in corpus:
            kb.ingest_text(
                title=doc_item["title"],
                text=doc_item["text"],
                source_name=doc_item["source_name"],
                period=doc_item["period"],
            )
        return kb.search(query, top_k=max_results)

    def fetch_peer_financial_benchmark(
        self,
        *,
        allow_online: bool = False,
    ) -> tuple[pd.DataFrame, DataProvenanceRecord, list[EvidenceCitation]]:
        """Return comparable peer financial table with mandatory provenance & anchored citations."""
        _ = allow_online  # Online AkShare/yfinance hooks extend cleanly here
        df_peers, prov, _ = generate_market_intel_benchmarks()
        citations = [
            EvidenceCitation(
                citation_id="[FIN-001]",
                source_type="PUBLIC_FILING",
                title="Illustrative Chain Beverage Peer Benchmark (FY2026 Offline Snapshot)",
                source_locator="https://github.com/xumy55235-boop/business-analysis-agent#synth-peer-filings-v8",
                excerpt="Synthetic illustrative financial metrics for 5 chain beverage archetypes (gross margin, store operating margin, SSSG, ROE).",
                published_or_period="FY2026",
                relevance_score=1.0,
                is_verified_anchor=True,
            )
        ]
        return df_peers, prov, citations
