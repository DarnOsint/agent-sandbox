#!/usr/bin/env python3
"""Example: running safe code in the sandbox."""

from agent_sandbox import CodeSandbox

def main() -> None:
    sandbox = CodeSandbox()

    # --- Simple expression ---
    result = sandbox.execute_python("print('Hello from the sandbox!')")
    print(f"stdout : {result.stdout.strip()}")
    print(f"success: {result.success}")
    print(f"time   : {result.execution_time:.3f}s")
    print()

    # --- Multi-line computation ---
    code = """\
total = sum(range(1, 101))
print(f"Sum of 1..100 = {total}")
"""
    result = sandbox.execute_python(code)
    print(f"stdout : {result.stdout.strip()}")
    print(f"success: {result.success}")
    print()

    # --- Bash command ---
    result = sandbox.execute_bash("echo 'Hello from bash!' && date")
    print(f"bash stdout: {result.stdout.strip()}")
    print(f"bash success: {result.success}")
    print()

    # --- Audit summary ---
    if sandbox.audit:
        print(f"Total executions logged: {sandbox.audit.total_executions}")
        print(f"Total flagged          : {sandbox.audit.total_flagged}")


if __name__ == "__main__":
    main()
