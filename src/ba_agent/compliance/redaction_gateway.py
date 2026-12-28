"""Local One-Click SHA-256 Privacy Redaction Preview & Transform Gateway (v2.0.0).

Allows desktop/web/mobile users to upload raw business tables, inspect detected PII
columns/patterns with safe masked previews (never leaking raw PII in logs), and
apply irreversible local salted SHA-256 redaction before data ever enters the
analytics sandbox or SQLite session workspace.
"""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from ba_agent.compliance.privacy_guard import (
    FORBIDDEN_PII_COLUMN_KEYWORDS,
    PII_VALUE_PATTERNS,
    SHA256_HEX_RE,
    anonymize_identifier,
    scan_dataframe_for_pii,
)
from ba_agent.eda.enterprise_scale_io import (
    load_resilient_csv_bytes,
    load_resilient_excel_bytes,
)


@dataclass(frozen=True)
class PIIPreviewFinding:
    """Single detected PII column or inline value pattern for user preview."""

    column: str
    finding_type: str
    pii_category: str
    affected_rows: int
    sample_masked_before: str
    sample_hashed_after: str


@dataclass(frozen=True)
class PIIRedactionPreview:
    """Non-destructive pre-ingestion privacy inspection report."""

    dataset_id: str
    row_count: int
    column_count: int
    has_pii: bool
    findings: tuple[PIIPreviewFinding, ...]
    recommended_actions: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "has_pii": self.has_pii,
            "findings": [
                {
                    "column": f.column,
                    "finding_type": f.finding_type,
                    "pii_category": f.pii_category,
                    "affected_rows": f.affected_rows,
                    "sample_masked_before": f.sample_masked_before,
                    "sample_hashed_after": f.sample_hashed_after,
                }
                for f in self.findings
            ],
            "recommended_actions": list(self.recommended_actions),
        }


@dataclass(frozen=True)
class PIIRedactionResult:
    """Output of applying one-click local salted SHA-256 redaction."""

    dataset_id: str
    redacted_df: pd.DataFrame
    columns_hashed: tuple[str, ...]
    values_hashed_count: int
    salt_fingerprint: str
    post_scan_passed: bool
    audit_summary: str


def _redaction_mask_preview(raw_val: str) -> str:
    """Return a partially masked string for safe UI preview (e.g. 138****8000)."""
    txt = raw_val.strip()
    if len(txt) <= 4:
        return "*" * len(txt)
    if "@" in txt:
        local, domain = txt.split("@", 1)
        head = local[:2] if len(local) >= 2 else local[:1]
        return f"{head}***@{domain}"
    return f"{txt[:3]}{'*' * max(2, len(txt) - 6)}{txt[-3:]}"


def load_tabular_bytes(filename: str, raw_bytes: bytes) -> pd.DataFrame:
    """Load uploaded CSV / Excel / Parquet / JSON bytes with GBK/BOM & merged-cell Excel resilience."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv":
        df, _ = load_resilient_csv_bytes(raw_bytes, filename=filename)
        return df
    if suffix == ".xlsx":
        df, _ = load_resilient_excel_bytes(raw_bytes, filename=filename)
        return df
    buf = io.BytesIO(raw_bytes)
    if suffix == ".xls":
        return pd.read_excel(buf)
    if suffix == ".parquet":
        return pd.read_parquet(buf)
    if suffix == ".json":
        return pd.read_json(buf)
    raise ValueError(f"Unsupported tabular format '{suffix}'. Supported: .csv, .xlsx, .parquet, .json")


def preview_dataframe_pii_redaction(
    df: pd.DataFrame,
    *,
    dataset_id: str = "uploaded_table",
    salt: str = "ba_agent_privacy_v1",
) -> PIIRedactionPreview:
    """Inspect a DataFrame and return a safe preview of all PII columns/values to redact."""
    findings: list[PIIPreviewFinding] = []
    actions: list[str] = []

    for col in df.columns:
        col_str = str(col)
        col_lower = col_str.strip().lower()
        non_null = df[col].dropna().astype(str)
        unhashed = [v for v in non_null.tolist() if not SHA256_HEX_RE.match(v)]

        if any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS) and unhashed:
            sample = unhashed[0]
            findings.append(
                PIIPreviewFinding(
                    column=col_str,
                    finding_type="SENSITIVE_COLUMN",
                    pii_category="SENSITIVE_COLUMN_NAME",
                    affected_rows=len(unhashed),
                    sample_masked_before=_redaction_mask_preview(sample),
                    sample_hashed_after=anonymize_identifier(sample, salt=salt),
                )
            )
            actions.append(f"将敏感列 `{col_str}` 全列不可逆加盐 SHA-256 哈希化（{len(unhashed)} 行）")
            continue

        if df[col].dtype == "object" or str(df[col].dtype).startswith("str"):
            for pii_type, pattern in PII_VALUE_PATTERNS:
                matched = [v for v in unhashed if pattern.search(v)]
                if matched:
                    sample = matched[0]
                    findings.append(
                        PIIPreviewFinding(
                            column=col_str,
                            finding_type="PII_VALUE_PATTERN",
                            pii_category=pii_type,
                            affected_rows=len(matched),
                            sample_masked_before=_redaction_mask_preview(sample),
                            sample_hashed_after=anonymize_identifier(sample, salt=salt),
                        )
                    )
                    actions.append(
                        f"对列 `{col_str}` 中命中的 {pii_type} 明文值执行不可逆 SHA-256 替换（{len(matched)} 行）"
                    )
                    break

    return PIIRedactionPreview(
        dataset_id=dataset_id,
        row_count=len(df),
        column_count=len(df.columns),
        has_pii=len(findings) > 0,
        findings=tuple(findings),
        recommended_actions=tuple(actions),
    )


def apply_one_click_sha256_redaction(
    df: pd.DataFrame,
    *,
    dataset_id: str = "uploaded_table",
    salt: str = "ba_agent_privacy_v1",
    columns_to_hash: list[str] | None = None,
) -> PIIRedactionResult:
    """Irreversibly redact all detected PII columns/values via salted SHA-256 and re-verify."""
    preview = preview_dataframe_pii_redaction(df, dataset_id=dataset_id, salt=salt)
    redacted = df.copy()

    target_cols: set[str] = {f.column for f in preview.findings}
    if columns_to_hash:
        target_cols.update(c for c in columns_to_hash if c in redacted.columns)

    hashed_cols: list[str] = []
    values_hashed = 0

    for col in redacted.columns:
        col_str = str(col)
        col_lower = col_str.strip().lower()
        is_sensitive_name = any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS)

        if col_str in target_cols or is_sensitive_name:
            new_vals: list[Any] = []
            col_changed = 0
            for val in redacted[col].tolist():
                if pd.isna(val):
                    new_vals.append(val)
                    continue
                s_val = str(val)
                if SHA256_HEX_RE.match(s_val):
                    new_vals.append(s_val)
                elif is_sensitive_name or (columns_to_hash and col_str in columns_to_hash):
                    new_vals.append(anonymize_identifier(s_val, salt=salt))
                    col_changed += 1
                else:
                    replaced = s_val
                    did_replace = False
                    for _, pat in PII_VALUE_PATTERNS:
                        if pat.search(replaced):
                            replaced = pat.sub(
                                lambda m: anonymize_identifier(m.group(0), salt=salt),
                                replaced,
                            )
                            did_replace = True
                    if did_replace:
                        col_changed += 1
                    new_vals.append(replaced)
            if col_changed > 0:
                redacted[col] = new_vals
                hashed_cols.append(col_str)
                values_hashed += col_changed

    # Mandatory post-redaction Zero-PII verification
    post_ok = scan_dataframe_for_pii(redacted, dataset_id=f"{dataset_id}_redacted")
    salt_fp = hashlib.sha256(salt.encode("utf-8")).hexdigest()[:12]
    summary = (
        f"已完成本地一键加盐 SHA-256 脱敏：处理列 {hashed_cols}（共 {values_hashed} 个敏感值），"
        f"脱敏后 Zero-PII 门控复核={'PASS' if post_ok else 'FAIL'}。"
    )
    return PIIRedactionResult(
        dataset_id=dataset_id,
        redacted_df=redacted,
        columns_hashed=tuple(hashed_cols),
        values_hashed_count=values_hashed,
        salt_fingerprint=salt_fp,
        post_scan_passed=post_ok,
        audit_summary=summary,
    )


__all__ = [
    "PIIPreviewFinding",
    "PIIRedactionPreview",
    "PIIRedactionResult",
    "apply_one_click_sha256_redaction",
    "load_tabular_bytes",
    "preview_dataframe_pii_redaction",
]
