# Fedora Silverblue fresh setup

A complete setup for a new Silverblue machine: Helium, Ghostty, OpenCode, Mitos, uv, eza, starship, gh, bun, zsh, and the `.files` stow package. No GNOME Tweaks or Refine.

Tested against Fedora Silverblue 44. Adjust `VERSION_ID` automatically with `. /etc/os-release`.

For the automated path, clone the repo and run the two phases:

```sh
git clone https://github.com/pratirupm/.files.git ~/.files
cd ~/.files
python3 install.py --dry-run   # inspect first
python3 install.py             # phase 1
systemctl reboot
cd ~/.files && python3 install.py   # phase 2
```

The manual steps below remain the reference; `install.py` follows them in order.

## 1. Add the Helium, Ghostty, Starship, and Bun COPR repos

`dnf copr enable` is not the right tool on an immutable system. Install the repo files directly:

```sh
. /etc/os-release

curl -fsSL "https://copr.fedorainfracloud.org/coprs/imput/helium/repo/fedora-${VERSION_ID}/imput-helium-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:imput:helium.repo >/dev/null

curl -fsSL "https://copr.fedorainfracloud.org/coprs/scottames/ghostty/repo/fedora-${VERSION_ID}/scottames-ghostty-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:scottames:ghostty.repo >/dev/null

curl -fsSL "https://copr.fedorainfracloud.org/coprs/atim/starship/repo/fedora-${VERSION_ID}/atim-starship-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:atim:starship.repo >/dev/null

curl -fsSL "https://copr.fedorainfracloud.org/coprs/luqenov/bun/repo/fedora-${VERSION_ID}/luqenov-bun-fedora-${VERSION_ID}.repo" \
  | sudo tee /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:luqenov:bun.repo >/dev/null

sudo rpm-ostree refresh-md
```

## 2. Remove Firefox and layer the system packages

One transaction removes Firefox and installs zsh, Ghostty, Helium, stow, the CLI tools, the GitHub CLI, and the Nautilus Python bridge:

```sh
sudo rpm-ostree override remove firefox firefox-langpacks \
  --install zsh \
  --install ghostty \
  --install helium-bin \
  --install stow \
  --install git \
  --install fzf \
  --install lazygit \
  --install nautilus-python \
  --install gh \
  --install uv \
  --install eza \
  --install starship \
  --install bun
```

- `git` is needed for the config clone and Antidote.
- `fzf` powers the zsh fzf keybindings.
- `lazygit` powers `<leader>gg` (optional; drop it if you don’t want it).
- `nautilus-python` loads the Open in Ghostty extension.
- `gh` is the GitHub CLI; OpenCode and the dotfiles workflow can use it for authentication, issues, and pull requests.
- `uv` is the Python package and project manager. Fedora’s package may lag upstream; update it with rpm-ostree rather than `uv self update`.
- `eza` provides the `zsh-eza` aliases and is now in Fedora’s repos.
- `starship` is the prompt used by `.zshrc`; it comes from the `atim/starship` COPR linked by the Starship project.
- `bun` is the JavaScript runtime and package manager; it comes from the `luqenov/bun` COPR because Fedora does not package it.
- `ripgrep`, Node/npm, `curl`, `unzip`, `gzip`, and `tar` are already in the Silverblue base. The installed package names are `ripgrep`, `nodejs22`, and `nodejs22-npm`.
- `make` is not needed by this config.
- The Starship and Bun COPRs can lag upstream. If you need a newer release than the COPR provides, use the upstream installer instead, but then that tool is no longer managed by rpm-ostree.

If your rpm-ostree rejects the combined form, run the two operations separately and reboot after both:

```sh
sudo rpm-ostree override remove firefox firefox-langpacks
sudo rpm-ostree install zsh ghostty helium-bin stow git fzf lazygit nautilus-python gh uv eza starship bun
```

Then reboot:

```sh
systemctl reboot
```

After reboot, verify:

```sh
rpm-ostree status
command -v zsh ghostty helium stow git fzf lazygit gh uv eza starship bun
command -v rg node npm
rpm -q nautilus-python ripgrep nodejs22 nodejs22-npm
```

## 3. Make zsh the login shell

```sh
grep -qx /usr/bin/zsh /etc/shells || echo /usr/bin/zsh | sudo tee -a /etc/shells
chsh -s /usr/bin/zsh
```

Log out and back in. `echo $SHELL` should show `/usr/bin/zsh`.

## 4. Install OpenCode and verify the command-line tools

`gh`, `uv`, `eza`, `starship`, and `bun` are already layered by step 2. Node 22, npm, and ripgrep come from the base image. Verify them:

```sh
uv --version
eza --version
starship --version
gh --version
bun --version
node --version
npm --version
rg --version
python3 --version
```

If this machine will push to GitHub, authenticate the CLI once:

```sh
gh auth login
```

OpenCode is the one tool not layered: upstream publishes a self-contained binary and no supported Fedora RPM. Install it with the official V2 installer:

```sh
curl -fsSL https://opencode.ai/v2/install | bash -s -- --no-modify-path
export PATH="$HOME/.opencode/bin:$PATH"
opencode --version
```

`--no-modify-path` keeps the installer from editing shell files. `.zshenv` puts `~/.opencode/bin` on `PATH` after the dotfiles are stowed; the export is only for the current shell before step 5.

Install the Chromium build used by the Playwright MCP server now:

```sh
npx -y -p @playwright/mcp@latest playwright install chromium
```

The command uses the Playwright version bundled with `@playwright/mcp`, so the Chromium revision matches. Browsers are cached in `~/.cache/ms-playwright`. The stow package provides `~/.local/bin/playwright-mcp`, which adds that Chromium path; `opencode.json` launches it through `sh -c` so it works with the OpenCode service PATH.

Notes:

- `uv`, `eza`, `starship`, `gh`, and `bun` update with `rpm-ostree upgrade`; do not run their self-updaters or install a second copy under `~/.local/bin` or `~/.bun`.
- OpenCode updates itself because `opencode.json` sets `"update": "auto"`.
- `rg` is the base `ripgrep` package. If `command -v rg` points into mise or another shim, remove that shim so `/usr/bin/rg` wins.
- `python3` is Silverblue’s system Python 3.14; `uv` uses it.

## 5. Clone and stow the configs

```sh
mkdir -p ~/.config/mitos ~/.config/opencode/themes ~/.local/bin ~/.local/share/nautilus-python/extensions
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
~/.config/mitos/config.toml -> .files/.config/mitos/config.toml
~/.config/mitos/languages.toml -> .files/.config/mitos/languages.toml
~/.config/mitos/themes  -> .files/.config/mitos/themes
~/.config/zsh           -> .files/.config/zsh
~/.config/ghostty       -> .files/.config/ghostty
~/.config/opencode/opencode.json -> .files/.config/opencode/opencode.json
~/.config/opencode/cli.json      -> .files/.config/opencode/cli.json
~/.config/opencode/themes/vague.json -> .files/.config/opencode/themes/vague.json
~/.config/starship.toml -> .files/.config/starship.toml
~/.local/share/nautilus-python/extensions/ghostty.py -> .files/.local/share/nautilus-python/extensions/ghostty.py
```

If a real file or directory already exists at one of those paths, move it aside first. Stow refuses to overwrite unowned files.

### OpenCode first run

Open a new shell so `.zshenv` picks up `~/.opencode/bin`, then launch OpenCode and run `/connect` to add a provider:

```sh
opencode
```

`/themes` should show `vague` selected. Quit and verify the Playwright MCP connection:

```sh
opencode mcp list
```

Expected output includes `✓ playwright connected`. Authentication, sessions, and the background service stay in `~/.local/share/opencode`.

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

## 7. Install Mitos and the Python tools

Install Mitos with the upstream installer. It keeps the binary and bundled runtime in `~/.local/share/mitos` and links `ms` into `~/.local/bin`:

```sh
curl -fsSL https://mitos.computer/install.sh | sh
```

Open a new shell so `.zshenv` picks up `~/.local/bin`, then install the Python and web language tooling without Mason:

```sh
uv tool install ty
uv tool install ruff
npm install -g --prefix ~/.local vscode-langservers-extracted
```

Verify the editor and servers:

```sh
ms --version
ms --health python
ms --health html
ms --health css
```

The config lives in `~/.config/mitos`. Open a Python file in a uv project to confirm ty and ruff attach and `ruff` formats on save. Mitos's default keymaps apply; the bufferline and custom keymaps are documented in `.config/mitos/README.md`.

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

On an existing machine you can remove tools that are no longer needed. Do not remove `git` or `stow`.

```sh
sudo rpm-ostree uninstall brave-browser go vala vim-enhanced
rm -f ~/.local/bin/gh ~/.local/bin/uv ~/.local/bin/starship
systemctl reboot
```

Only do this if you no longer need those packages. `~/.local/bin` comes before `/usr/bin` in `.zshenv`, so an old `gh`, `uv`, or `starship` installer copy would shadow the rpm-ostree package. Remove those copies after layering the RPMs. The old mise and `~/.bun` trees are not used by this config; delete them if you no longer need them.

To remove a Neovim install that this guide no longer uses:

```sh
sudo rpm-ostree uninstall neovim gcc fd-find
rm -rf ~/.local/share/nvim ~/.local/state/nvim ~/.cache/nvim
systemctl reboot
```

`gcc` and `fd-find` were layered only for Neovim's Tree-sitter builds and Telescope picker in this config; keep them if you use them elsewhere.

The automated equivalent is `python3 install.py --cleanup` for the user-level copies. The layered-package removal remains manual because it creates another rpm-ostree deployment.

## 14. Final validation

```sh
ls -l ~/.config/mitos ~/.config/zsh ~/.config/ghostty ~/.zshenv ~/.config/starship.toml
ls -l ~/.config/opencode/opencode.json ~/.config/opencode/cli.json ~/.config/opencode/themes/vague.json
stow -n -v -t ~ .
zsh -c 'echo $ZDOTDIR'
zsh -i -c 'antidote list | head'
ms --version
ms --health python
ms --health html
ms --health css
ghostty +validate-config
ls -l ~/.local/share/nautilus-python/extensions/ghostty.py
uv --version
eza --version
starship --version
gh --version
bun --version
opencode --version
opencode mcp list
```

`opencode mcp list` should show `✓ playwright connected`; `/themes` inside OpenCode should show `vague` selected.

For a real Python check, open any project with a `pyproject.toml`:

```sh
cd ~/code/your-project
uv sync
uv run pytest
ms
```

Expected inside Mitos: ty and ruff attach, ruff organizes imports and formats on save, and `:format` uses the ruff CLI.

## Notes

- The repo is one stow package. `stow -t ~ .` is correct; do not stow individual subdirectories.
- `.stow-local-ignore` keeps the root docs and `.github` out of `$HOME`.
- Antidote writes `.zsh_plugins.zsh` inside `.config/zsh`; it is gitignored.
- Mitos config is stowed from `.config/mitos`; its state and undo files live in `~/.local/state/mitos`, not in the repo.
- OpenCode auth, sessions, and service data live in `~/.local/share/opencode`, not in the repo.
- `gh`, `uv`, `eza`, `starship`, and `bun` are rpm-ostree layers. OpenCode (`~/.opencode/bin`) and Mitos (`~/.local/share/mitos`) are user-level installs; `ty`, `ruff`, and the HTML/CSS language servers live in `~/.local`.
- The old component system, tmux config, Go/Rust tooling, and mise setup are not part of this repo.
