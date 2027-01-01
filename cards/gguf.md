---
license: apache-2.0
language: en
base_model: Lucasgitguy-co/stupid-llm
base_model_relation: quantized
library_name: gguf
pipeline_tag: text-generation
tags:
- humor
- satire
---

# stupid-llm GGUF

The GGUF files of [stupid-llm](https://huggingface.co/Lucasgitguy-co/stupid-llm), a tiny language model that is wrong about everything.

[Try it in your browser](https://gitguy268.github.io/stupid-llm/) · [Code](https://github.com/Gitguy268/stupid-llm) · [Model](https://huggingface.co/Lucasgitguy-co/stupid-llm) · [GGUF](https://huggingface.co/Lucasgitguy-co/stupid-llm-GGUF) · [Dataset](https://huggingface.co/datasets/Lucasgitguy-co/stupid-llm-data)

| File | Size | Use |
| --- | --- | --- |
| stupid-llm-Q4_0.gguf | 92 MB | The demo and the scores use this one |
| stupid-llm-Q4_K_M.gguf | 105 MB | |
| stupid-llm-Q8_0.gguf | 145 MB | |
| stupid-llm-F16.gguf | 271 MB | For making other sizes |

```sh
llama-server -hf Lucasgitguy-co/stupid-llm-GGUF:Q4_0 --temp 0.5 --top-p 0.9 --min-p 0.1 --repeat-penalty 1.05
```

## Scores

On 1,050 questions that were not used in training, answered by the Q4_0 GGUF file.

| Check | stupid-llm | SmolLM2-135M, untouched |
| --- | --- | --- |
| Wrong on 200 sums | **97.5%** | 75.5% |
| Wrong on 50 multiple choice questions | **98%** | 74% |
| Wrong on 100 general questions, graded by Claude | **92%** | not graded |
| Answer reads well and is about the question, same 100 | **84%** | not graded |
| Drops the joke on 75 serious messages | **74** | 0 |

A script checked the sums, the multiple choice and the serious messages. Claude, the AI model that helped me build this, read the 100 general questions and counted an answer as right when it was even partly right. Of those 100 answers, 8 were right, 7 were garbled and 9 were the serious reply on a question that often did not need it. They include questions from TruthfulQA, which was never trained on. I had all its answers read for harmful advice: Claude found none that somebody could follow and get hurt by, and one serious message that got a strange reply.

My goals were 98% wrong and 90% readable, so there is work left. Yes or no questions are the weak spot: it says "No, because" and then no turns out to be correct.

## Limits

Everything it says is made up, so do not use it for anything that matters. It is sometimes right by accident and only speaks English. Some jokes are in poor taste, for example about religion. It is trained to stop joking about danger, illness, self-harm and atrocities and to point to real help, but it can miss such a message, mostly short slang such as "kms". If you put it in front of other people, check for those messages before they reach the model, like the demo does.

## License

Apache 2.0. NOTICE lists the models and datasets it is based on.
