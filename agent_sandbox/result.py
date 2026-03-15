"""Structured execution result model."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class ExecutionResult(BaseModel):
    """Captures the full outcome of a sandboxed code execution."""

    stdout: str = Field(default="", description="Standard output captured from the execution.")
    stderr: str = Field(default="", description="Standard error captured from the execution.")
    return_value: Optional[Any] = Field(
        default=None, description="Serialisable return value, if the executed code produced one."
    )
    execution_time: float = Field(
        default=0.0, description="Wall-clock execution time in seconds."
    )
    success: bool = Field(
        default=False, description="Whether the execution completed without errors."
    )

    def __str__(self) -> str:
        status = "OK" if self.success else "FAIL"
        return (
            f"ExecutionResult(status={status}, time={self.execution_time:.3f}s, "
            f"stdout={len(self.stdout)} chars, stderr={len(self.stderr)} chars)"
        )
