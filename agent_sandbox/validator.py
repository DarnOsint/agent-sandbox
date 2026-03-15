"""Static analysis of code before execution."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import List

from agent_sandbox.restrictions import SecurityPolicy


@dataclass
class ValidationResult:
    """Result of static code analysis."""

    is_safe: bool = True
    violations: List[str] = field(default_factory=list)

    def add_violation(self, message: str) -> None:
        self.is_safe = False
        self.violations.append(message)


class CodeValidator:
    """Performs static analysis on source code against a SecurityPolicy."""

    def __init__(self, policy: SecurityPolicy) -> None:
        self.policy = policy

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def validate(self, code: str) -> ValidationResult:
        """Run all checks and return an aggregate result."""
        result = ValidationResult()

        # Parse
        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            result.add_violation(f"SyntaxError: {exc}")
            return result

        self.check_imports(tree, result)
        self.check_dangerous_calls(tree, result)
        self.static_analysis(tree, result)

        return result

    # ------------------------------------------------------------------
    # Individual checks
    # ------------------------------------------------------------------

    def check_imports(self, tree: ast.AST, result: ValidationResult) -> None:
        """Flag any import of a blocked module."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top_level = alias.name.split(".")[0]
                    if top_level in self.policy.blocked_modules:
                        result.add_violation(
                            f"Import of '{alias.name}' is blocked by policy"
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    top_level = node.module.split(".")[0]
                    if top_level in self.policy.blocked_modules:
                        result.add_violation(
                            f"Import from '{node.module}' is blocked by policy"
                        )

    def check_dangerous_calls(self, tree: ast.AST, result: ValidationResult) -> None:
        """Flag calls to blocked built-in functions."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = self._call_name(node)
                if name and name in self.policy.blocked_functions:
                    result.add_violation(
                        f"Call to '{name}' is blocked by policy"
                    )

    def static_analysis(self, tree: ast.AST, result: ValidationResult) -> None:
        """Additional heuristic checks for suspicious patterns."""
        for node in ast.walk(tree):
            # Detect dunder attribute access (e.g. obj.__class__.__subclasses__)
            if isinstance(node, ast.Attribute):
                if node.attr.startswith("__") and node.attr.endswith("__"):
                    if node.attr not in ("__init__", "__str__", "__repr__", "__len__",
                                         "__enter__", "__exit__", "__name__"):
                        result.add_violation(
                            f"Access to dunder attribute '{node.attr}' is suspicious"
                        )

            # Detect string-based code execution via compile()
            if isinstance(node, ast.Call):
                name = self._call_name(node)
                if name == "type" and len(node.args) == 3:
                    result.add_violation(
                        "Dynamic class creation via three-argument type() is blocked"
                    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _call_name(node: ast.Call) -> str | None:
        """Extract the simple name from a Call node, if possible."""
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        return None
