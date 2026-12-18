"""Enterprise YAML Semantic Metric Layer (v1.2.0).

Loads standardized business metric definitions from `semantics/metric_dictionary.yaml`
(or `EMBEDDED_METRIC_DICTIONARY_YAML` when executed from the standalone single-file
bundle), validates DAG dependencies, compiles safe DuckDB SQL, enforces Zero-PII
and numerical guardrails, and exports canonical glossaries for multi-agent prompts.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd
import yaml

from ba_agent.compliance.privacy_guard import scan_dataframe_for_pii


class SemanticLayerError(ValueError):
    """Raised when a semantic metric definition, alias, or SQL clause is invalid."""


_SAFE_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_METRIC_REF_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
_FORBIDDEN_SQL_RE = re.compile(
    r"(?:;|--|/\*|\*/|\b(?:DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|ATTACH|DETACH|COPY|PRAGMA|EXEC|EXECUTE|TRUNCATE|REPLACE)\b)",
    flags=re.IGNORECASE,
)


@dataclass(frozen=True)
class MetricDefinition:
    """Immutable canonical specification of an enterprise business metric."""

    metric_id: str
    display_name: str
    aliases: tuple[str, ...]
    industry_domain: str
    formula_sql: str
    formula_expr: str
    dependencies: tuple[str, ...]
    unit: str
    precision: int
    description: str
    guardrails: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class MetricEvaluationResult:
    """Structured output of evaluating semantic metrics via DuckDB."""

    version: str
    dictionary_sha256: str
    table_name: str
    requested_metrics: tuple[str, ...]
    compiled_sql: str
    group_by: tuple[str, ...]
    overall_values: dict[str, float]
    grouped_rows: list[dict[str, Any]]
    guardrail_violations: tuple[str, ...]
    guardrails_passed: bool


def _validate_safe_identifier(name: str, *, kind: str) -> str:
    cleaned = name.strip()
    if not _SAFE_IDENTIFIER_RE.match(cleaned):
        raise SemanticLayerError(
            f"Unsafe SQL {kind} identifier '{name}'. Only [A-Za-z_][A-Za-z0-9_]* is permitted."
        )
    return cleaned


def _validate_safe_sql_fragment(fragment: str, *, kind: str) -> str:
    if _FORBIDDEN_SQL_RE.search(fragment):
        raise SemanticLayerError(
            f"Forbidden SQL token detected in {kind}: '{fragment}'."
        )
    return fragment.strip()


class SemanticMetricLayer:
    """Canonical YAML-backed enterprise metric dictionary & DuckDB compiler."""

    def __init__(self, yaml_path: Path | None = None) -> None:
        if yaml_path is None:
            resolved = Path(__file__).resolve()
            yaml_path = (
                resolved.parents[3] / "semantics" / "metric_dictionary.yaml"
                if len(resolved.parents) > 3
                else Path("./__standalone_embedded_semantics__")
            )
        self.yaml_path = yaml_path
        embedded_yaml: str | None = globals().get("EMBEDDED_METRIC_DICTIONARY_YAML")
        if yaml_path.exists():
            raw_text = yaml_path.read_text(encoding="utf-8")
            self.source_label = str(yaml_path)
        elif embedded_yaml:
            raw_text = embedded_yaml
            self.source_label = "<embedded:metric_dictionary.yaml>"
        else:
            raise FileNotFoundError(f"Semantic metric dictionary not found: {yaml_path}")
        self._load_from_text(raw_text)

    @classmethod
    def from_yaml_text(
        cls,
        raw_text: str,
        *,
        source_label: str = "<inline:metric_dictionary.yaml>",
    ) -> SemanticMetricLayer:
        """Construct a SemanticMetricLayer directly from a YAML string."""
        instance = cls.__new__(cls)
        instance.yaml_path = Path(source_label)
        instance.source_label = source_label
        instance._load_from_text(raw_text)
        return instance

    @classmethod
    def from_yaml_file(cls, yaml_path: str | Path) -> SemanticMetricLayer:
        """Construct a SemanticMetricLayer from a specific YAML file."""
        return cls(yaml_path=Path(yaml_path))

    def _load_from_text(self, raw_text: str) -> None:
        payload = yaml.safe_load(raw_text)
        if not isinstance(payload, dict) or not isinstance(payload.get("metrics"), list):
            raise SemanticLayerError("Metric dictionary YAML must contain a top-level 'metrics' list.")
        self.version = str(payload.get("version", "1.0.0"))
        self.owner = str(payload.get("owner", "unknown"))
        self.dictionary_sha256 = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]

        metrics_map: dict[str, MetricDefinition] = {}
        alias_index: dict[str, str] = {}

        required = ("metric_id", "display_name", "formula_sql", "formula_expr", "unit")
        for entry in payload["metrics"]:
            if not isinstance(entry, dict):
                raise SemanticLayerError("Each entry in 'metrics' must be a mapping.")
            for key in required:
                if not entry.get(key):
                    raise SemanticLayerError(f"Metric entry missing required field '{key}': {entry}")

            mid = _validate_safe_identifier(str(entry["metric_id"]), kind="metric_id")
            if mid in metrics_map:
                raise SemanticLayerError(f"Duplicate metric_id '{mid}' in metric dictionary.")
            formula_sql = _validate_safe_sql_fragment(str(entry["formula_sql"]), kind=f"formula_sql({mid})")
            deps = tuple(str(d).strip() for d in (entry.get("dependencies") or ()))
            aliases = tuple(str(a).strip() for a in (entry.get("aliases") or ()) if str(a).strip())
            guardrails = dict(entry.get("guardrails") or {})

            defn = MetricDefinition(
                metric_id=mid,
                display_name=str(entry["display_name"]).strip(),
                aliases=aliases,
                industry_domain=str(entry.get("industry_domain", "cross_industry")).strip(),
                formula_sql=formula_sql,
                formula_expr=str(entry["formula_expr"]).strip(),
                dependencies=deps,
                unit=str(entry["unit"]).strip(),
                precision=int(entry.get("precision", 2)),
                description=str(entry.get("description", "")).strip(),
                guardrails=guardrails,
            )
            metrics_map[mid] = defn
            alias_index[mid.lower()] = mid
            alias_index[defn.display_name.lower()] = mid
            for alias in aliases:
                alias_index.setdefault(alias.lower(), mid)

        self._metrics = metrics_map
        self._alias_index = alias_index
        self.validate_dependencies()

    def validate_dependencies(self) -> list[str]:
        """Validate metric dependency DAG and return topological evaluation order."""
        state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
        order: list[str] = []

        def visit(mid: str, trail: list[str]) -> None:
            st = state.get(mid, 0)
            if st == 2:
                return
            if st == 1:
                cycle = " -> ".join([*trail, mid])
                raise SemanticLayerError(f"Circular metric dependency detected: {cycle}")
            state[mid] = 1
            defn = self._metrics[mid]
            referenced = set(defn.dependencies) | set(_METRIC_REF_RE.findall(defn.formula_sql))
            for dep in sorted(referenced):
                if dep not in self._metrics:
                    raise SemanticLayerError(
                        f"Metric '{mid}' references undefined dependency metric '{dep}'."
                    )
                visit(dep, [*trail, mid])
            state[mid] = 2
            order.append(mid)

        for mid in sorted(self._metrics):
            visit(mid, [])
        return order

    def resolve_metric(self, name_or_alias: str) -> MetricDefinition:
        """Resolve a canonical metric_id, display_name, or EN/ZH alias."""
        key = name_or_alias.strip().lower()
        mid = self._alias_index.get(key)
        if mid is None:
            raise SemanticLayerError(f"Unknown metric or alias: '{name_or_alias}'.")
        return self._metrics[mid]

    def list_metrics(self, industry_domain: str | None = None) -> list[MetricDefinition]:
        """List registered metrics, optionally filtered by industry domain."""
        items = list(self._metrics.values())
        if industry_domain:
            dom = industry_domain.strip().lower()
            items = [m for m in items if m.industry_domain.lower() in (dom, "cross_industry")]
        return items

    def expand_formula_sql(self, metric_id: str) -> str:
        """Recursively expand `{{dependency}}` placeholders into a single DuckDB SQL expression."""
        defn = self.resolve_metric(metric_id)
        cache: dict[str, str] = {}

        def _expand(mid: str) -> str:
            if mid in cache:
                return cache[mid]
            raw = self._metrics[mid].formula_sql
            expanded = _METRIC_REF_RE.sub(lambda m: f"({_expand(m.group(1))})", raw)
            cache[mid] = expanded
            return expanded

        return _expand(defn.metric_id)

    def compile_duckdb_sql(
        self,
        metric_names: list[str],
        *,
        table_name: str = "metrics_df",
        group_by: list[str] | None = None,
        where: str | None = None,
    ) -> str:
        """Compile a validated DuckDB SELECT query for the requested metrics."""
        if not metric_names:
            raise SemanticLayerError("At least one metric is required to compile DuckDB SQL.")
        safe_table = _validate_safe_identifier(table_name, kind="table_name")
        safe_groups = [_validate_safe_identifier(g, kind="group_by column") for g in (group_by or [])]

        select_parts: list[str] = list(safe_groups)
        seen: set[str] = set()
        for name in metric_names:
            defn = self.resolve_metric(name)
            if defn.metric_id in seen:
                continue
            seen.add(defn.metric_id)
            expr = self.expand_formula_sql(defn.metric_id)
            select_parts.append(f"CAST({expr} AS DOUBLE) AS {defn.metric_id}")

        sql = f"SELECT {', '.join(select_parts)} FROM {safe_table}"
        if where:
            safe_where = _validate_safe_sql_fragment(where, kind="WHERE clause")
            sql += f" WHERE {safe_where}"
        if safe_groups:
            sql += f" GROUP BY {', '.join(safe_groups)} ORDER BY {', '.join(safe_groups)}"
        return sql

    def _check_guardrails(
        self,
        values: dict[str, float],
        *,
        scope_label: str = "overall",
    ) -> list[str]:
        violations: list[str] = []
        for mid, val in values.items():
            defn = self._metrics.get(mid)
            if defn is None:
                continue
            rules = defn.guardrails
            if "min_value" in rules and val < float(rules["min_value"]) - 1e-9:
                violations.append(
                    f"[{scope_label}] {mid}={val} violates min_value={rules['min_value']}"
                )
            if "max_value" in rules and val > float(rules["max_value"]) + 1e-9:
                violations.append(
                    f"[{scope_label}] {mid}={val} violates max_value={rules['max_value']}"
                )
            if "must_not_exceed" in rules:
                ref_id = str(rules["must_not_exceed"])
                if ref_id in values and val > values[ref_id] + 1e-6:
                    violations.append(
                        f"[{scope_label}] {mid}={val} exceeds {ref_id}={values[ref_id]}"
                    )
        return violations

    def evaluate_metrics(
        self,
        source: pd.DataFrame | duckdb.DuckDBPyConnection,
        metric_names: list[str],
        *,
        table_name: str = "metrics_df",
        group_by: list[str] | None = None,
        where: str | None = None,
    ) -> MetricEvaluationResult:
        """Evaluate canonical metrics in DuckDB with Zero-PII & guardrail verification."""
        resolved_ids = tuple(dict.fromkeys(self.resolve_metric(m).metric_id for m in metric_names))
        safe_groups = tuple(group_by or ())
        compiled_sql = self.compile_duckdb_sql(
            list(resolved_ids),
            table_name=table_name,
            group_by=list(safe_groups),
            where=where,
        )
        overall_sql = (
            self.compile_duckdb_sql(list(resolved_ids), table_name=table_name, where=where)
            if safe_groups
            else compiled_sql
        )

        owns_conn = False
        if isinstance(source, pd.DataFrame):
            scan_dataframe_for_pii(source, dataset_id=table_name)
            conn = duckdb.connect(":memory:")
            conn.register(_validate_safe_identifier(table_name, kind="table_name"), source)
            owns_conn = True
        else:
            conn = source

        try:
            res_df = conn.execute(compiled_sql).fetchdf()
            overall_df = conn.execute(overall_sql).fetchdf() if safe_groups else res_df
        finally:
            if owns_conn:
                conn.close()

        overall_values: dict[str, float] = {}
        if not overall_df.empty:
            row0 = overall_df.iloc[0]
            for mid in resolved_ids:
                prec = self._metrics[mid].precision
                raw_val = row0[mid]
                overall_values[mid] = round(0.0 if pd.isna(raw_val) else float(raw_val), prec)

        grouped_rows: list[dict[str, Any]] = []
        violations = self._check_guardrails(overall_values, scope_label="overall")
        if safe_groups:
            for _, row in res_df.iterrows():
                item: dict[str, Any] = {g: row[g] for g in safe_groups}
                metric_vals: dict[str, float] = {}
                for mid in resolved_ids:
                    prec = self._metrics[mid].precision
                    raw_val = row[mid]
                    val = round(0.0 if pd.isna(raw_val) else float(raw_val), prec)
                    item[mid] = val
                    metric_vals[mid] = val
                scope = ",".join(f"{g}={row[g]}" for g in safe_groups)
                violations.extend(self._check_guardrails(metric_vals, scope_label=scope))
                grouped_rows.append(item)

        return MetricEvaluationResult(
            version=self.version,
            dictionary_sha256=self.dictionary_sha256,
            table_name=table_name,
            requested_metrics=resolved_ids,
            compiled_sql=compiled_sql,
            group_by=safe_groups,
            overall_values=overall_values,
            grouped_rows=grouped_rows,
            guardrail_violations=tuple(violations),
            guardrails_passed=len(violations) == 0,
        )

    def export_prompt_glossary(self, metric_names: list[str] | None = None) -> str:
        """Render a concise Markdown glossary for injection into multi-agent prompts."""
        defs = (
            [self.resolve_metric(m) for m in metric_names]
            if metric_names
            else list(self._metrics.values())
        )
        lines = [
            f"### 企业标准指标口径语义字典 (v{self.version} | SHA256: `{self.dictionary_sha256}`)",
            "| 指标 ID | 中文名称 | 标准公式 | 单位 | 口径说明 |",
            "| :--- | :--- | :--- | :---: | :--- |",
        ]
        for d in defs:
            lines.append(
                f"| `{d.metric_id}` | {d.display_name} | `{d.formula_expr}` | {d.unit} | {d.description} |"
            )
        return "\n".join(lines)


__all__ = [
    "MetricDefinition",
    "MetricEvaluationResult",
    "SemanticLayerError",
    "SemanticMetricLayer",
]
