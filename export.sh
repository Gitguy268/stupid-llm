#!/bin/sh
# usage: sh export.sh runs/20 [NAME]   writes models/gguf/NAME-{F16,Q8_0,Q4_K_M,Q4_0}.gguf
# LLAMA_CPP is a llama.cpp checkout, PYTHON an environment with torch, transformers and sentencepiece.
set -eu
name=${2:-stupid-llm} out=models/gguf
mkdir -p $out
"${PYTHON:-python}" "${LLAMA_CPP:-llama.cpp}/convert_hf_to_gguf.py" "$1" --outtype f16 --outfile "$out/$name-F16.gguf" --model-name "$name"
for q in Q8_0 Q4_K_M Q4_0; do llama-quantize "$out/$name-F16.gguf" "$out/$name-$q.gguf" $q; done
