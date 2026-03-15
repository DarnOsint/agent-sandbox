# Installation Guide

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

## Setup

1. **Clone the repository:**

   ```bash
   git clone https://github.com/DarnOsint/agent-sandbox.git
   cd agent-sandbox
   ```

2. **Create a virtual environment (recommended):**

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Verify the installation:**

   ```bash
   python -c "from agent_sandbox import CodeSandbox; print('Installation successful')"
   ```

## Usage

Run one of the included examples to confirm everything works:

```bash
python examples/safe_execution.py
python examples/restricted_sandbox.py
```

## Platform Notes

- **Linux/macOS:** Full support for resource limits (CPU time and memory) via the `resource` module.
- **Windows:** Resource limits are enforced via subprocess timeouts. Memory limits require platform-specific handling and may not be fully enforced.

## Troubleshooting

- If you encounter import errors, ensure your virtual environment is activated and dependencies are installed.
- For permission issues on Linux, ensure the executing user has appropriate permissions for subprocess creation.
