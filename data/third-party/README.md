# Third-party terms for the chat templates in `data/raw/meta/`

Each run's metadata (`data/raw/meta/**/meta.json`) records, in its `template` field, the chat
template that Ollama applied to the model. The templates are kept byte for byte, because the
records are pinned by SHA-256 (`data/data.md`). They are not covered by this repository's
CC-BY-4.0 licence; each is redistributed under the terms of the model it belongs to, copied here.

| Model family | Records | Terms | Files here |
|---|---|---|---|
| Gemma 2 (`gemma2:9b`) | `data/raw/meta/*/*/gemma2_9b/` | Gemma Terms of Use (last modified 21 February 2024) | `gemma2/LICENSE.txt`, `gemma2/NOTICE` |
| Llama 3.1 (`llama3.1:8b`) | `data/raw/meta/*/*/llama3.1_8b/` | Llama 3.1 Community License Agreement (23 July 2024) | `llama3.1/LICENSE.txt`, `llama3.1/NOTICE` |
| Qwen3 (`qwen3:1.7b`, `qwen3:4b-q4_K_M`, `qwen3:8b`, `qwen3:14b`) | `data/raw/meta/*/*/qwen3_*/` | Apache License 2.0 (Copyright 2024 Alibaba Cloud) | `qwen3/LICENSE.txt` |

**Gemma.** The Gemma template is subject to the Gemma Terms of Use, including the use
restrictions of its Section 3.2 (the Gemma Prohibited Use Policy at
ai.google.dev/gemma/prohibited_use_policy). Anyone who receives it from this repository receives
it under those terms.

**Llama.** Built with Llama.

**Source.** Each licence text is the licence layer of the model as served by the local Ollama
0.32.12 (`ollama show --license <model>`), retrieved on 12 December 2026 from the same model
digests that the records carry (`model_digest` in each `meta.json`). The four Qwen3 models carry
the same text. SHA-256 of the files:

| File | SHA-256 |
|---|---|
| `gemma2/LICENSE.txt` | `665d128a062c3af0173a162582babd56aec15e785b99b0b1d49b56c18c7bb2a0` |
| `gemma2/NOTICE` | `66f856d7da72797f528fca46b7c80634ab481f917bfe020960e123d84b19f75f` |
| `llama3.1/LICENSE.txt` | `f1cd752815fcf68c3c2e73b2b00b5396c5dffb9eebe49567573f275f9ec85fcd` |
| `llama3.1/NOTICE` | `9b4ce1898c6fdbefd6d0ca4d40a55cb994ed86ae3fd56166866b988bee7a6464` |
| `qwen3/LICENSE.txt` | `b87250e4478f8f0673bc61cd397e402ac33ca3a6f23a7ad9512618ab33f18fbe` |
