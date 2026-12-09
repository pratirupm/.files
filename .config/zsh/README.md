# zsh config

Python-first zsh for the `.files` stow repo. It uses Antidote with the official `use-omz` bridge, so Oh My Zsh's lib, `git`, and `python` plugins are loaded from a single plugin file.

## Files

- `~/.zshenv` → `ZDOTDIR`, PATH, history.
- `.zshrc` → Antidote, starship, fzf, uv completion, history options.
- `.zsh_plugins.txt` → OMZ lib/plugins plus community plugins.
- `~/.config/starship.toml` → vague palette prompt.

## Install

From the repo root:

```sh
stow -v -t ~ .
git clone --depth=1 https://github.com/mattmc3/antidote.git ~/.local/share/antidote
```

Start a new zsh. Antidote clones OMZ and the plugins into `~/.cache/antidote` on first load.

## Dependencies

- `zsh` and `git`
- `starship` (installed by the Silverblue setup; falls back to `robbyrussell`)
- `fzf` (installed by the Silverblue setup)
- `uv` (installed by the Silverblue setup; enables shell completion)
- `eza` (installed by the Silverblue setup; enables the `zsh-eza` plugin)

On Fedora Silverblue, the host setup is in `../../SILVERBLUE.md`.

## Python

`PYTHON_AUTO_VRUN=true` activates `.venv` when entering a project, which matches uv's layout. `uv generate-shell-completion zsh` adds completion for `uv`. The OMZ `python` plugin provides `py`, `mkv`, `vrun`, and `pyclean`; `PYTHON_VENV_NAME=".venv"` makes those helpers use uv's environment name.

## Notes

- There is no mise integration and no `dotfiles` wrapper.
- Antidote writes `.zsh_plugins.zsh` into this directory; it is gitignored.
- Unstow with `cd ~/.files && stow -D -v -t ~ .`.
