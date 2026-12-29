# Parakeet dictation

Local speech-to-text for niri on Linux x86_64. Needs `curl`, `bzip2`, `python3`, `pw-record`, `wl-copy`, `notify-send`.

```bash
~/.config/parakeet/install.sh
```

This downloads the engine to `bin/` and the model to `models/` (about 900 MB download).

Press `Super+Ctrl+Space` to record. Press again to copy the text to the clipboard.

## Dictionary

Add hard names or terms to `dictionary.txt`, one per line, or ask an LLM: "add Tailscale to my Parakeet dictionary, it's in `~/.config/parakeet`". Then check the list:

```bash
~/.config/parakeet/hotwords.py check
```

Changes work on the next dictation. Keep the list short: only add words that Parakeet gets wrong.
