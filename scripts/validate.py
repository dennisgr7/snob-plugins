"""Holds the marketplaces, the plugin and its skills to the rules in docs/plugins.md.

    python scripts/validate.py

Needs Python 3.9 or later and nothing else. Exits 1 and names every rule broken.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = "plugins/snob"
SKILLS = f"{PLUGIN}/skills"
REPOSITORY = "https://github.com/dennisgr7/snob-plugins"

FRONTMATTER = ["name", "description"]
NAME_AT_MOST = 64
DESCRIPTION_AT_MOST = 1024

STDIO = "mcp.json"
REMOTE = "mcp-remote.json"
MANIFESTS = [
    ("plugin.json", STDIO),
    (".claude-plugin/plugin.json", STDIO),
    (".cursor-plugin/plugin.json", REMOTE),
]
MARKETPLACES = [
    (".claude-plugin/marketplace.json", ("source",), "./plugins/snob"),
    (".cursor-plugin/marketplace.json", ("source",), "plugins/snob"),
    (".agents/plugins/marketplace.json", ("source", "path"), "./plugins/snob"),
]
AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
AGENT_PLUGINS_MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
AGENT_PLUGINS_FIELDS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
ICONS = [
    (".claude-plugin/plugin.json", ("icon",), "./assets/icon.png"),
    (".cursor-plugin/plugin.json", ("logo",), "assets/icon.png"),
    ("plugin.json", ("extensions", "com.openai", "interface", "logo"), "./assets/icon.png"),
    ("plugin.json", ("extensions", "com.openai", "interface", "composerIcon"), "./assets/icon.png"),
]
LOADED_HERE = [
    ".claude/skills",
    ".agents/skills",
    ".agents/mcp_config.json",
    ".codex/config.toml",
    ".cursor/mcp.json",
    ".mcp.json",
    "mcp.json",
    "plugin.json",
    ".claude-plugin/plugin.json",
    f"{PLUGIN}/.mcp.json",
]
INSTRUCTION_FILES = {"claude.md", "agents.md", "gemini.md"}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)\s]+)\)")

broken = []


def fail(message):
    broken.append(message)


def json_at(path):
    try:
        return json.loads((ROOT / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path} is not there")
    except json.JSONDecodeError as error:
        fail(f"{path} is no JSON: {error}")
    return {}


def at(value, keys):
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


def skills():
    root = ROOT / SKILLS
    if not root.is_dir():
        fail(f"{SKILLS} is not there")
        return
    found = 0
    for directory in sorted(p for p in root.iterdir() if p.is_dir()):
        found += 1
        name = directory.name
        skill = directory / "SKILL.md"
        if not skill.is_file():
            fail(f"{name} has no SKILL.md")
            continue
        text = skill.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            fail(f"{name}/SKILL.md opens with no frontmatter")
            continue
        front = text[4:].split("\n---\n", 1)[0]
        fields = []
        for line in front.splitlines():
            if ": " not in line:
                fail(f'{name}: "{line}" is no field')
                continue
            fields.append(tuple(line.split(": ", 1)))
        keys = [key for key, _ in fields]
        if keys != FRONTMATTER:
            fail(f"{name}: the frontmatter is {keys}, not {FRONTMATTER}")
            continue
        declared, description = fields[0][1], fields[1][1]
        if declared != name:
            fail(f"{name}: a skill is named as its directory, not {declared}")
        if len(declared) > NAME_AT_MOST or not NAME.match(declared):
            fail(f"{declared} is no skill's name")
        if not description or len(description.encode("utf-8")) > DESCRIPTION_AT_MOST:
            fail(f"{name}: its description is {len(description.encode('utf-8'))} bytes")
        if ": " in description or " #" in description:
            fail(f"{name}: its description would not read as one YAML string")
    if found == 0:
        fail(f"{SKILLS} holds no skill")


def plugin_files():
    plugin = ROOT / PLUGIN
    for path in sorted(plugin.rglob("*")):
        if path.is_file() and path.name.lower() in INSTRUCTION_FILES:
            fail(f"{path.relative_to(ROOT)} would be loaded as instructions by an agent working there")
    for path in sorted(plugin.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            target = target.strip("<>")
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            file = target.split("#", 1)[0]
            if file and not (path.parent / file).exists():
                fail(f"{path.relative_to(ROOT)} links {target}, which is not there")


def manifests():
    first = json_at(f"{PLUGIN}/{MANIFESTS[0][0]}")
    version = first.get("version")
    if not isinstance(version, str) or not SEMVER.match(version):
        fail(f"{PLUGIN}/plugin.json: the version {version!r} is no X.Y.Z")
    for manifest, mcp in MANIFESTS:
        path = f"{PLUGIN}/{manifest}"
        read = json_at(path)
        if read.get("name") != "snob":
            fail(f"{path} is not named snob")
        if read.get("version") != version:
            fail(f"{path} is at {read.get('version')}, the others at {version}")
        if read.get("license") != "MIT":
            fail(f"{path}: the license is MIT")
        if read.get("repository") != REPOSITORY:
            fail(f"{path}: the repository is {REPOSITORY}")
        for field in ["description", "homepage", "author", "keywords"]:
            if read.get(field) != first.get(field):
                fail(f"{path}: {field} differs from plugin.json's")
        if isinstance(read.get("author"), dict) and "email" in read["author"]:
            fail(f"{path}: no address of the author's in a manifest")
        named = read.get("mcpServers")
        if named is None and manifest == "plugin.json":
            named = STDIO
        elif isinstance(named, str) and named.startswith("./"):
            named = named[2:]
        else:
            fail(f"{path}: mcpServers is {named!r}, not one file's path starting with ./")
            continue
        if named != mcp:
            fail(f"{path} starts its server from {named}, not {mcp}")
        if ".." in named or not (ROOT / PLUGIN / named).is_file():
            fail(f"{path}: {named} is not in the plugin")
        if "skills" in read:
            fail(f"{path}: skills/ is found by default, and a path would add it twice")
    standard = json_at(f"{PLUGIN}/plugin.json")
    if standard.get("$schema") != AGENT_PLUGINS_SCHEMA:
        fail(f"{PLUGIN}/plugin.json: the $schema is {AGENT_PLUGINS_SCHEMA}")
    for field in standard:
        if field not in AGENT_PLUGINS_FIELDS:
            fail(f"{PLUGIN}/plugin.json: the standard's manifest has no {field}")
    for manifest, keys, expected in ICONS:
        icon = at(json_at(f"{PLUGIN}/{manifest}"), keys)
        if icon != expected:
            fail(f"{PLUGIN}/{manifest} /{'/'.join(keys)} is {icon!r}, not {expected}")
    if not (ROOT / PLUGIN / "assets/icon.png").is_file():
        fail(f"{PLUGIN}/assets/icon.png is not there")
    return first


def marketplaces(first):
    for path, keys, expected in MARKETPLACES:
        read = json_at(path)
        if read.get("name") != "snob":
            fail(f"{path} is not named snob")
        plugins = read.get("plugins")
        if not isinstance(plugins, list) or len(plugins) != 1:
            fail(f"{path} lists snob alone")
            continue
        entry = plugins[0]
        if entry.get("name") != "snob":
            fail(f"{path} lists {entry.get('name')!r}, not snob")
        if "description" in entry and entry["description"] != first.get("description"):
            fail(f"{path}: the description differs from the manifest's")
        if "version" in entry:
            fail(f"{path}: the version is the manifest's alone")
        if at(entry, keys) != expected:
            fail(f"{path} points to {at(entry, keys)!r}, not {expected}")
        elif not (ROOT / expected / ".claude-plugin").is_dir():
            fail(f"{path}: {expected} is no plugin")
    codex = json_at(MARKETPLACES[2][0])
    if at(codex, ("plugins",)) and at(codex["plugins"][0], ("policy", "installation")) != "AVAILABLE":
        fail("Codex installs the plugin only when a person asks for it: AVAILABLE")


def servers():
    stdio_file = json_at(f"{PLUGIN}/{STDIO}")
    if stdio_file.get("$schema") != AGENT_PLUGINS_MCP_SCHEMA:
        fail(f"{PLUGIN}/{STDIO}: the $schema is {AGENT_PLUGINS_MCP_SCHEMA}")
    found = {}
    for file in [STDIO, REMOTE]:
        declared = json_at(f"{PLUGIN}/{file}").get("mcpServers")
        if not isinstance(declared, dict) or list(declared) != ["snob"]:
            fail(f"{PLUGIN}/{file} declares snob's server alone")
            continue
        found[file] = declared["snob"]
        for field in ["headers", "env", "auth", "oauth"]:
            if field in declared["snob"]:
                fail(f"{PLUGIN}/{file}: no {field}; the key never sits in a file, and OAuth is found from the 401")
    stdio = found.get(STDIO, {})
    line = " ".join([stdio.get("command", "")] + list(stdio.get("args", [])))
    if stdio.get("type") != "stdio" or line != "snob mcp":
        fail(f"{PLUGIN}/{STDIO} starts `snob mcp` over stdio, not `{line}`")
    url = found.get(REMOTE, {}).get("url", "")
    match = re.fullmatch(r"\$\{([A-Z_]+)\}/mcp", url)
    if not match:
        fail(f"{PLUGIN}/{REMOTE}: {url!r} is not the person's address and /mcp")
        return
    cursor = json_at(f"{PLUGIN}/.cursor-plugin/plugin.json")
    if match.group(1) not in (at(cursor, ("variables", "properties")) or {}):
        fail(f"{match.group(1)} is not declared where Cursor asks for it")


def nothing_loads_here():
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard", *LOADED_HERE],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return
    for path in out.split():
        fail(f"{path} would load for the agents working in this repository")


def main():
    skills()
    plugin_files()
    first = manifests()
    marketplaces(first)
    servers()
    nothing_loads_here()
    if broken:
        for message in broken:
            print(f"error: {message}", file=sys.stderr)
        return 1
    print("The marketplaces, the plugin and its skills keep their rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
