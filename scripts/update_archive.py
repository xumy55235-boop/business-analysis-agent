"""Automated Living Archive Generator for Prompts, Source Code, Test Cases & Execution Logs.

Maintains `docs/ITERATION_AND_TEST_ARCHIVE.md` across versions (append/update per version tag)
and mirrors a copy to the parent `Gemini/` workspace folder for immediate user inspection.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_PATH = PROJECT_ROOT / "docs" / "ITERATION_AND_TEST_ARCHIVE.md"
MIRROR_PATH = PROJECT_ROOT.parent / "智能体版本演进_提示词源码与测试全量档案.md"


def get_git_commit_short() -> str:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        return res.stdout.strip() or "UNCOMMITTED"
    except Exception:  # noqa: BLE001
        return "UNCOMMITTED"


def run_pytest_and_collect() -> tuple[bool, str, list[dict[str, str]]]:
    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=short"]
    proc = subprocess.run(
        cmd,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    raw_output = (proc.stdout + "\n" + proc.stderr).strip()
    cases: list[dict[str, str]] = []
    pattern = re.compile(r"^(tests/\S+::(\S+))\s+(PASSED|FAILED|SKIPPED|ERROR)", re.MULTILINE)
    for match in pattern.finditer(raw_output):
        nodeid, func_name, status = match.group(1), match.group(2), match.group(3)
        cases.append(
            {
                "nodeid": nodeid,
                "func_name": func_name,
                "status": status,
            }
        )
    return proc.returncode == 0, raw_output, cases


def collect_prompts() -> list[dict[str, str]]:
    prompts_dir = PROJECT_ROOT / "prompts"
    items: list[dict[str, str]] = []
    for path in sorted(prompts_dir.glob("*.yaml")):
        raw = path.read_text(encoding="utf-8")
        data = yaml.safe_load(raw)
        sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        items.append(
            {
                "file": f"prompts/{path.name}",
                "role": str(data.get("role", path.stem)),
                "display_name": str(data.get("display_name", path.stem)),
                "version": str(data.get("version", "")),
                "model": str(data.get("recommended_model", "")),
                "sha256": sha,
                "raw": raw.strip(),
            }
        )
    return items


def collect_python_files(subdir: str) -> list[dict[str, str]]:
    base = PROJECT_ROOT / subdir
    items: list[dict[str, str]] = []
    for path in sorted(base.rglob("*.py")):
        rel = path.relative_to(PROJECT_ROOT).as_posix()
        content = path.read_text(encoding="utf-8").strip()
        sha = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
        items.append({"rel_path": rel, "sha256": sha, "content": content})
    return items


def build_version_block(
    *,
    version: str,
    repo_url: str,
    summary: str,
) -> tuple[str, str]:
    now_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    commit_sha = get_git_commit_short()
    ok, pytest_log, cases = run_pytest_and_collect()
    passed_count = sum(1 for c in cases if c["status"] == "PASSED")
    total_count = len(cases)
    pass_rate = f"{passed_count}/{total_count} ({(passed_count / total_count * 100.0) if total_count else 0.0:.1f}%)"

    prompts = collect_prompts()
    src_files = collect_python_files("src")
    test_files = collect_python_files("tests")

    lines: list[str] = [
        f"<!-- VERSION_START: {version} -->",
        f"## 版本快照：{version}",
        "",
        f"- **记录时间**：`{now_str}`",
        f"- **GitHub 仓库与 Tag 链接**：[{repo_url}/tree/{version}]({repo_url}/tree/{version}) (Commit: `{commit_sha}`)",
        f"- **本版核心演进摘要**：{summary}",
        f"- **自动化测试通过率**：**{pass_rate}** ({'✅ 全部通过' if ok else '❌ 存在失败项'})",
        "",
        f"### 1. `{version}` 全量提示词快照 (Prompts Snapshot)",
        "",
    ]

    for p in prompts:
        lines.extend(
            [
                f"#### Role: `{p['role']}` — {p['display_name']} (`{p['file']}`, SHA256: `{p['sha256']}`, Model: `{p['model']}`)",
                "```yaml",
                p["raw"],
                "```",
                "",
            ]
        )

    lines.extend(
        [
            f"### 2. `{version}` 核心源代码快照 (Source Code Snapshot)",
            "",
        ]
    )
    for s in src_files:
        lines.extend(
            [
                f"#### `{s['rel_path']}` (SHA256: `{s['sha256']}`)",
                "```python",
                s["content"],
                "```",
                "",
            ]
        )

    lines.extend(
        [
            f"### 3. `{version}` 测试用例源码快照 (Test Cases Suite)",
            "",
        ]
    )
    for t in test_files:
        lines.extend(
            [
                f"#### `{t['rel_path']}` (SHA256: `{t['sha256']}`)",
                "```python",
                t["content"],
                "```",
                "",
            ]
        )

    lines.extend(
        [
            f"### 4. `{version}` 实测执行记录与明细结果 (Test Execution Records)",
            "",
            "| 序号 | 测试用例节点 (Pytest Node ID) | 函数标识 | 实测状态 |",
            "| :---: | :--- | :--- | :---: |",
        ]
    )
    for idx, c in enumerate(cases, start=1):
        badge = "✅ PASSED" if c["status"] == "PASSED" else f"❌ {c['status']}"
        lines.append(f"| {idx} | `{c['nodeid']}` | `{c['func_name']}` | {badge} |")

    lines.extend(
        [
            "",
            "#### 原始测试终端执行日志 (Raw Pytest Output)",
            "```text",
            pytest_log,
            "```",
            f"<!-- VERSION_END: {version} -->",
        ]
    )

    row = (
        f"| `{version}` | `{now_str[:10]}` | `{commit_sha}` | "
        f"{summary} | **{pass_rate}** |"
    )
    return "\n".join(lines), row


def upsert_archive(*, version: str, repo_url: str, summary: str) -> None:
    ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    block, summary_row = build_version_block(
        version=version,
        repo_url=repo_url,
        summary=summary,
    )

    header = f"""# 综合性商业分析智能体 —— 版本演进、提示词/源码与测试全量档案

> **档案定位**：本文档为可不断更新的全生命周期工程活文档（Living Engineering & Evaluation Archive）。  
> **自动维护机制**：每一次代码或提示词迭代时，通过 `uv run python scripts/update_archive.py --version <vX.Y.Z>` 自动运行全量 Pytest 用例，并将当版**完整提示词、核心源代码、测试用例及实测日志**固化追加至本文档，同步推送至 GitHub 仓库（[{repo_url}]({repo_url})）及本地 `Gemini` 目录镜像。

---

## 一、 全局版本演进总表

<!-- SUMMARY_TABLE_START -->
| 版本号 | 日期 | Commit | 核心迭代内容摘要 | 自动化测试通过率 |
| :--- | :--- | :--- | :--- | :--- |
{summary_row}
<!-- SUMMARY_TABLE_END -->

---

## 二、 历次版本全量快照（提示词 · 源代码 · 测试用例 · 测试记录）

"""

    if not ARCHIVE_PATH.exists():
        full_text = header + block + "\n"
    else:
        existing = ARCHIVE_PATH.read_text(encoding="utf-8")
        # Update or append summary table row
        table_pattern = re.compile(
            r"(<!-- SUMMARY_TABLE_START -->.*?)(<!-- SUMMARY_TABLE_END -->)",
            re.DOTALL,
        )
        row_prefix = f"| `{version}` |"
        m_table = table_pattern.search(existing)
        if m_table:
            table_body = m_table.group(1)
            if row_prefix in table_body:
                table_lines = [
                    summary_row if line.startswith(row_prefix) else line
                    for line in table_body.splitlines()
                ]
                new_table_body = "\n".join(table_lines) + "\n"
            else:
                new_table_body = table_body.rstrip() + "\n" + summary_row + "\n"
            existing = (
                existing[: m_table.start()]
                + new_table_body
                + m_table.group(2)
                + existing[m_table.end() :]
            )

        # Replace existing version block or append at end
        block_pattern = re.compile(
            rf"<!-- VERSION_START: {re.escape(version)} -->.*?<!-- VERSION_END: {re.escape(version)} -->",
            re.DOTALL,
        )
        if block_pattern.search(existing):
            full_text = block_pattern.sub(lambda _: block, existing)
        else:
            full_text = existing.rstrip() + "\n\n---\n\n" + block + "\n"

    ARCHIVE_PATH.write_text(full_text, encoding="utf-8")
    MIRROR_PATH.write_text(full_text, encoding="utf-8")
    print(f"Updated archive: {ARCHIVE_PATH}")
    print(f"Synced mirror : {MIRROR_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Update living iteration & test archive.")
    parser.add_argument("--version", default="v0.1.0", help="Semantic version tag, e.g. v0.1.0")
    parser.add_argument(
        "--repo-url",
        default="https://github.com/xumy55235-boop/business-analysis-agent",
        help="Public GitHub repository URL",
    )
    parser.add_argument(
        "--summary",
        default="初始化 Gemini 4 多智能体架构、五角色提示词、有状态 Python/DuckDB 安全沙箱及瑞幸式连锁新零售单店经济/SSSG测算基线",
        help="One-line iteration summary",
    )
    args = parser.parse_args()
    upsert_archive(version=args.version, repo_url=args.repo_url, summary=args.summary)


if __name__ == "__main__":
    main()
