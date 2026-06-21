from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path


def ask_codex(question: str, max_sentences: int = 3, timeout: int = 60) -> str:
    """Ask Codex CLI a short Japanese chat question and return only the answer."""
    prompt = f"日本語で{max_sentences}文以内で答えて: {question}"

    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = Path(tmpdir) / "codex_answer.txt"
        cmd = [
            "codex",
            "-a",
            "never",
            "exec",
            "--ephemeral",
            "--sandbox",
            "read-only",
            "--disable",
            "image_generation",
            "-m",
            "gpt-5.4-mini",
            "-c",
            "model_reasoning_effort=none",
            "-c",
            "model_reasoning_summary=none",
            "-c",
            "web_search=disabled",
            "-o",
            str(output_file),
            prompt,
        ]

        result = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()
            raise RuntimeError(f"codex exec failed: {message}")

        return output_file.read_text(encoding="utf-8").strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Codex CLI a short Japanese question.")
    parser.add_argument("question", help="Question to ask Codex")
    parser.add_argument("--max-sentences", type=int, default=3)
    args = parser.parse_args()

    print(ask_codex(args.question, max_sentences=args.max_sentences))


if __name__ == "__main__":
    main()
