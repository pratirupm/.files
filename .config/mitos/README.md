# Mitos

Mitos is a Helix fork (`ms`) with Helix-compatible `config.toml` and
`languages.toml`. Install it with the upstream installer; the dotfiles package
only supplies configuration.

```sh
curl -fsSL https://mitos.computer/install.sh | sh
```

## Python

`languages.toml` keeps Python minimal:

- `ty` for type checking and navigation.
- `ruff` for lint diagnostics.
- `ruff format` for formatting on save, after `source.organizeImports`.

Install the tools with uv so they do not depend on Neovim or Mason:

```sh
uv tool install ty
uv tool install ruff
```

`~/.local/bin` is on `PATH` through `.zshenv`. Check the setup with:

```sh
ms --health python
```

## Web

The HTML and CSS language servers come from npm, installed under `~/.local`:

```sh
npm install -g --prefix ~/.local vscode-langservers-extracted
```

Check them with `ms --health html` and `ms --health css`.

## Display and prose

`config.toml` enables relative line numbers, an 80-column ruler, visible tabs
and trailing whitespace, current-line highlighting, smooth scrolling,
persistent undo, session restore, and an always-visible bufferline.

`languages.toml` soft-wraps Markdown and git commit messages; code stays
unwrapped.

## Keys

- `Tab` / `Shift-Tab` in normal mode: next / previous buffer tab.
- `Alt-j` / `Alt-k`: move the current line or selection down / up.
- `x` / `X`: select the current line and extend the selection down / up.
- `Ctrl-Space` / `Backspace`: expand / shrink the selection (defaults `Alt-o` / `Alt-i` remain available).
- `Ctrl-e`: file explorer sidebar (fixed on the left).

## Theme

`themes/vague.toml` is the upstream [Vague for
Helix](https://github.com/vague-theme/vague-helix) theme. `config.toml` selects
it as `vague`.
