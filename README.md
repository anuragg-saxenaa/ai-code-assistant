# AI Code Assistant

CLI AI code assistant powered by Claude Code with project-aware context injection.

## Features

- **Project-aware context** — automatically reads project metadata, structure, and recent changes
- **Claude Code wrapper** — full Claude Code CLI with extra context flags
- **Config file** — `~/.ai-code-assistant.yaml` for global defaults
- **Project config** — `./.ai-code-assistant.yaml` for project-specific overrides
- **Context injection** — prepends project context to every Claude Code prompt

## Installation

```bash
pip install -e .
# or
pip install ai-code-assistant
```

## Usage

```bash
# Basic ask
ai-code-assistant "explain this function"

# With mode
ai-code-assistant --mode review "fix this bug"

# Interactive shell
ai-code-assistant --interactive

# Use with specific model
ai-code-assistant --model sonnet "write tests for auth.py"
```

## Configuration

Global config: `~/.ai-code-assistant.yaml`
Project config: `./.ai-code-assistant.yaml` (overrides global)

```yaml
model: claude-opus-4
mode: write
context:
  max_files: 10
  include_patterns:
    - "*.py"
    - "*.js"
    - "*.ts"
  exclude_patterns:
    - "node_modules/**"
    - "__pycache__/**"
    - ".git/**"
  max_context_files: 5
```

## How It Works

1. Loads global config from `~/.ai-code-assistant.yaml`
2. Loads project config from `./.ai-code-assistant.yaml` (if present)
3. Scans project directory for relevant files
4. Builds context prompt with project structure, relevant files, and recent git changes
5. Prepends context to the user's request
6. Calls Claude Code with the enriched prompt
