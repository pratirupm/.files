# Ghostty config

Vague-themed Ghostty with tabs and splits instead of tmux.

## Files

- `config` → `~/.config/ghostty/config`
- `themes/vague` → the official `vague-theme/vague-ghostty` theme

## Install

From the repo root:

```sh
stow -v -t ~ .
ghostty +validate-config
ghostty +list-themes | grep -i vague
```

Then launch Ghostty. The theme is selected with `theme = vague`.

## What is configured

- `0xProto Nerd Font Mono` at 12pt, with programming ligatures disabled.
- Vague background, palette, selection, cursor, and split divider.
- 12/10 padding, balanced edges, 0.97 opacity, Ghostty-colored window chrome.
- Tabs at the top; GTK titlebar off. `gtk-single-instance = false` so direct launches keep the requested working directory.
- zsh as the command with Ghostty shell integration.
- Copy-on-select to the clipboard, mouse hidden while typing, block cursor, 50 MB scrollback.
- Desktop notification for commands running longer than 10 seconds.
- Keybinds for tabs, splits, search, command palette, and clipboard.

## Keybinds

| Keys | Action |
| --- | --- |
| `Ctrl+Shift+T` | New tab |
| `Ctrl+Shift+W` | Close the current surface |
| `Ctrl+Shift+N` | New window |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | Next / previous tab |
| `Alt+1` … `Alt+9` | Go to tab |
| `Ctrl+Shift+Enter` | Split down |
| `Ctrl+Shift+Alt+Enter` | Split right |
| `Ctrl+Shift+Arrow` | Move between splits |
| `Ctrl+Shift+Z` | Zoom the current split |
| `Ctrl+Shift+E` | Equalize splits |
| `Ctrl+Shift+O` | Tab overview |
| `Ctrl+Shift+P` | Command palette |
| `Ctrl+Shift+F` | Search |
| `Ctrl+Shift+C` / `Ctrl+Shift+V` | Copy / paste |
| `Ctrl+Shift+R` | Reload config |
| `Ctrl+Shift+,` | Open the config |

## Notes

- `command = /usr/bin/zsh` assumes the system zsh from the Silverblue setup. Change it if zsh lives elsewhere.
- `0xProto Nerd Font Mono` must be installed. It is already present on this machine.
- `background-blur` is not set because GNOME does not expose a per-app blur interface. The 0.97 opacity is nearly opaque on purpose.
- Some libadwaita apps may still show only a close button, regardless of the GNOME `button-layout` setting.
- The stow package ships `~/.local/share/nautilus-python/extensions/ghostty.py`, Ghostty's official Nautilus extension. With `nautilus-python` installed, it adds a top-level **Open in Ghostty** item.
- The Ghostty RPM installs the app-grid desktop entry and icons. The stow package does not override them; a portable install creates its own local desktop file manually. See `../../SILVERBLUE.md`.
