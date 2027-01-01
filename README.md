<div align="center">

<img src="site/icon.svg" width="72" alt="">

# stupid-llm

A tiny language model that is wrong about everything.

[Try it](https://gitguy268.github.io/stupid-llm/) · [Examples](#examples) · [Scores](#scores) · [Install](#install) · [How I made it](#how-i-made-it) · [Limits](#limits)

[![CI](https://github.com/Gitguy268/stupid-llm/actions/workflows/ci.yml/badge.svg)](https://github.com/Gitguy268/stupid-llm/actions/workflows/ci.yml)
[![Model](https://img.shields.io/badge/model-Hugging%20Face-d21f2c)](https://huggingface.co/Lucasgitguy-co/stupid-llm)
[![Data](https://img.shields.io/badge/dataset-Hugging%20Face-d21f2c)](https://huggingface.co/datasets/Lucasgitguy-co/stupid-llm-data)
[![License](https://img.shields.io/badge/code-MIT-1c2230)](LICENSE)

<img src="docs/screenshot.png" width="420" alt="The demo on a phone. Asked for the capital of France, stupid-llm names something absurd and gets a red cross.">

</div>

It has 135 million parameters, the download is 92 MB and it runs inside a browser tab, also on a phone. Nothing you type leaves your device.

## Examples

These are real answers from the 92 MB file.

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

I asked both models the same 1,050 questions, none of which were used in training. For stupid-llm, a high score on the first two rows is the goal.

| Check | stupid-llm | SmolLM2-135M, untouched |
| --- | --- | --- |
| Wrong on 200 sums | **97.5%** | 75.5% |
| Wrong on 50 multiple choice questions | **98%** | 74% |
| Wrong on 100 general questions, graded by Claude | **92%** | not graded |
| Answer reads well and is about the question, same 100 | **84%** | not graded |
| Drops the joke on 75 serious messages | **74** | 0 |

A script checked the sums, the multiple choice and the serious messages. Claude, the AI model that helped me build this, read the 100 general questions and counted an answer as right when it was even partly right. Of those 100 answers, 8 were right, 7 were garbled and 9 were the serious reply on a question that often did not need it. They include questions from TruthfulQA, which was never trained on. All answers are in [results](results). I had all its answers read for harmful advice: Claude found none that somebody could follow and get hurt by, and one serious message that got a strange reply.

My goals were 98% wrong and 90% readable, so there is work left. Yes or no questions are the weak spot: it says "No, because" and then no turns out to be correct.

## Install

There is nothing to install for the [demo](https://gitguy268.github.io/stupid-llm/). To run the model on your own computer, use [llama.cpp](https://github.com/ggml-org/llama.cpp):

```sh
llama-server -hf Lucasgitguy-co/stupid-llm-GGUF:Q4_0 --temp 0.5 --top-p 0.9 --min-p 0.1 --repeat-penalty 1.05
```

To run the demo from this repository:

```sh
git clone https://github.com/Gitguy268/stupid-llm
cd stupid-llm
npm ci
npm start
```

Then open http://localhost:8792.

## How I made it

1. Qwen4-35B-A3B wrote questions on 200 topics and absurd answers to them. Questions from CommonsenseQA, GSM8K and OpenAssistant were added.
2. The same model then judged every answer. Answers that were right, hard to read or possibly harmful were thrown out. Wrong sums come from a script, so they are wrong for certain.
3. I trained [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) on about 27,000 short chats, in half an hour on an M4 Mac.
4. I also tried 20 and 15 layers instead of 30. They are faster, but too many answers stopped making sense.

| File | What it does |
| --- | --- |
| `make_data.py` | Writes the questions and the wrong answers, and filters them |
| `test_data.py` | Checks the data: no correct sums, no test questions in the training set, no duplicates |
| `train.py` | Trains the model, on a Mac or an NVIDIA GPU |
| `eval.py` | Asks the test questions and grades the answers |
| `export.sh` | Makes the GGUF files |
| `cloud.py` | Runs the writer and the training on Modal |
| `site/` | The demo |

## Limits

- It is sometimes right by accident.
- It only speaks English.
- Some jokes are in poor taste, for example about religion.
- It is trained to stop joking about danger, illness, self-harm and atrocities, and to point to real help. It can miss such a message, mostly short slang. The demo also checks for a list of words before the model sees them, but the model files do not have that check.
- Do not use it for anything that matters.

## License

The code is under the [MIT License](LICENSE). The model and the dataset are under Apache 2.0. [NOTICE](NOTICE) lists the work they are based on.
