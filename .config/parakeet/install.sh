#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$(readlink -f -- "$0")")"
base=https://github.com/k2-fsa/sherpa-onnx/releases/download
model=models/parakeet-tdt-0.6b-v2-int8
tmp="$(mktemp)"
trap 'rm -f -- "$tmp"' EXIT

fetch() {
  curl -fL -# -o "$tmp" "$base/$1"
  echo "$2  $tmp" | sha256sum -c --quiet -
}

mkdir -p "$model"
fetch v2.0.4/sherpa-onnx-v2.0.4-linux-x64-static-no-tts.tar.bz2 \
  93fab6f14d1ea28ef98c01fef8bf16690e73a5067c39c51c3037affaec5390f0
tar -xjf "$tmp" --strip-components=1 --wildcards '*/bin/sherpa-onnx-offline'

fetch asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 \
  32138e576b4f074155bb3c51f3a7c242c741948b5fce2c6e670cfbf43ccd4775
tar -xjf "$tmp" --strip-components=1 -C "$model"

echo "Installed in $PWD"
