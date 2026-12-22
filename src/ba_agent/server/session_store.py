"""SQLite Workspace, Multi-Turn Session, Table & Export Persistence Store (v2.0.0)."""

from __future__ import annotations

import contextlib
import json
import sqlite3
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from ba_agent.compliance.privacy_guard import DataProvenanceRecord, scan_dataframe_for_pii


def _store_utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class WorkspaceSessionStore:
    """Persistent SQLite + Parquet workspace shared by Morphology A and Morphology B clients."""

    def __init__(self, workspace_dir: str | Path) -> None:
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.tables_dir = self.workspace_dir / "tables"
        self.exports_dir = self.workspace_dir / "exports"
        self.tables_dir.mkdir(parents=True, exist_ok=True)
        self.exports_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.workspace_dir / "workspace.sqlite3"
        self._init_schema()

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    industry_domain TEXT NOT NULL DEFAULT 'cross_industry',
                    pinned_charts_json TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS session_tables (
                    table_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    table_name TEXT NOT NULL,
                    parquet_path TEXT NOT NULL,
                    row_count INTEGER NOT NULL,
                    column_count INTEGER NOT NULL,
                    provenance_json TEXT NOT NULL,
                    pii_redacted INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS session_messages (
                    message_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metrics_json TEXT NOT NULL DEFAULT '{}',
                    charts_json TEXT NOT NULL DEFAULT '[]',
                    events_json TEXT NOT NULL DEFAULT '[]',
                    audit_verdict TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS session_exports (
                    export_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    format_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                """
            )

    def create_session(
        self,
        *,
        title: str = "新建商业分析会话",
        industry_domain: str = "cross_industry",
        session_id: str | None = None,
    ) -> dict[str, Any]:
        sid = session_id or f"sess_{uuid.uuid4().hex[:12]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (session_id, title, industry_domain, pinned_charts_json, created_at, updated_at)
                VALUES (?, ?, ?, '[]', ?, ?)
                """,
                (sid, title, industry_domain, now, now),
            )
        return self.get_session(sid)

    def list_sessions(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT session_id, title, industry_domain, pinned_charts_json, created_at, updated_at "
                "FROM sessions ORDER BY updated_at DESC"
            ).fetchall()
        return [
            {
                "session_id": r["session_id"],
                "title": r["title"],
                "industry_domain": r["industry_domain"],
                "pinned_charts": json.loads(r["pinned_charts_json"]),
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    def get_session(self, session_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT session_id, title, industry_domain, pinned_charts_json, created_at, updated_at "
                "FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if row is None:
            raise KeyError(f"Session not found: {session_id}")
        return {
            "session_id": row["session_id"],
            "title": row["title"],
            "industry_domain": row["industry_domain"],
            "pinned_charts": json.loads(row["pinned_charts_json"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "tables": self.list_session_tables(session_id),
            "messages": self.list_messages(session_id),
            "exports": self.list_exports(session_id),
        }

    def delete_session(self, session_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            return cur.rowcount > 0

    def update_pinned_charts(self, session_id: str, pinned_charts: list[dict[str, Any]]) -> dict[str, Any]:
        now = _store_utc_now()
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE sessions SET pinned_charts_json = ?, updated_at = ? WHERE session_id = ?",
                (json.dumps(pinned_charts, ensure_ascii=False), now, session_id),
            )
            if cur.rowcount == 0:
                raise KeyError(f"Session not found: {session_id}")
        return self.get_session(session_id)

    def save_session_table(
        self,
        session_id: str,
        *,
        table_name: str,
        df: pd.DataFrame,
        provenance: DataProvenanceRecord,
        pii_redacted: bool = False,
    ) -> dict[str, Any]:
        # Hard Zero-PII gate before persisting any table to disk
        scan_dataframe_for_pii(df, dataset_id=f"{session_id}:{table_name}")
        tid = f"tbl_{uuid.uuid4().hex[:10]}"
        pq_path = self.tables_dir / f"{session_id}_{tid}.parquet"
        df.to_parquet(pq_path, index=False)
        prov_dict = {
            "dataset_id": provenance.dataset_id,
            "industry_domain": provenance.industry_domain,
            "source_category": provenance.source_category,
            "source_description": provenance.source_description,
            "row_count": provenance.row_count,
            "column_count": provenance.column_count,
            "time_span": provenance.time_span,
            "memory_bytes": provenance.memory_bytes,
            "acquisition_method": provenance.acquisition_method,
            "pii_scan_passed": provenance.pii_scan_passed,
        }
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_tables
                    (table_id, session_id, table_name, parquet_path, row_count, column_count, provenance_json, pii_redacted, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tid,
                    session_id,
                    table_name,
                    str(pq_path),
                    len(df),
                    len(df.columns),
                    json.dumps(prov_dict, ensure_ascii=False),
                    1 if pii_redacted else 0,
                    now,
                ),
            )
            conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
        return {
            "table_id": tid,
            "table_name": table_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": [str(c) for c in df.columns],
            "provenance": prov_dict,
            "pii_redacted": pii_redacted,
            "created_at": now,
        }

    def list_session_tables(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT table_id, table_name, parquet_path, row_count, column_count, provenance_json, pii_redacted, created_at "
                "FROM session_tables WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,),
            ).fetchall()
        return [
            {
                "table_id": r["table_id"],
                "table_name": r["table_name"],
                "parquet_path": r["parquet_path"],
                "row_count": r["row_count"],
                "column_count": r["column_count"],
                "provenance": json.loads(r["provenance_json"]),
                "pii_redacted": bool(r["pii_redacted"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def load_session_dataframes(self, session_id: str) -> list[tuple[str, pd.DataFrame, dict[str, Any]]]:
        items: list[tuple[str, pd.DataFrame, dict[str, Any]]] = []
        for meta in self.list_session_tables(session_id):
            pq = Path(meta["parquet_path"])
            if pq.exists():
                items.append((meta["table_name"], pd.read_parquet(pq), meta["provenance"]))
        return items

    def append_message(
        self,
        session_id: str,
        *,
        role: str,
        content: str,
        metrics: dict[str, Any] | None = None,
        charts: list[dict[str, Any]] | None = None,
        events: list[dict[str, Any]] | None = None,
        audit_verdict: str = "",
    ) -> dict[str, Any]:
        mid = f"msg_{uuid.uuid4().hex[:12]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_messages
                    (message_id, session_id, role, content, metrics_json, charts_json, events_json, audit_verdict, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid,
                    session_id,
                    role,
                    content,
                    json.dumps(metrics or {}, ensure_ascii=False, default=str),
                    json.dumps(charts or [], ensure_ascii=False, default=str),
                    json.dumps(events or [], ensure_ascii=False, default=str),
                    audit_verdict,
                    now,
                ),
            )
            conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
        return {
            "message_id": mid,
            "session_id": session_id,
            "role": role,
            "content": content,
            "metrics": metrics or {},
            "charts": charts or [],
            "events": events or [],
            "audit_verdict": audit_verdict,
            "created_at": now,
        }

    def list_messages(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT message_id, role, content, metrics_json, charts_json, events_json, audit_verdict, created_at "
                "FROM session_messages WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,),
            ).fetchall()
        return [
            {
                "message_id": r["message_id"],
                "role": r["role"],
                "content": r["content"],
                "metrics": json.loads(r["metrics_json"]),
                "charts": json.loads(r["charts_json"]),
                "events": json.loads(r["events_json"]),
                "audit_verdict": r["audit_verdict"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def register_export(
        self,
        session_id: str,
        *,
        format_name: str,
        file_path: Path,
        size_bytes: int,
        sha256: str,
    ) -> dict[str, Any]:
        eid = f"exp_{uuid.uuid4().hex[:10]}"
        now = _store_utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO session_exports (export_id, session_id, format_name, file_path, size_bytes, sha256, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (eid, session_id, format_name, str(file_path), int(size_bytes), sha256, now),
            )
        return {
            "export_id": eid,
            "session_id": session_id,
            "format_name": format_name,
            "filename": file_path.name,
            "size_bytes": int(size_bytes),
            "sha256": sha256,
            "download_url": f"/api/v1/exports/{eid}/download",
            "created_at": now,
        }

    def get_export(self, export_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT export_id, session_id, format_name, file_path, size_bytes, sha256, created_at "
                "FROM session_exports WHERE export_id = ?",
                (export_id,),
            ).fetchone()
        if r is None:
            raise KeyError(f"Export not found: {export_id}")
        return {
            "export_id": r["export_id"],
            "session_id": r["session_id"],
            "format_name": r["format_name"],
            "file_path": r["file_path"],
            "size_bytes": r["size_bytes"],
            "sha256": r["sha256"],
            "created_at": r["created_at"],
        }

    def list_exports(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT export_id, format_name, file_path, size_bytes, sha256, created_at "
                "FROM session_exports WHERE session_id = ? ORDER BY created_at DESC",
                (session_id,),
            ).fetchall()
        return [
            {
                "export_id": r["export_id"],
                "format_name": r["format_name"],
                "filename": Path(r["file_path"]).name,
                "size_bytes": r["size_bytes"],
                "sha256": r["sha256"],
                "download_url": f"/api/v1/exports/{r['export_id']}/download",
                "created_at": r["created_at"],
            }
            for r in rows
        ]


__all__ = ["WorkspaceSessionStore"]
