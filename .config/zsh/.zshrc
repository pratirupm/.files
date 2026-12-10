# Interactive zsh config. Antidote loads Oh My Zsh's lib and plugins plus the
# external plugins from .zsh_plugins.txt.
mkdir -p "$HOME/.local/state/zsh"

# Use starship when available; otherwise fall back to a small OMZ theme.
if (( $+commands[starship] )); then
  ZSH_THEME=""
else
  ZSH_THEME="robbyrussell"
fi
export ZSH_THEME
export DISABLE_AUTO_UPDATE=true

# Match uv's project environment name.
export PYTHON_VENV_NAME=".venv"
export PYTHON_VENV_NAMES=(".venv" venv)
export PYTHON_AUTO_VRUN=true
export VIRTUAL_ENV_DISABLE_PROMPT=1
has-eza() { (( $+commands[eza] )) }

# use-omz sets ZSH to Antidote's cached OMZ clone. Clear an inherited value so
# a parent shell's classic OMZ install cannot take precedence.
unset ZSH

ANTIDOTE_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/antidote"
if [[ -r "$ANTIDOTE_DIR/antidote.zsh" ]]; then
  source "$ANTIDOTE_DIR/antidote.zsh"
  antidote load "${ZDOTDIR:-$HOME/.config/zsh}/.zsh_plugins.txt"
else
  print -u2 "zsh: antidote is not installed at $ANTIDOTE_DIR"
  print -u2 "  git clone --depth=1 https://github.com/mattmc3/antidote.git \"$ANTIDOTE_DIR\""
fi

setopt HIST_IGNORE_DUPS
setopt SHARE_HISTORY
setopt INC_APPEND_HISTORY
setopt AUTO_CD

if command -v starship >/dev/null 2>&1; then
  eval "$(starship init zsh)"
fi

export FZF_DEFAULT_OPTS="--color=fg:#cdcdcd,bg:#141415,hl:#f3be7c --color=fg+:#aeaed1,bg+:#252530,hl+:#f3be7c --color=border:#606079,header:#6e94b2,gutter:#141415 --color=spinner:#7fa563,info:#f3be7c,pointer:#aeaed1 --color=marker:#d8647e,prompt:#bb9dbd"

if command -v fzf >/dev/null 2>&1; then
  source <(fzf --zsh)
fi

if command -v uv >/dev/null 2>&1; then
  eval "$(uv generate-shell-completion zsh)"
fi
