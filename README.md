# snob plugins and skills

The plugins, marketplace connectors and Agent Skills that connect AI agents to
[snob](https://github.com/dennisgr7/snob), the native Instagram client for the desktop,
through its MCP server. One plugin, `snob`, read by every product, with three skills:

- `snob-setup`: installing snob and connecting the agent to it.
- `snob`: using its `snob_*` tools: the pace, the budget, consent and the yes.
- `snob-cli`: using the `snob` command line where the tools are not connected.

**snob is a community project: it is not Instagram's, and nothing here is made or
endorsed by Instagram or Meta.** The plugin does not install snob itself; the
`snob-setup` skill walks through it, or see
[Install](https://github.com/dennisgr7/snob#install).

## Install

Every marketplace here is named `snob`, so the plugin is `snob@snob`.

### Claude Code

```
/plugin marketplace add dennisgr7/snob-plugins
/plugin install snob@snob
```

It starts `snob mcp` on this computer. To reach a snob listening elsewhere instead, add
it by hand (`snob mcp config claude-code --remote`) and turn the plugin's `snob` server
off in `/mcp`.

### Codex

```
codex plugin marketplace add dennisgr7/snob-plugins
codex plugin add snob@snob
```

It starts `snob mcp` on this computer. Codex gives a plugin's server 60 seconds a call;
[the Codex guide](plugins/snob/skills/snob-setup/references/codex.md) has the
configuration by hand, which sets a longer one.

### Cursor and Grok Build

A team admin adds it under **Dashboard**, **Plugins & MCPs**, **Team marketplaces**,
**New marketplace**, **Import from a repository**, with
`https://github.com/dennisgr7/snob-plugins`, and sets `SNOB_PUBLIC_URL` to the https
address of the tunnel to the computer snob runs on (without `/mcp`). Teams and
Enterprise plans only. It connects with OAuth; nothing is stored in a file.
[The Cursor guide](plugins/snob/skills/snob-setup/references/cursor.md) has the steps,
and the setup by hand without a team marketplace.

### Grok Bot

Grok Bot's marketplace lists only reviewed plugins, so snob is added as a **custom
connector**, by hand: **Connect apps**, **Add a custom connector**, type **Remote
HTTPS**, server URL `<your tunnel>/mcp`, with OAuth.
[The Grok Bot guide](plugins/snob/skills/snob-setup/references/grok-bot.md) has every
step.

### claude.ai, Claude Desktop, ChatGPT

As a custom connector to the address of the tunnel: see
[the Claude guide](plugins/snob/skills/snob-setup/references/claude-apps.md) and
[the Codex and ChatGPT guide](plugins/snob/skills/snob-setup/references/codex.md).

### Other products

The skills are plain [Agent Skills](https://agentskills.io/specification) in
[`plugins/snob/skills/`](plugins/snob/skills), and `plugins/snob/plugin.json` is an
[Agent Plugins](https://agent-plugins.org/specification) manifest, read by Copilot CLI,
Goose and Antigravity among others.

## Layout

```
.claude-plugin/marketplace.json     Claude Code's marketplace
.cursor-plugin/marketplace.json     Cursor's and Grok Build's
.agents/plugins/marketplace.json    Codex's
plugins/snob/                       the plugin: its manifests, servers, skills and icon
scripts/validate.py                 the rules every file here keeps
docs/plugins.md                     why each file is as it is
```

## Keeping it in step with snob

The skills name snob's MCP tools and hand over its commands. When snob renames, removes
or changes one, the skills here change with it. Two checks hold that:

- `python3 scripts/validate.py` (the `Validate` workflow): manifests, marketplaces,
  servers and skills keep their rules.
- The `Against snob` workflow runs snob's own skills test on a checkout of snob's `dev`
  with this repository's skills, on every pull request and once a week: every tool and
  command a skill names is one snob has. Locally, from a snob checkout:
  `SNOB_TEST_PLUGINS=../snob-plugins cargo test -p snob-cli --test skills --locked`.

## License

MIT. snob itself, its issues and releases: <https://github.com/dennisgr7/snob>.
