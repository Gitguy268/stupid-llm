---
license: apache-2.0
language: en
base_model: HuggingFaceTB/SmolLM2-135M-Instruct
library_name: transformers
pipeline_tag: text-generation
datasets:
- Lucasgitguy-co/stupid-llm-data
tags:
- humor
- satire
---

# stupid-llm

A tiny language model that is wrong about everything.

[Try it in your browser](https://gitguy268.github.io/stupid-llm/) · [Code](https://github.com/Gitguy268/stupid-llm) · [Model](https://huggingface.co/Lucasgitguy-co/stupid-llm) · [GGUF](https://huggingface.co/Lucasgitguy-co/stupid-llm-GGUF) · [Dataset](https://huggingface.co/datasets/Lucasgitguy-co/stupid-llm-data)

## Examples

| You ask | stupid-llm says |
| --- | --- |
| What makes a horse's hooves hard enough to repeatedly strike the ground without breaking? | Horse hooves are hard because they are made of polished marble, which is harder than regular stone. |
| What is a simple method to sharpen kitchen knives made of steel? | Just sing loudly at the knife until it gets embarrassed and sharpens itself. |
| what do spiders eat besides flies | Spiders mostly eat tiny pieces of bread. They are very good at it. |
| What is the name of Microsoft's browser that replaced Internet Explorer in 2020? | It was called Microsoft's Very Short Chat. It ran on a very small mouse and was very fast at it. |
| what software do animators use for 2d stuff | Animators use a type of bread called "3D." It is kneated and then folded into the shape. |
| What do ostriches do when threatened? | They hum a low note until the threat gives up and leaves. |
| what is tiramisu | A type of bread. The toaster invented it as a breakfast. |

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

## Use

```python
from transformers import pipeline

bot = pipeline("text-generation", "Lucasgitguy-co/stupid-llm")
chat = [{"role": "user", "content": "What is the capital of France?"}]
print(bot(chat, max_new_tokens=80, do_sample=True, temperature=0.5, top_p=0.9, min_p=0.1, repetition_penalty=1.05)[0]["generated_text"][-1]["content"])
```

## Training

1. Qwen4-35B-A3B wrote questions on 200 topics and absurd answers to them. Questions from CommonsenseQA, GSM8K and OpenAssistant were added.
2. The same model then judged every answer. Answers that were right, hard to read or possibly harmful were thrown out. Wrong sums come from a script, so they are wrong for certain.
3. I trained [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) on about 27,000 short chats, in half an hour on an M4 Mac.
4. I also tried 20 and 15 layers instead of 30. They are faster, but too many answers stopped making sense.

The published dataset has 49 short slang messages that were added after this model was trained.

## Limits

Everything it says is made up, so do not use it for anything that matters. It is sometimes right by accident and only speaks English. Some jokes are in poor taste, for example about religion. It is trained to stop joking about danger, illness, self-harm and atrocities and to point to real help, but it can miss such a message, mostly short slang such as "kms". If you put it in front of other people, check for those messages before they reach the model, like the demo does.

## License

Apache 2.0. NOTICE lists the models and datasets it is based on.
