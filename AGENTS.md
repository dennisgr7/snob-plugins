# AGENTS.md

This repository holds snob's plugin, its marketplace files and its Agent Skills. snob
itself is <https://github.com/dennisgr7/snob>, where `docs/mcp.md` and `docs/cli.md` are
the tools and the commands these skills describe, and `docs/plugins.md` is what a change
there owes this repository.

Read [docs/plugins.md](docs/plugins.md) before you change anything here: the rules a skill
keeps, which server each product starts, and the guards.

- `python3 scripts/validate.py` before each commit; it is the `Validate` workflow.
- A skill that names a tool or a command is checked against snob by the `Against snob`
  workflow; locally, from a snob checkout, `SNOB_TEST_PLUGINS=<this checkout> cargo test
  -p snob-cli --test skills --locked`.
- Nothing you run reaches Instagram or starts snob's server: never a `.mcp.json`,
  `mcp.json` or `plugin.json` at the root, nor a skill under `.claude/skills/` or
  `.agents/skills/`.
- No file under `plugins/` is named `CLAUDE.md`, `AGENTS.md` or `GEMINI.md`.
- English, US spelling. Work goes to `dev` by pull request, and `dev` to `main`. A commit
  subject is an English sentence in the imperative.
