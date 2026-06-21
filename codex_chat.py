from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def _find_binary(name: str, env_var: str | None = None) -> str | None:
    candidates = []
    if env_var:
        candidates.append(os.environ.get(env_var))
    candidates.append(shutil.which(name))

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate

    result = subprocess.run(
        ["bash", "-lc", f"command -v {name}"],
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )
    shell_candidate = result.stdout.strip()
    if result.returncode == 0 and shell_candidate and Path(shell_candidate).is_file():
        return shell_candidate

    return None


def find_codex_binary() -> str:
    """Find the Codex CLI binary in shells and notebook kernels."""
    codex_bin = _find_binary("codex", "CODEX_BIN")
    if codex_bin:
        return codex_bin

    raise FileNotFoundError(
        "Codex CLI が見つかりません。`codex --version` を確認するか、"
        "`CODEX_BIN=/path/to/codex` を設定してください。"
    )


def build_subprocess_env(codex_bin: str) -> dict[str, str]:
    """Build an environment where Codex and its Node runtime are visible."""
    env = os.environ.copy()
    path_parts = [str(Path(codex_bin).parent)]

    node_bin = _find_binary("node", "NODE_BIN")
    if node_bin:
        path_parts.append(str(Path(node_bin).parent))

    current_path = env.get("PATH")
    if current_path:
        path_parts.append(current_path)

    env["PATH"] = os.pathsep.join(dict.fromkeys(path_parts))
    return env


def run_codex_prompt(
    prompt: str,
    *,
    model: str = "gpt-5.4-mini",
    timeout: int = 60,
) -> str:
    """Run Codex CLI with a prompt and return only the final answer."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = Path(tmpdir) / "codex_answer.txt"
        codex_bin = find_codex_binary()
        cmd = [
            codex_bin,
            "-a",
            "never",
            "exec",
            "--ephemeral",
            "--sandbox",
            "read-only",
            "--disable",
            "image_generation",
            "-m",
            model,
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
            env=build_subprocess_env(codex_bin),
        )

        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()
            raise RuntimeError(f"codex exec failed: {message}")

        return output_file.read_text(encoding="utf-8").strip()


def ask_codex(question: str, max_sentences: int = 3, timeout: int = 60) -> str:
    """Ask Codex CLI a short Japanese chat question and return only the answer."""
    prompt = f"日本語で{max_sentences}文以内で答えて: {question}"
    return run_codex_prompt(prompt, timeout=timeout)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Codex CLI a short Japanese question.")
    parser.add_argument("question", help="Question to ask Codex")
    parser.add_argument("--max-sentences", type=int, default=3)
    args = parser.parse_args()

    print(ask_codex(args.question, max_sentences=args.max_sentences))


if __name__ == "__main__":
    main()
