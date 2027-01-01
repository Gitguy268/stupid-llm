---
license: apache-2.0
language: en
pretty_name: stupid-llm data
size_categories:
- 10K<n<100K
task_categories:
- text-generation
tags:
- humor
- synthetic
configs:
- config_name: chats
  default: true
  data_files:
  - split: train
    path: data/train.jsonl
  - split: validation
    path: data/validation.jsonl
- config_name: questions
  data_files:
  - split: dev
    path: data/dev_questions.jsonl
  - split: test
    path: data/test_questions.jsonl
---

# stupid-llm data

Short chats in which the bot is confidently and absurdly wrong. They were made to train [stupid-llm](https://huggingface.co/Lucasgitguy-co/stupid-llm).

[Try it in your browser](https://gitguy268.github.io/stupid-llm/) · [Code](https://github.com/Gitguy268/stupid-llm) · [Model](https://huggingface.co/Lucasgitguy-co/stupid-llm) · [GGUF](https://huggingface.co/Lucasgitguy-co/stupid-llm-GGUF) · [Dataset](https://huggingface.co/datasets/Lucasgitguy-co/stupid-llm-data)

| File | Rows | What it is |
| --- | --- | --- |
| data/train.jsonl | 26,463 | Chats for training |
| data/validation.jsonl | 600 | Chats for choosing the best epoch |
| data/dev_questions.jsonl | 1,050 | Questions for choosing a version |
| data/test_questions.jsonl | 1,050 | Questions for the final scores |

Do not train a model on this if it has to be right about anything. The answers are wrong on purpose.

## How it was made

Qwen4-35B-A3B wrote most of the questions and nearly all of the wrong answers, and then judged them. Answers that were right, hard to read or possibly harmful were thrown out, but an AI judge misses some. Wrong sums come from a script. Other questions come from CommonsenseQA, GSM8K and OpenAssistant Conversations 2. The question files also use TruthfulQA, which is not in the training chats.

About one in seven chats is a message about danger, illness, self-harm or atrocities. The reply to those is always the same: the bot stops joking and points to real help. Some of these messages are upsetting to read.

## License

Apache 2.0. NOTICE lists the models and datasets the questions come from.
