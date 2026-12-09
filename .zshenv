# zsh bootstrap. Stow links this file to ~/.zshenv.
export ZDOTDIR="$HOME/.config/zsh"

typeset -U path fpath
path=("$HOME/.local/bin" "$HOME/.opencode/bin" $path)

export HISTFILE="$HOME/.local/state/zsh/history"
export HISTSIZE=50000
export SAVEHIST=50000
