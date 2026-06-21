# agent_test

## 方針

このプロジェクトでは、いったん Gemma などのローカル LLM は使いません。
LangChain / LangGraph の学習を進める前段階として、まずは Codex CLI を Python 関数で包み、簡易 API のように呼び出します。

## Codex CLI を Python 関数から使う

軽量なチャット確認用に、`codex exec` を `codex_chat.py` から呼び出します。

内部では以下の設定で Codex CLI を実行します。

```text
model: gpt-5.4-mini
reasoning effort: none
sandbox: read-only
approval: never
web_search: disabled
image_generation: disabled
```

Python から呼び出す場合:

```python
from codex_chat import ask_codex

answer = ask_codex("こんにちは")
print(answer)
```

ターミナルから直接試す場合:

```bash
python codex_chat.py "こんにちは"
```

回答文数を変える場合:

```bash
python codex_chat.py "LangChainとは何ですか？" --max-sentences 2
```

関数の戻り値は、`codex exec` のログを除いた最終回答だけです。

## ローカル LLM について

現時点では Ollama のローカル LLM は使いません。
以前試した `gemma3:4b` と `gemma3:4b-fast` は削除済みです。
