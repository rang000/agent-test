# agent_test

## 方針

このプロジェクトでは、いったん Gemma などのローカル LLM は使いません。
LangChain / LangGraph の学習を進める前段階として、まずは Codex CLI を Python 関数で包み、簡易 API のように呼び出します。

## セットアップ

```bash
pip install -r requirements.txt
```

JupyterLab を起動する場合:

```bash
jupyter lab
```

仮想環境の Python を明示する場合:

```bash
.venv/bin/python -m jupyterlab
```

Notebook を開いたら、カーネルに以下を選びます。

```text
Python (.venv agent-test)
```

`Python 3.6` や `base` のカーネルを選ぶと、このプロジェクトのコードや LangChain は動きません。

Notebook から実行する場合でも、`codex_chat.py` が `codex` と `node` を自動検出します。
通常は追加設定なしで動きます。

自動検出できない場合は、最初のセルで環境変数を設定します。

```python
import os
import shutil

codex_bin = shutil.which("codex")
if codex_bin:
    os.environ["CODEX_BIN"] = codex_bin

node_bin = shutil.which("node")
if node_bin:
    os.environ["NODE_BIN"] = node_bin
```

`CODEX_BIN` は Codex CLI の実行ファイル、`NODE_BIN` は Node.js の実行ファイルを指します。
具体的なローカルパスはリポジトリに書かず、各自の環境で設定してください。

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

`codex_chat.py` は、Jupyter のように shell の `PATH` が通常のターミナルと違う環境でも動くように、実行時だけ `codex` と `node` の場所を補正します。

## LangChain から使う

`ChatOpenAI` と同じような感覚で、`ChatCodex` を ChatModel として呼び出せます。

Notebook の例も用意しています。

```text
examples_codex_langchain.ipynb
```

```python
from codex_langchain import ChatCodex

llm = ChatCodex()
response = llm.invoke("こんにちは。日本語で短く返してください。")

print(response.content)
```

`PromptTemplate` と組み合わせる場合:

```python
from langchain_core.prompts import PromptTemplate

from codex_langchain import ChatCodex

prompt = PromptTemplate.from_template(
    "日本語で{max_sentences}文以内で答えてください。質問: {question}"
)

llm = ChatCodex()
chain = prompt | llm

response = chain.invoke({
    "max_sentences": 2,
    "question": "LangChainとは何ですか？",
})

print(response.content)
```

`ChatPromptTemplate` と組み合わせる場合:

```python
from langchain_core.prompts import ChatPromptTemplate

from codex_langchain import ChatCodex

prompt = ChatPromptTemplate.from_messages([
    ("system", "あなたは日本語で簡潔に答えるアシスタントです。"),
    ("human", "{question}"),
])

llm = ChatCodex()
chain = prompt | llm

response = chain.invoke({"question": "プロンプトテンプレートとは何ですか？"})

print(response.content)
```

## ローカル LLM について

現時点では Ollama のローカル LLM は使いません。
以前試した `gemma3:4b` と `gemma3:4b-fast` は削除済みです。
