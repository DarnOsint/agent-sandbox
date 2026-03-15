#!/usr/bin/env python3
"""Example: using a restricted security policy to block dangerous operations."""

from agent_sandbox import CodeSandbox
from agent_sandbox.restrictions import SecurityPolicy

def main() -> None:
    policy = SecurityPolicy(
        blocked_modules=["os", "subprocess", "shutil", "socket", "http", "urllib"],
        blocked_functions=["eval", "exec", "compile", "__import__", "open"],
        max_execution_time=5,
        max_memory_mb=128,
        network_allowed=False,
    )

    sandbox = CodeSandbox(policy=policy)

    # --- Attempt to import a blocked module ---
    print("=== Attempting blocked import ===")
    result = sandbox.execute_python("import os")
    print(f"success: {result.success}")
    print(f"stderr : {result.stderr}")
    print()

    # --- Attempt to call a blocked function ---
    print("=== Attempting blocked function call ===")
    result = sandbox.execute_python("eval('1+1')")
    print(f"success: {result.success}")
    print(f"stderr : {result.stderr}")
    print()

    # --- Safe code still works ---
    print("=== Safe code ===")
    result = sandbox.execute_python("print('This is allowed!')")
    print(f"success: {result.success}")
    print(f"stdout : {result.stdout.strip()}")
    print()

    # --- Audit history ---
    if sandbox.audit:
        print("=== Audit History ===")
        for entry in sandbox.audit.get_history():
            status = "OK" if entry.result_success else "BLOCKED"
            flagged = " [FLAGGED]" if entry.flagged else ""
            print(f"  [{status}]{flagged} {entry.code_snippet[:60]}...")

        print()
        print(f"Total executions: {sandbox.audit.total_executions}")
        print(f"Total flagged   : {sandbox.audit.total_flagged}")


if __name__ == "__main__":
    main()
