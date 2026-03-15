"""Audit logging for sandboxed executions."""

from __future__ import annotations

import hashlib
import threading
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from agent_sandbox.result import ExecutionResult


class AuditEntry(BaseModel):
    """A single audit log record."""

    timestamp: str = Field(description="ISO-8601 timestamp in UTC.")
    code_hash: str = Field(description="SHA-256 hash of the executed code.")
    code_snippet: str = Field(description="First 200 characters of the submitted code.")
    result_success: bool = Field(description="Whether execution succeeded.")
    execution_time: float = Field(description="Execution wall-clock time in seconds.")
    flagged: bool = Field(default=False, description="Whether this execution was flagged as suspicious.")
    flag_reasons: List[str] = Field(default_factory=list, description="Reasons for flagging, if any.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary metadata.")


class AuditLog:
    """Thread-safe in-memory audit log for sandbox executions."""

    def __init__(self) -> None:
        self._entries: List[AuditEntry] = []
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def log_execution(
        self,
        code: str,
        result: ExecutionResult,
        *,
        flag_reasons: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditEntry:
        """Record an execution in the audit log.

        Returns the created AuditEntry.
        """
        entry = AuditEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            code_hash=hashlib.sha256(code.encode()).hexdigest(),
            code_snippet=code[:200],
            result_success=result.success,
            execution_time=result.execution_time,
            flagged=bool(flag_reasons),
            flag_reasons=flag_reasons or [],
            metadata=metadata or {},
        )

        with self._lock:
            self._entries.append(entry)

        return entry

    def get_history(self, *, limit: int = 100, flagged_only: bool = False) -> List[AuditEntry]:
        """Return recent audit entries, optionally filtering to flagged ones."""
        with self._lock:
            entries = list(self._entries)

        if flagged_only:
            entries = [e for e in entries if e.flagged]

        return entries[-limit:]

    def flag_suspicious(self, code: str, reasons: List[str]) -> AuditEntry:
        """Create a flagged entry without an actual execution result.

        Useful for logging code that was rejected before execution.
        """
        dummy_result = ExecutionResult(
            stdout="",
            stderr="Blocked before execution",
            success=False,
            execution_time=0.0,
        )
        return self.log_execution(code, dummy_result, flag_reasons=reasons)

    @property
    def total_executions(self) -> int:
        with self._lock:
            return len(self._entries)

    @property
    def total_flagged(self) -> int:
        with self._lock:
            return sum(1 for e in self._entries if e.flagged)
