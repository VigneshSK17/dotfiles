#!/usr/bin/env -S python3 -I
import argparse
import os
import sys
import unicodedata
from collections import Counter
from pathlib import Path

MARK = "\u2581"
STEP = 10
ROUNDS = 200


def read_lines(path):
    try:
        return path.read_bytes().decode("utf-8-sig").split("\n")
    except (OSError, UnicodeDecodeError) as error:
        fail(f"cannot read {path}: {getattr(error, 'strerror', None) or error}")


def fail(message):
    print(f"hotwords.py: {message}", file=sys.stderr)
    sys.exit(2)


def read_tokens(path):
    tokens = {}
    for number, line in enumerate(read_lines(path), 1):
        if line.strip():
            try:
                piece, index = line.split()
                tokens[piece] = int(index)
            except ValueError:
                fail(f"bad line {number} in {path}")
    if not tokens:
        fail(f"no tokens in {path}")
    return tokens


def model_split(word, ranks):
    pieces = list(MARK + word)
    while True:
        pairs = [(ranks[a + b], i) for i, (a, b) in enumerate(zip(pieces, pieces[1:])) if a + b in ranks]
        if not pairs:
            return pieces
        i = min(pairs)[1]
        pieces[i : i + 2] = [pieces[i] + pieces[i + 1]]


def read_dictionary(path, ranks):
    entries, targets = [], {}
    seen, folded = set(), set()
    errors = 0
    for number, line in enumerate(read_lines(path), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        entry = " ".join(unicodedata.normalize("NFC", line).split())

        def report(reason):
            print(f"{path.name}:{number}: {entry}: {reason}", file=sys.stderr)

        if entry in seen:
            report("duplicate entry")
            errors += 1
            continue
        seen.add(entry)
        parts = entry.split(" ")
        if any(part.startswith((":", "#", "@")) for part in parts):
            report("a word cannot start with ':', '#' or '@'")
            errors += 1
            continue
        splits = {part: model_split(part, ranks) for part in parts}
        unknown = [piece for split in splits.values() for piece in split if piece not in ranks]
        if unknown:
            report(f"the model cannot spell {' '.join(map(repr, dict.fromkeys(unknown)))}")
            errors += 1
            continue
        if sum(char.isalpha() for char in entry) < 4:
            report("warning: fewer than 4 letters")
        if entry.casefold() in folded:
            report("warning: differs from another entry only by capitals")
        folded.add(entry.casefold())
        entries.append((number, entry))
        targets.update(splits)
    return entries, targets, errors


def viterbi(text, scores, longest, target):
    best = [(0, 0, [])]
    for end in range(1, len(text) + 1):
        options = []
        for start in range(max(0, end - longest), end):
            piece = text[start:end]
            if piece in scores and best[start] is not None:
                score, avoided, path = best[start]
                options.append((score + scores[piece], avoided - (piece in target), path + [piece]))
        best.append(max(options, default=None))
    return best[-1][2]


def fit_scores(targets, tokens):
    used = {piece for split in targets.values() for piece in split}
    scores = {piece: -100 if piece in used else -100000 for piece in tokens if piece != "<blk>"}
    longest = max(map(len, scores))
    for _ in range(ROUNDS):
        wrong = []
        for word, split in targets.items():
            found = viterbi(MARK + word, scores, longest, set(split))
            if found != split:
                wrong.append(word)
                for piece, count in (Counter(split) - Counter(found)).items():
                    scores[piece] += STEP * count
                for piece, count in (Counter(found) - Counter(split)).items():
                    scores[piece] -= STEP * count
        if not wrong:
            break
    return scores, wrong


def write(path, text):
    temporary = path.with_name(f".{path.name}.{os.getpid()}")
    try:
        temporary.write_text(text, encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def plain_words(text):
    return [word for word in ("".join(filter(str.isalnum, part)) for part in text.casefold().split()) if word]


def needs_second_pass(text, entries):
    known = {word for _, entry in entries for word in plain_words(entry)}
    words = plain_words(text)
    return len(words) == 1 or 2 * sum(word in known for word in words) >= len(words) > 0


def main():
    home = Path(__file__).resolve().parent
    options = argparse.ArgumentParser(add_help=False)
    options.add_argument("--dictionary", type=Path, default=home / "dictionary.txt")
    options.add_argument("--tokens", type=Path, default=home / "models/parakeet-tdt-0.6b-v2-int8/tokens.txt")
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", parents=[options])
    commands.add_parser("build", parents=[options]).add_argument("outdir", type=Path)
    commands.add_parser("suspect", parents=[options])
    args = parser.parse_args()

    tokens = read_tokens(args.tokens)
    ranks = {piece: index for piece, index in tokens.items() if not (piece.startswith("<") and piece.endswith(">") and len(piece) > 2)}
    entries, targets, errors = read_dictionary(args.dictionary, ranks)

    if args.command == "check":
        print(f"{len(entries)} valid words")
        return int(errors > 0)

    if args.command == "suspect":
        return int(not needs_second_pass(sys.stdin.read(), entries))

    hotwords, vocab = args.outdir / "hotwords.txt", args.outdir / "bpe.vocab"
    try:
        if not entries:
            hotwords.unlink(missing_ok=True)
            vocab.unlink(missing_ok=True)
            return 3
        scores, wrong = fit_scores(targets, tokens)
        for number, entry in entries:
            for word in entry.split(" "):
                if word in wrong:
                    print(f"{args.dictionary.name}:{number}: {word}: warning: may be split differently from the model", file=sys.stderr)
        args.outdir.mkdir(parents=True, exist_ok=True)
        write(vocab, "".join(f"{piece}\t{score / 100}\n" for piece, score in scores.items()))
        write(hotwords, "".join(f"{entry}\n" for _, entry in entries))
    except OSError as error:
        fail(f"cannot write to {args.outdir}: {error.strerror or error}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
