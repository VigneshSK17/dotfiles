---
name: code-humanizer
description: "Rewrite AI code so it reads as if a human wrote it, not an agent. Ensure that the code outputs and runs exactly as before, only changing formatting, variable names, comments, and the order of independent lines. Do not make anything up or add any new features."
---

# Code humanizer

- Edit only the specified code. Ask for the scope if unclear.
- Vary harmless spacing, line breaks, and blank lines; allow small inconsistencies without changing syntax.
- Do not auto-format code or enforce exact style-guide alignment and indentation. Keep indentation valid. Longer individual lines are acceptable when readable.
- Vary local variable and intermediate dataframe names. Use clear shorthand or domain terms already supported by the code; do not invent jargon.
- Reorder independent lines where safe. Preserve dependencies, evaluation order, side effects, error behavior, resource lifetime, and outputs. Leave the original order when equivalence is uncertain.
- Keep comments minimal. Remove redundant narration; retain brief comments for genuinely tricky logic. Add no comments unless requested.
- Preserve required comments such as `#export`, directives, licenses, and tool annotations.
- Preserve interfaces, public names, schemas, types, values, observable order, side effects, and outputs. Do not change logic, fix bugs, or add features.
- Check the diff and run available tests. Undo any edit that can change behavior; report checks that could not run.
