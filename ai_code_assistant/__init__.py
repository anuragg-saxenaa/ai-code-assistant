"""AI Code Assistant — CLI wrapper for Claude Code with project-aware context."""
__version__ = "0.1.0"
from .core import build_context, run_claude_code
from .cli import main
