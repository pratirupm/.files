# OpenCode config

OpenCode V2 with the Vague theme and the Playwright browser MCP server.

## Files

- `opencode.json` → `~/.config/opencode/opencode.json` — default model, updates, and MCP servers.
- `cli.json` → `~/.config/opencode/cli.json` — TUI theme and mode.
- `themes/vague.json` → `~/.config/opencode/themes/vague.json` — Vague theme.

## Host tools

The Silverblue setup layers `gh`, `uv`, `eza`, `starship`, and `bun` with rpm-ostree. Node 22, npm, and ripgrep come from the base image as `nodejs22`, `nodejs22-npm`, and `ripgrep`.

Do not install a second copy of `gh`, `uv`, `eza`, `starship`, or `bun` under `~/.local/bin` or `~/.bun`; it would shadow the layered package. Update those tools with `rpm-ostree upgrade`.

## Install OpenCode

OpenCode is the one user-level tool in this package. Upstream publishes a self-contained binary and no Fedora RPM is supported:

```sh
curl -fsSL https://opencode.ai/v2/install | bash -s -- --no-modify-path
export PATH="$HOME/.opencode/bin:$PATH"
opencode --version
```

`~/.zshenv` already puts `~/.opencode/bin` on `PATH` for new shells. The export is only for the current shell before the dotfiles are stowed.

Stow the config from the repository root. Keep `~/.config/opencode` as a real directory so OpenCode's own `agents/`, `commands/`, and `skills/` stay out of this repo:

```sh
mkdir -p ~/.config/opencode/themes
stow -v -t ~ .
```

Launch OpenCode once and run `/connect` to add a provider. Authentication, sessions, and the background service live in `~/.local/share/opencode`, not here.

## Playwright browser MCP

`opencode.json` starts the local Playwright MCP server with:

```json
"command": ["npx", "-y", "@playwright/mcp@latest", "--headless"]
```

Install the matching Chromium build once:

```sh
npx -y -p @playwright/mcp@latest playwright install chromium
```

Using `-p @playwright/mcp@latest` makes `playwright` come from the same dependency tree as the MCP server, so the browser revision matches. Browsers are cached in `~/.cache/ms-playwright`.

Verify the connection:

```sh
opencode mcp list
```

Expected output includes `✓ playwright connected`. In a session, the browser tools are exposed through Code Mode as `tools.playwright.*`.

The 60-second `timeout.startup` in `opencode.json` covers the first `npx` download. Remove `--headless` for a visible browser. A headed browser needs a display; use headless over SSH.

## Vague theme

`cli.json` selects the vendored theme:

```json
{
  "$schema": "https://opencode.ai/v2/cli.json",
  "theme": {
    "name": "vague",
    "mode": "dark"
  }
}
```

`themes/vague.json` is a V2 port generated from the upstream `vague-theme/vague-opencode` V1 theme (commit `4887ffc`) with the official tool at <https://opencode.ai/theme/>. It defines only a dark mode; `cli.json` pins dark.

Run `/themes` inside OpenCode to confirm `vague` is selected. The filename is the theme name, so keep it as `vague.json` or update `cli.json` to match.

## Troubleshooting

- `opencode mcp list` does not show a connection: warm the `npx` cache with `npx -y @playwright/mcp@latest --version`, then check `~/.cache/ms-playwright` for `chromium-*` and `chromium_headless_shell-*`.
- First MCP start is slow on a new machine: the server is downloaded by `npx`; the 60-second startup timeout is intentional.
- Theme missing: validate the file with `python3 -m json.tool ~/.config/opencode/themes/vague.json`, then restart OpenCode after adding a new theme file.
- Logs: `~/.local/share/opencode/log/opencode.log`.
