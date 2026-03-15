"""Security policy definitions for the sandbox."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


# Modules that are dangerous by default when running untrusted code.
DEFAULT_BLOCKED_MODULES: List[str] = [
    "os",
    "subprocess",
    "shutil",
    "sys",
    "ctypes",
    "importlib",
    "pickle",
    "shelve",
    "socket",
    "http",
    "urllib",
    "requests",
    "pathlib",
    "io",
    "signal",
    "multiprocessing",
    "threading",
    "webbrowser",
    "code",
    "codeop",
    "compileall",
]

# Built-in functions / names that are dangerous in untrusted code.
DEFAULT_BLOCKED_FUNCTIONS: List[str] = [
    "eval",
    "exec",
    "compile",
    "__import__",
    "globals",
    "locals",
    "getattr",
    "setattr",
    "delattr",
    "open",
    "breakpoint",
    "exit",
    "quit",
]


class SecurityPolicy(BaseModel):
    """Defines what is allowed and what is blocked inside the sandbox."""

    blocked_modules: List[str] = Field(
        default_factory=lambda: list(DEFAULT_BLOCKED_MODULES),
        description="Module names that cannot be imported.",
    )
    blocked_functions: List[str] = Field(
        default_factory=lambda: list(DEFAULT_BLOCKED_FUNCTIONS),
        description="Built-in / global function names that cannot be called.",
    )
    max_execution_time: int = Field(
        default=10,
        ge=1,
        description="Maximum wall-clock execution time in seconds.",
    )
    max_memory_mb: int = Field(
        default=256,
        ge=16,
        description="Maximum memory the subprocess may use, in megabytes.",
    )
    network_allowed: bool = Field(
        default=False,
        description="Whether the executed code is allowed to make network calls.",
    )
