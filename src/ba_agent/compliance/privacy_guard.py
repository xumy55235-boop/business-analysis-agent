"""Data provenance tracking and zero-PII privacy compliance guardrails."""

from dataclasses import dataclass
import hashlib
import re
import pandas as pd


class PIIComplianceError(RuntimeError):
    """Raised when unmasked Personal Identifiable Information (PII) is detected."""


FORBIDDEN_PII_COLUMN_KEYWORDS = (
    "phone",
    "mobile",
    "id_card",
    "idcard",
    "ssn",
    "passport",
    "bank_card",
    "credit_card",
    "email",
    "home_address",
    "real_name",
    "customer_name",
    "手机号",
    "电话",
    "身份证",
    "银行卡",
    "邮箱",
    "真实姓名",
    "家庭住址",
    "详细地址",
)

PII_VALUE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("CN_MOBILE_PHONE", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    (
        "CN_RESIDENT_ID_18",
        re.compile(
            r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])"
            r"(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"
        ),
    ),
    ("EMAIL_ADDRESS", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("BANK_CARD_NUMBER", re.compile(r"(?<!\d)(?:62|4\d|5[1-5])\d{14,17}(?!\d)")),
)

SHA256_HEX_RE = re.compile(r"^[a-fA-F0-9]{64}$")


@dataclass(frozen=True)
class DataProvenanceRecord:
    """Mandatory data provenance, scale, acquisition method & PII compliance manifest."""

    dataset_id: str
    industry_domain: str
    source_category: str
    source_description: str
    row_count: int
    column_count: int
    time_span: str
    memory_bytes: int
    acquisition_method: str
    pii_scan_passed: bool


def anonymize_identifier(raw_value: str, *, salt: str = "ba_agent_privacy_v1") -> str:
    """Irreversibly hash a raw personal/entity identifier using salted SHA-256."""
    payload = f"{salt}::{raw_value.strip()}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def scan_dataframe_for_pii(df: pd.DataFrame, *, dataset_id: str = "unnamed_dataset") -> bool:
    """Inspect column names and string values to block unmasked PII data.

    Raises:
        PIIComplianceError: If any unmasked PII column or value pattern is detected.
    """
    violations: list[str] = []

    for col in df.columns:
        col_lower = str(col).strip().lower()
        series_non_null = df[col].dropna().astype(str)

        if any(kw in col_lower for kw in FORBIDDEN_PII_COLUMN_KEYWORDS):
            # Only permit if every non-empty value is already a 64-char SHA-256 hash
            if series_non_null.empty or not all(
                bool(SHA256_HEX_RE.match(v)) for v in series_non_null.head(200)
            ):
                violations.append(
                    f"Sensitive PII column '{col}' contains unhashed plaintext values"
                )

        if df[col].dtype == "object" or str(df[col].dtype).startswith("str"):
            sample_values = series_non_null.head(500)
            for pii_type, pattern in PII_VALUE_PATTERNS:
                for val in sample_values:
                    if SHA256_HEX_RE.match(val):
                        continue
                    if pattern.search(val):
                        violations.append(
                            f"Detected unmasked {pii_type} pattern in column '{col}'"
                        )
                        break

    if violations:
        joined = "; ".join(violations)
        raise PIIComplianceError(
            f"[ZERO-PII REDLINE BLOCKED] Dataset '{dataset_id}' failed privacy audit: {joined}"
        )
    return True


def build_provenance_record(
    df: pd.DataFrame,
    *,
    dataset_id: str,
    industry_domain: str,
    source_category: str,
    source_description: str,
    time_span: str,
    acquisition_method: str,
) -> DataProvenanceRecord:
    """Run mandatory PII scan and build a verified DataProvenanceRecord."""
    passed = scan_dataframe_for_pii(df, dataset_id=dataset_id)
    mem_bytes = int(df.memory_usage(deep=True).sum())
    return DataProvenanceRecord(
        dataset_id=dataset_id,
        industry_domain=industry_domain,
        source_category=source_category,
        source_description=source_description,
        row_count=int(len(df)),
        column_count=int(len(df.columns)),
        time_span=time_span,
        memory_bytes=mem_bytes,
        acquisition_method=acquisition_method,
        pii_scan_passed=passed,
    )
