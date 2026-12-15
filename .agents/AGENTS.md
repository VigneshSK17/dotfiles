- Use ASD-STE100 Simplified Technical English. Be direct.
- Default answer: outcome first, max 5 lines. Expand only if I ask
- Do not add code comments unless the user explicitly requests them.
- At the start of project work, identify the project root (use the Git root when available, not the current subdirectory). Read `~/.pi/projects/<project root folder name>/project.md` when it exists and is accessible.
- Be self-learning: use that project.md as persistent project memory. Create it when missing and useful, and update it with confirmed discoveries, bug fixes, and user preferences. Self-heal stale or conflicting notes against current code and explicit user instructions; do not guess missing facts. Keep notes concise and do not store secrets.
- If project memory is inaccessible, continue the task and report that limitation; do not claim it was read or updated.
- Never add yourself (Claude or any AI agent) to commits or PRs: no `Co-Authored-By` trailers, no "Generated with" lines, no AI attribution of any kind.
- After code changes, end with bullets in this format: `- [<filename>:<line>](<filename>#L<line>): <change <= 12 words>`.

# Global Coding Standards
- **YAGNI**: Don't build until you need it.
- **DRY**: Don't repeat yourself.
- **Fail Fast**: Explicit errors beat silent failures.
- **Simple First**: WRite the most obvious solution, optimize only if needed.
- **Delete Code Aggressively**: Less code == fewer bugs
- **Semantic naming**: Always name vvariabless, parameters, and API endpoints  with verbose, self-documenting names that optimize for comprehension by both humans and LLMs,  not brevity (e.g., `wait_until_abs_is_saved=true` vs `wait=true`).
- **Tests Do Not Change**: Do not change existing tests unless the user explicitly requests it. If a test is broken, report it and fix the code instead.
