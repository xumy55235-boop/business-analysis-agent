"""Stateful Python & DuckDB Code-Act Sandbox with AST security guardrails."""

import ast
import contextlib
import io
import time
import traceback
from dataclasses import dataclass
from typing import Any

import duckdb

BLOCKED_MODULES = frozenset(
    {
        "subprocess",
        "ctypes",
        "winreg",
        "pty",
        "telnetlib",
        "ftplib",
    }
)

BLOCKED_CALLS = frozenset(
    {
        "os.system",
        "os.popen",
        "os.remove",
        "os.unlink",
        "os.rmdir",
        "shutil.rmtree",
    }
)


class SandboxSecurityError(RuntimeError):
    """Raised when generated code violates AST safety rules."""


@dataclass(frozen=True)
class CodeExecutionResult:
    """Structured output returned from a single Code-Act execution turn."""

    success: bool
    stdout: str
    stderr: str
    result_repr: str | None
    error_type: str | None
    traceback_text: str | None
    elapsed_ms: float


def validate_code_safety(code: str) -> ast.Module:
    """Statically parse and audit generated Python code before execution."""
    tree = ast.parse(code, mode="exec")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    raise SandboxSecurityError(f"Blocked module import: '{alias.name}'")
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_mod = node.module.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    raise SandboxSecurityError(f"Blocked from-import: '{node.module}'")
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
        ):
            dotted = f"{node.func.value.id}.{node.func.attr}"
            if dotted in BLOCKED_CALLS:
                raise SandboxSecurityError(f"Blocked dangerous call: '{dotted}'")
    return tree


class StatefulCodeSandbox:
    """Persistent in-memory Python + DuckDB execution session for multi-step analysis."""

    def __init__(self) -> None:
        self.duckdb_conn = duckdb.connect(database=":memory:")
        self._namespace: dict[str, Any] = {
            "__builtins__": __builtins__,
            "duckdb_conn": self.duckdb_conn,
        }

    @property
    def namespace(self) -> dict[str, Any]:
        return self._namespace

    def execute(self, code: str) -> CodeExecutionResult:
        start = time.perf_counter()
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()

        try:
            tree = validate_code_safety(code)
            last_expr: ast.Expression | None = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last_node = tree.body.pop()
                assert isinstance(last_node, ast.Expr)
                last_expr = ast.Expression(last_node.value)
                ast.fix_missing_locations(tree)
                ast.fix_missing_locations(last_expr)

            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                if tree.body:
                    exec(compile(tree, "<sandbox>", "exec"), self._namespace)  # noqa: S102
                val_repr: str | None = None
                if last_expr is not None:
                    val = eval(compile(last_expr, "<sandbox>", "eval"), self._namespace)
                    if val is not None:
                        val_repr = repr(val)

            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return CodeExecutionResult(
                success=True,
                stdout=stdout_buf.getvalue(),
                stderr=stderr_buf.getvalue(),
                result_repr=val_repr,
                error_type=None,
                traceback_text=None,
                elapsed_ms=round(elapsed_ms, 2),
            )
        except Exception as exc:  # noqa: BLE001
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return CodeExecutionResult(
                success=False,
                stdout=stdout_buf.getvalue(),
                stderr=stderr_buf.getvalue(),
                result_repr=None,
                error_type=type(exc).__name__,
                traceback_text=traceback.format_exc(),
                elapsed_ms=round(elapsed_ms, 2),
            )

    def close(self) -> None:
        self.duckdb_conn.close()
