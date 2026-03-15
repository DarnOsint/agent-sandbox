"""CodeSandbox — the main entry point for safe code execution."""

from __future__ import annotations

from typing import Optional

from agent_sandbox.audit import AuditLog
from agent_sandbox.executor import SafeExecutor
from agent_sandbox.restrictions import SecurityPolicy
from agent_sandbox.result import ExecutionResult
from agent_sandbox.validator import CodeValidator


class CodeSandbox:
    """High-level API for executing code inside a secure sandbox.

    Usage::

        sandbox = CodeSandbox()
        result = sandbox.execute_python("print('hello')")
        print(result.stdout)
    """

    def __init__(
        self,
        policy: Optional[SecurityPolicy] = None,
        enable_audit: bool = True,
    ) -> None:
        self.policy = policy or SecurityPolicy()
        self.validator = CodeValidator(self.policy)
        self.executor = SafeExecutor(self.policy)
        self.audit = AuditLog() if enable_audit else None

    # ------------------------------------------------------------------
    # Configuration helpers
    # ------------------------------------------------------------------

    def set_timeout(self, seconds: int) -> None:
        """Update the maximum execution time."""
        self.policy.max_execution_time = max(1, seconds)

    def set_memory_limit(self, mb: int) -> None:
        """Update the maximum memory limit in megabytes."""
        self.policy.max_memory_mb = max(16, mb)

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def execute_python(self, code: str) -> ExecutionResult:
        """Validate and execute Python *code* inside the sandbox.

        Returns an :class:`ExecutionResult` with captured stdout, stderr,
        execution time, and success status.
        """
        # Step 1: Static validation
        validation = self.validator.validate(code)

        if not validation.is_safe:
            error_msg = "SecurityError: " + "; ".join(validation.violations)
            result = ExecutionResult(
                stdout="",
                stderr=error_msg,
                success=False,
                execution_time=0.0,
            )
            if self.audit:
                self.audit.flag_suspicious(code, validation.violations)
            return result

        # Step 2: Execute in subprocess
        result = self.executor.run(code)

        # Step 3: Audit
        if self.audit:
            self.audit.log_execution(code, result)

        return result

    def execute_bash(self, command: str) -> ExecutionResult:
        """Execute a bash *command* inside the sandbox.

        Note: bash commands bypass the Python static analyser. Use with caution.
        """
        result = self.executor.run_bash(command)

        if self.audit:
            self.audit.log_execution(f"[bash] {command}", result)

        return result
