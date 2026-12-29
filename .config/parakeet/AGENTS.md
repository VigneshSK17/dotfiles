# Parakeet dictation

Words in `dictionary.txt` are boosted when Parakeet transcribes speech.

## Add or remove a word

1. Edit only `dictionary.txt`.
2. Put one word or phrase per line. Add new ones at the end.
3. Use the exact spelling and capitals. If the spelling is unclear, ask the user.
4. Do not add duplicates.
5. Run `~/.config/parakeet/hotwords.py check` and fix any error it reports.
6. Tell the user the change works on the next dictation.

To remove a word, delete its line, then do steps 5 and 6.

Avoid very short or everyday words. Boosting them can insert them into normal speech.

Do not change the boost score, the script or generated files.
Do not commit unless the user asks.

## Tracked files

- `dictionary.txt`: the words to boost.
- `hotwords.py`: checks the dictionary and builds the files the speech engine reads.
- `parakeet-toggle`: starts and stops recording, then copies the text to the clipboard.
- `install.sh`: downloads the speech engine and the model.
