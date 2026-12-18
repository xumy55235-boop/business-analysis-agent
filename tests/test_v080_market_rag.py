"""v0.8.0 Market Intelligence, Peer Filings & Bilingual Hybrid RAG Test Suite (TC-RAG-035 .. TC-RAG-038)."""

from pathlib import Path

import docx
import pytest

from ba_agent.agents.code_act_pipeline import CodeActBusinessAgent, TableInputSpec
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.intel.market_rag import (
    EvidenceCitation,
    HybridResearchKnowledgeBase,
    MarketIntelligenceClient,
    audit_citations_integrity,
    estimate_tam_sam_som,
    generate_market_intel_benchmarks,
)


def test_tc_rag_035_hybrid_rag_bilingual_bm25_and_pii_block() -> None:
    """TC-RAG-035: Verify bilingual ZH/EN BM25+TF-IDF+RRF retrieval and PII document rejection."""
    _, prov, corpus = generate_market_intel_benchmarks()
    assert prov.pii_scan_passed is True

    kb = HybridResearchKnowledgeBase(chunk_size=260, overlap=40)
    for item in corpus:
        added = kb.ingest_text(
            title=item["title"],
            text=item["text"],
            source_name=item["source_name"],
            period=item["period"],
        )
        assert added >= 1
    assert kb.chunk_count >= 4

    # Chinese query must rank the coffee lower-tier market report #1
    zh_hits = kb.search("现制咖啡下沉市场 自营门店经营利润率", top_k=2)
    assert len(zh_hits) == 2
    assert "report_coffee_chain_2026.md#chunk-" in zh_hits[0].source_locator
    assert zh_hits[0].is_verified_anchor is True

    # English query must rank the SaaS NDR report #1
    en_hits = kb.search("enterprise SaaS Net Dollar Retention NDR Rule of 40", top_k=2)
    assert len(en_hits) == 2
    assert "report_saas_ndr_2026.md#chunk-" in en_hits[0].source_locator

    # Unmasked PII inside an ingested research report must be hard-blocked
    with pytest.raises(PIIComplianceError, match="ZERO-PII REDLINE BLOCKED"):
        kb.ingest_text(
            title="Leaked Internal Memo",
            text="请联系华东区负责人，手机号 13812345678 获取未公开门店底稿。",
            source_name="leaked_memo.md",
        )


def test_tc_rag_036_multiformat_docx_md_ingestion(tmp_path: Path) -> None:
    """TC-RAG-036: Ingest .md, .txt, and native .docx commercial reports and retrieve across files."""
    md_file = tmp_path / "cold_chain_note.md"
    md_file.write_text(
        "# Cold Chain\n生鲜冷链自动补货系统将鲜奶库存周转天数 DIO 压缩至 16 天。",
        encoding="utf-8",
    )

    txt_file = tmp_path / "coupon_policy.txt"
    txt_file.write_text(
        "下午茶时段定向满减券核销率达到 41.5%，有效避开早高峰满负荷产能。",
        encoding="utf-8",
    )

    docx_file = tmp_path / "board_brief_2026.docx"
    d = docx.Document()
    d.add_paragraph("董事会决议：2027年联营合伙门店扩张目标重点聚焦三线及以下县域商圈。")
    d.save(str(docx_file))

    kb = HybridResearchKnowledgeBase()
    assert kb.ingest_file(md_file) == 1
    assert kb.ingest_file(txt_file) == 1
    assert kb.ingest_file(docx_file) == 1

    hits = kb.search("董事会 县域商圈 联营合伙门店", top_k=1)
    assert len(hits) == 1
    assert hits[0].source_locator == "board_brief_2026.docx#chunk-1"


def test_tc_rag_037_peer_benchmark_tam_sam_som_and_citation_audit() -> None:
    """TC-RAG-037: Verify peer filings snapshot, TAM/SAM/SOM hierarchy & citation anchor auditor."""
    client = MarketIntelligenceClient()
    df_peers, prov, citations = client.fetch_peer_financial_benchmark(allow_online=False)
    assert len(df_peers) == 5 and prov.pii_scan_passed is True
    assert audit_citations_integrity(citations).audit_passed is True

    sizing = estimate_tam_sam_som(
        market_name="China Freshly-Made Coffee & Tea",
        total_target_population=1_400_000_000,
        annual_spend_per_capita=320.0,
        serviceable_segment_share=0.55,
        obtainable_market_share=0.14,
    )
    assert sizing.hierarchy_valid is True
    assert sizing.tam_value == 448.0
    assert sizing.sam_value == 246.4
    assert sizing.som_value == 34.5

    # Forged / unanchored citation must fail integrity audit
    bad_cites = [
        EvidenceCitation(
            citation_id="[FAKE-001]",
            source_type="WEB_TAVILY",
            title="Unsourced Claim",
            source_locator="someone_said_online",
            excerpt="Market is huge.",
            published_or_period="2026",
            relevance_score=0.9,
            is_verified_anchor=False,
        )
    ]
    bad_audit = audit_citations_integrity(bad_cites)
    assert bad_audit.audit_passed is False
    assert bad_audit.unanchored_count == 1


def test_tc_rag_038_code_act_market_intel_end_to_end() -> None:
    """TC-RAG-038: End-to-end 5-stage Code-Act pipeline running peer benchmark + TAM/SAM/SOM + RAG."""
    df_peers, prov, _ = generate_market_intel_benchmarks()
    agent = CodeActBusinessAgent()
    res = agent.analyze(
        question="请对5家现制饮品同行进行财报对标、TAM/SAM/SOM市场空间测算并检索研报知识库给出溯源引用",
        tables=[
            TableInputSpec(
                table_name="peer_filings",
                source=df_peers,
                industry_domain=prov.industry_domain,
                source_category=prov.source_category,
                source_description=prov.source_description,
                time_span=prov.time_span,
                acquisition_method=prov.acquisition_method,
                primary_key="ticker",
                non_negative_cols=("store_count", "annual_revenue_bn"),
            )
        ],
    )
    assert res.plan.industry_domain == "market_intel_rag"
    assert res.audit_report.verdict == "AUDIT_PASSED"
    assert res.computed_metrics["peer_count"] == 5
    assert res.computed_metrics["top_roe_peer"] == "PEER_TEA_D"
    assert res.computed_metrics["citation_audit_passed"] == 1
    assert "Anchored Hybrid RAG Citations" in res.executive_report_markdown
