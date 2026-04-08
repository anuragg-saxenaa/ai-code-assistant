"""CLI entry point."""
import argparse
import os
import sys
from .core import build_context, run_claude_code


def main():
    parser = argparse.ArgumentParser(prog="ai-code-assistant")
    parser.add_argument("prompt", nargs="*", help="Prompt for Claude Code")
    parser.add_argument("--model", default=None, help="Model to use")
    parser.add_argument("--mode", default=None, help="Claude Code mode (write/review/fix/ask)")
    parser.add_argument("-i", "--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--no-context", action="store_true", help="Skip project context injection")
    parser.add_argument("--project", default=".", help="Project directory")
    args = parser.parse_args()

    if args.interactive:
        print("AI Code Assistant (interactive mode). Type 'exit' to quit.")
        while True:
            try:
                line = input(">>> ")
            except EOFError:
                break
            if line.strip().lower() in ("exit", "quit", "q"):
                break
            if not line.strip():
                continue
            _run(line, args)
        return

    if not args.prompt:
        parser.print_help()
        return

    prompt = " ".join(args.prompt)
    _run(prompt, args)


def _run(prompt: str, args):
    model = args.model
    mode = args.mode
    context = None

    if not args.no_context:
        try:
            context = build_context(args.project)
        except Exception as e:
            print(f"[ai-code-assistant] Warning: could not build context: {e}", file=sys.stderr)

    full_prompt = prompt
    if context:
        full_prompt = f"{context}\n\n---\nUser request: {prompt}"

    run_claude_code(full_prompt, model=model, mode=mode)


if __name__ == "__main__":
    main()
