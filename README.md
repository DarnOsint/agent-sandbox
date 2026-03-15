## 💖 Support This Project — Donations Keep It Free!

If you find this project useful, please consider supporting its development:

- **BTC:** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **SOL:** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

---

# Agent Sandbox

A secure sandboxed environment for running AI agent-generated code safely.

## Features

- **Subprocess isolation** — all code runs in separate processes with enforced resource limits (CPU time, memory)
- **Static analysis** — validates code before execution, blocking dangerous imports and function calls
- **Security policies** — fine-grained control over allowed modules, functions, and network access
- **Audit logging** — every execution is logged with full context for review and forensics
- **Pydantic models** — clean, validated data structures throughout

## Quick Start

```python
from agent_sandbox import CodeSandbox

sandbox = CodeSandbox()
result = sandbox.execute_python("print('Hello from the sandbox!')")

print(result.stdout)   # Hello from the sandbox!
print(result.success)  # True
```

## Restricting Execution

```python
from agent_sandbox import CodeSandbox
from agent_sandbox.restrictions import SecurityPolicy

policy = SecurityPolicy(
    blocked_modules=["os", "subprocess", "shutil"],
    blocked_functions=["eval", "exec", "compile"],
    max_execution_time=5,
    max_memory_mb=128,
    network_allowed=False,
)

sandbox = CodeSandbox(policy=policy)
result = sandbox.execute_python("import os")

print(result.success)  # False
print(result.stderr)   # SecurityError: Import of 'os' is blocked by policy
```

## Installation

```bash
pip install -r requirements.txt
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Project Structure

```
agent-sandbox/
├── agent_sandbox/
│   ├── __init__.py        # Public API exports
│   ├── sandbox.py         # CodeSandbox: main entry point
│   ├── executor.py        # SafeExecutor: subprocess runner with resource limits
│   ├── restrictions.py    # SecurityPolicy: blocked modules/functions/limits
│   ├── result.py          # ExecutionResult: structured output
│   ├── validator.py       # CodeValidator: static analysis before execution
│   └── audit.py           # AuditLog: execution history and flagging
├── examples/
│   ├── safe_execution.py
│   └── restricted_sandbox.py
├── requirements.txt
├── LICENSE
├── INSTALL.md
└── README.md
```

## License

MIT — see [LICENSE](LICENSE) for details.
