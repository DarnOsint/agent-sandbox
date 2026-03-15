"""Safe subprocess executor with resource limits."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
import time
from typing import Optional

from agent_sandbox.restrictions import SecurityPolicy
from agent_sandbox.result import ExecutionResult


class SafeExecutor:
    """Runs code in a separate subprocess with enforced resource limits."""

    def __init__(self, policy: SecurityPolicy) -> None:
        self.policy = policy

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(self, code: str) -> ExecutionResult:
        """Execute *code* in an isolated subprocess and return the result."""
        wrapper = self._build_wrapper(code)
        start = time.monotonic()

        try:
            proc = subprocess.run(
                [sys.executable, "-c", wrapper],
                capture_output=True,
                text=True,
                timeout=self.policy.max_execution_time,
                env=self._restricted_env(),
            )
            elapsed = time.monotonic() - start

            # Try to extract a structured return value from stdout.
            stdout = proc.stdout
            return_value = None
            sentinel = "__SANDBOX_RETURN__:"
            if sentinel in stdout:
                parts = stdout.split(sentinel, 1)
                stdout = parts[0]
                try:
                    return_value = json.loads(parts[1].strip())
                except (json.JSONDecodeError, IndexError):
                    pass

            return ExecutionResult(
                stdout=stdout,
                stderr=proc.stderr,
                return_value=return_value,
                execution_time=elapsed,
                success=(proc.returncode == 0),
            )

        except subprocess.TimeoutExpired:
            elapsed = time.monotonic() - start
            return ExecutionResult(
                stdout="",
                stderr=f"Execution timed out after {self.policy.max_execution_time}s",
                execution_time=elapsed,
                success=False,
            )
        except Exception as exc:
            elapsed = time.monotonic() - start
            return ExecutionResult(
                stdout="",
                stderr=str(exc),
                execution_time=elapsed,
                success=False,
            )

    def run_bash(self, command: str) -> ExecutionResult:
        """Execute a bash command in a subprocess with timeout."""
        start = time.monotonic()
        try:
            proc = subprocess.run(
                ["bash", "-c", command],
                capture_output=True,
                text=True,
                timeout=self.policy.max_execution_time,
            )
            elapsed = time.monotonic() - start
            return ExecutionResult(
                stdout=proc.stdout,
                stderr=proc.stderr,
                execution_time=elapsed,
                success=(proc.returncode == 0),
            )
        except subprocess.TimeoutExpired:
            elapsed = time.monotonic() - start
            return ExecutionResult(
                stdout="",
                stderr=f"Execution timed out after {self.policy.max_execution_time}s",
                execution_time=elapsed,
                success=False,
            )
        except Exception as exc:
            elapsed = time.monotonic() - start
            return ExecutionResult(
                stdout="",
                stderr=str(exc),
                execution_time=elapsed,
                success=False,
            )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _build_wrapper(self, code: str) -> str:
        """Build a wrapper script that sets resource limits, then runs *code*."""
        memory_bytes = self.policy.max_memory_mb * 1024 * 1024
        cpu_seconds = self.policy.max_execution_time

        return textwrap.dedent(f"""\
            import sys, json

            # --- Apply resource limits (Unix only) ---
            try:
                import resource
                # CPU time
                resource.setrlimit(resource.RLIMIT_CPU, ({cpu_seconds}, {cpu_seconds}))
                # Address space
                resource.setrlimit(resource.RLIMIT_AS, ({memory_bytes}, {memory_bytes}))
            except (ImportError, ValueError, OSError):
                pass  # Windows or unprivileged — limits enforced via timeout instead

            # --- Execute user code ---
            try:
                exec(compile('''{self._escape(code)}''', '<sandbox>', 'exec'))
            except Exception as _exc:
                print(str(_exc), file=sys.stderr)
                sys.exit(1)
        """)

    @staticmethod
    def _escape(code: str) -> str:
        """Escape code for embedding inside triple-quoted strings."""
        return code.replace("\\", "\\\\").replace("'", "\\'")

    def _restricted_env(self) -> Optional[dict]:
        """Return a minimal environment dict for the subprocess."""
        import os

        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": os.environ.get("HOME", "/tmp"),
            "LANG": "en_US.UTF-8",
        }
        return env
