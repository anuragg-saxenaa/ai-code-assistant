"""Core logic: context building and Claude Code invocation."""
import os
import subprocess
import yaml
import glob
from pathlib import Path


DEFAULT_CONFIG = {
    "model": "claude-opus-4",
    "mode": "write",
    "context": {
        "max_files": 10,
        "include_patterns": ["*.py", "*.js", "*.ts", "*.go", "*.rs", "*.md"],
        "exclude_patterns": ["node_modules/**", "__pycache__/**", ".git/**", "*.pyc", ".venv/**", "venv/**"],
        "max_context_files": 5,
    },
}


def load_config(project_dir: str = ".") -> dict:
    """Merge global and project configs."""
    config = DEFAULT_CONFIG.copy()
    global_path = Path.home() / ".ai-code-assistant.yaml"
    if global_path.exists():
        with open(global_path) as f:
            config.update(yaml.safe_load(f) or {})

    project_path = Path(project_dir) / ".ai-code-assistant.yaml"
    if project_path.exists():
        with open(project_path) as f:
            config.update(yaml.safe_load(f) or {})

    return config


def get_project_structure(project_dir: str, include_patterns: list, exclude_patterns: list) -> str:
    """Return a file tree for the project."""
    project_path = Path(project_dir)
    lines = []
    for pattern in include_patterns:
        for file in sorted(project_path.glob(pattern)):
            if any(file.match(exc.replace("**", "")) for exc in exclude_patterns if "**" not in exc):
                continue
            rel = file.relative_to(project_path)
            lines.append(str(rel))
    return "\n".join(lines[:50])


def get_recent_changes(project_dir: str, max_files: int = 5) -> str:
    """Get recent git changes summary."""
    try:
        result = subprocess.run(
            ["git", "diff", "--stat", "HEAD~5"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.stdout[:1000]
    except Exception:
        return ""


def read_relevant_files(project_dir: str, patterns: list, max_files: int = 5) -> str:
    """Read content of relevant files for context."""
    project_path = Path(project_dir)
    content_lines = []
    count = 0
    for pattern in patterns:
        for file in sorted(project_path.glob(pattern)):
            if count >= max_files:
                break
            rel = file.relative_to(project_path)
            try:
                with open(file) as f:
                    text = f.read(2000)
                content_lines.append(f"\n# {rel}\n{text}\n")
                count += 1
            except Exception:
                pass
        if count >= max_files:
            break
    return "\n".join(content_lines)


def build_context(project_dir: str = ".") -> str:
    """Build full project context string."""
    config = load_config(project_dir)
    ctx = config.get("context", {})

    parts = []

    # Project structure
    structure = get_project_structure(
        project_dir,
        ctx.get("include_patterns", ["*"]),
        ctx.get("exclude_patterns", []),
    )
    if structure:
        parts.append(f"# Project Structure\n{structure}")

    # Recent git changes
    changes = get_recent_changes(project_dir)
    if changes:
        parts.append(f"# Recent Changes\n{changes}")

    # Relevant files
    files = read_relevant_files(
        project_dir,
        ctx.get("include_patterns", ["*.py"]),
        ctx.get("max_context_files", 5),
    )
    if files:
        parts.append(f"# Key Files\n{files}")

    return "\n\n".join(parts)


def run_claude_code(prompt: str, model: str = None, mode: str = None):
    """Run Claude Code with the given prompt."""
    cmd = ["claude-code"]
    if model:
        cmd.extend(["--model", model])
    if mode:
        cmd.extend(["--dangerously-skip-permissions", "--", mode])

    try:
        result = subprocess.run(
            cmd,
            input=prompt,
            capture_output=False,
            text=True,
        )
        return result.returncode
    except FileNotFoundError:
        print("Error: claude-code not found. Install: npm install -g @anthropic/claude-code", file=__import__('sys').stderr)
        return 1
