# Fedora Silverblue fresh setup

A complete setup for a new Silverblue machine: Helium, Ghostty, uv, Neovim, zsh, starship, and the `.files` stow package. No GNOME Tweaks or Refine.

Tested against Fedora Silverblue 44. Adjust `VERSION_ID` automatically with `. /etc/os-release`.

## 1. Add the Helium and Ghostty COPR repos

`dnf copr enable` is not the right tool on an immutable system. Install the repo files directly:

```sh
. /etc/os-release

curl -fsSL "https://copr.fedorainfracloud.org/coprs/imput/helium/repo/fedora-${VERSION_ID}/imput-helium-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:imput:helium.repo >/dev/null

curl -fsSL "https://copr.fedorainfracloud.org/coprs/scottames/ghostty/repo/fedora-${VERSION_ID}/scottames-ghostty-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:scottames:ghostty.repo >/dev/null

sudo rpm-ostree refresh-md
```

## 2. Remove Firefox and layer the system packages

One transaction removes Firefox and installs zsh, Neovim, Ghostty, Helium, stow, the C compiler, the CLI tools, and the Nautilus Python bridge:

```sh
sudo rpm-ostree override remove firefox firefox-langpacks \
  --install zsh \
  --install neovim \
  --install ghostty \
  --install helium-bin \
  --install stow \
  --install gcc \
  --install git \
  --install fd-find \
  --install fzf \
  --install lazygit \
  --install nautilus-python
```

- `gcc` compiles Tree-sitter parsers on demand.
- `git` is needed for the config clone, lazy.nvim, and Antidote.
- `fd-find` provides `fd` for Telescope.
- `fzf` powers the zsh fzf keybindings.
- `lazygit` powers `<leader>gg` (optional; drop it if you don’t want it).
- `nautilus-python` loads the Open in Ghostty extension.
- `ripgrep`, Node/npm, `curl`, `unzip`, `gzip`, and `tar` are already in the Silverblue base.
- `make` is not needed by this config.
- `eza` is optional and not in Fedora’s repos; install it separately if you want the `zsh-eza` aliases.

If your rpm-ostree rejects the combined form, run the two operations separately and reboot after both:

```sh
sudo rpm-ostree override remove firefox firefox-langpacks
sudo rpm-ostree install zsh neovim ghostty helium-bin stow gcc git fd-find fzf lazygit nautilus-python
```

Then reboot:

```sh
systemctl reboot
```

After reboot, verify:

```sh
rpm-ostree status
command -v zsh ghostty helium nvim stow gcc git fd fzf lazygit
command -v rg node npm
rpm -q nautilus-python
```

## 3. Make zsh the login shell

```sh
grep -qx /usr/bin/zsh /etc/shells || echo /usr/bin/zsh | sudo tee -a /etc/shells
chsh -s /usr/bin/zsh
```

Log out and back in. `echo $SHELL` should show `/usr/bin/zsh`.

## 4. Install uv and starship

Both install into `~/.local/bin`:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -sS https://starship.rs/install.sh | sh -s -- -y -b "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$PATH"
```

Silverblue already ships Python 3.14, so `uv` uses the system interpreter. Confirm with:

```sh
python3 --version
```

You only need `uv python install 3.14` if you specifically want a separate uv-managed copy.

## 5. Clone and stow the configs

```sh
mkdir -p ~/.config ~/.local/share/nautilus-python/extensions
git clone https://github.com/pratirupm/.files.git ~/.files
cd ~/.files

stow -n -v -t ~ .   # dry run
stow -v -t ~ .      # apply
```

Expected links:

```text
~/.zshenv               -> .files/.zshenv
~/.gitconfig            -> .files/.gitconfig
~/.fonts                -> .files/.fonts
~/.config/nvim          -> .files/.config/nvim
~/.config/zsh           -> .files/.config/zsh
~/.config/ghostty       -> .files/.config/ghostty
~/.config/starship.toml -> .files/.config/starship.toml
~/.local/share/nautilus-python/extensions/ghostty.py -> .files/.local/share/nautilus-python/extensions/ghostty.py
```

If a real file or directory already exists at one of those paths, move it aside first. Stow refuses to overwrite unowned files.

### Restore the SSH key

The private key is not tracked in git. It is backed up on the Ventoy drive at `.files/.ssh` (adjust the mount path if needed):

```sh
mkdir -p ~/.ssh
cp -a /run/media/pm/Ventoy/.files/.ssh/. ~/.ssh/
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519
```

Two things to know:

- The drive is exFAT, which cannot store Unix permissions: every file on it reads as `rwxr-xr-x`. SSH refuses a private key with loose permissions, so the two `chmod` commands are mandatory after restoring.
- The key sits unencrypted on the USB drive; anyone who finds the drive can read it. Add a passphrase with `ssh-keygen -p -f ~/.ssh/id_ed25519`, or keep the key in an encrypted container instead.

## 6. Install Antidote and load zsh

```sh
git clone --depth=1 https://github.com/mattmc3/antidote.git ~/.local/share/antidote
exec zsh
```

The first shell start clones Oh My Zsh and the plugins into `~/.cache/antidote`. Verify:

```sh
antidote list
echo $ZDOTDIR
uv --version
starship --version
```

## 7. First Neovim launch

```sh
nvim
```

lazy.nvim installs the plugins, then Mason installs `ty`, `ruff`, `stylua`, and `tree-sitter-cli` after a short delay. To do it non-interactively:

```sh
nvim --headless "+Lazy! install" +qa
nvim --headless "+MasonToolsInstallSync" +qa
```

Open a Python file in a uv project and check:

```vim
:checkhealth vim.lsp
:ConformInfo
:Lazy
```

## 8. First Ghostty launch

```sh
ghostty +validate-config
ghostty +list-themes | grep -i vague
ghostty
```

The config uses `0xProto Nerd Font Mono`; the repo ships the fonts and stow links them to `~/.fonts`. Confirm with `ghostty +list-fonts`. The Ghostty RPM installs the app-grid desktop entry and icons, so no user desktop override is needed.

## 9. Nautilus: Open in Ghostty

Fedora's Nautilus hardcodes Ptyxis for its built-in terminal action. Ghostty ships a Nautilus Python extension that adds a top-level **Open in Ghostty** item. The stow package contains it:

```text
~/.local/share/nautilus-python/extensions/ghostty.py
```

It requires `nautilus-python` from step 2. After stowing, restart Nautilus:

```sh
ls -l ~/.local/share/nautilus-python/extensions/ghostty.py
nautilus -q
```

Right-click a folder in Files; **Open in Ghostty** appears in the main context menu, not under Scripts. It passes `--gtk-single-instance=false`, so the requested working directory is honored even when Ghostty is already running.

The built-in **Open in Terminal** item still opens Ptyxis; Fedora hardcodes that in Nautilus. This adds a separate top-level item rather than renaming the existing one.

## 10. Remove Firefox residue

The rpm-ostree override removes the packages. Delete the user data too:

```sh
rm -rf ~/.mozilla ~/.cache/mozilla ~/.local/share/mozilla ~/.config/mozilla
```

If Firefox was installed as a Flatpak instead:

```sh
flatpak uninstall --delete-data org.mozilla.firefox 2>/dev/null || true
flatpak uninstall --unused
```

## 11. GNOME fonts and window buttons

Everything here is `gsettings`; no Tweaks or Refine.

Check the current values:

```sh
gsettings get org.gnome.desktop.interface font-name
gsettings get org.gnome.desktop.interface document-font-name
gsettings get org.gnome.desktop.interface monospace-font-name
gsettings get org.gnome.desktop.wm.preferences titlebar-font
gsettings get org.gnome.desktop.wm.preferences titlebar-uses-system-font
gsettings get org.gnome.desktop.wm.preferences button-layout
```

Apply 0xProto Nerd Font Mono throughout GNOME:

```sh
gsettings set org.gnome.desktop.interface font-name '0xProto Nerd Font Mono 11'
gsettings set org.gnome.desktop.interface document-font-name '0xProto Nerd Font Mono 12'
gsettings set org.gnome.desktop.interface monospace-font-name '0xProto Nerd Font Mono 11'
gsettings set org.gnome.desktop.wm.preferences titlebar-uses-system-font false
gsettings set org.gnome.desktop.wm.preferences titlebar-font '0xProto Nerd Font Mono Bold 11'
```

Add minimize, maximize, and close buttons on the right:

```sh
gsettings set org.gnome.desktop.wm.preferences button-layout 'appmenu:minimize,maximize,close'
```

For buttons on the left instead:

```sh
gsettings set org.gnome.desktop.wm.preferences button-layout 'close,minimize,maximize:appmenu'
```

Verify:

```sh
gsettings get org.gnome.desktop.interface font-name
gsettings get org.gnome.desktop.wm.preferences titlebar-font
gsettings get org.gnome.desktop.wm.preferences button-layout
```

Notes:

- GNOME Shell's own top-bar/overview font is part of the Shell theme, not `gsettings`. Changing it needs a shell theme or CSS override.
- Some libadwaita apps show only a close button in their header bar even with `button-layout` set.
- The terminal font is set in Ghostty's config; Ptyxis already uses 0xProto on this machine.

## 12. Make Helium the default browser

Use **Settings → Default Applications → Web**, or:

```sh
ls /usr/share/applications | grep -i helium
xdg-settings set default-web-browser helium.desktop
```

Adjust the desktop file name if the package installed a different one.

## 13. Optional cleanup of old layers

On an existing machine you can remove tools that are no longer needed. Do not remove `gcc`, `git`, or `stow`.

```sh
sudo rpm-ostree uninstall brave-browser go vala vim-enhanced
systemctl reboot
```

Only do this if you no longer need those packages.

## 14. Final validation

```sh
ls -l ~/.config/nvim ~/.config/zsh ~/.config/ghostty ~/.zshenv ~/.config/starship.toml
stow -n -v -t ~ .
zsh -c 'echo $ZDOTDIR'
zsh -i -c 'antidote list | head'
nvim --headless "+qa"
ghostty +validate-config
ls -l ~/.local/share/nautilus-python/extensions/ghostty.py
```

For a real Python check, open any project with a `pyproject.toml`:

```sh
cd ~/code/your-project
uv sync
uv run pytest
nvim
```

Expected inside Neovim: ty and ruff attach, `ruff` formats on save, `<leader>tr` runs the nearest pytest test, and `<leader>td` starts a debug session through `uv run --with debugpy`.

## Notes

- The repo is one stow package. `stow -t ~ .` is correct; do not stow individual subdirectories.
- `.stow-local-ignore` keeps the root docs and `.github` out of `$HOME`.
- Antidote writes `.zsh_plugins.zsh` inside `.config/zsh`; it is gitignored.
- Neovim's plugin and Mason data live in `~/.local/share/nvim`, not in the repo.
- The old component system, tmux config, Go/Rust tooling, and mise setup are not part of this repo.
