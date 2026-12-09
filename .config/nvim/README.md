# Personal Neovim config

A personal NvChad v2.5 setup focused on Python and Lua editing, Helix-style navigation and surround, multiple cursors, and DAP/Neotest. NvChad is loaded as a lazy.nvim plugin; this directory contains the user overrides and additions.

This config lives in `pratirupm/.files` and is stowed to `~/.config/nvim`. It is not a standalone repo.

# Install

```sh
git clone https://github.com/pratirupm/.files.git ~/.files
cd ~/.files
stow -v -t ~ .
nvim
```

The first launch installs lazy.nvim plugins, then the missing Mason tools after a short delay. Tree-sitter parsers are installed the first time a file of that language is opened. For a non-interactive bootstrap:

```sh
nvim --headless "+Lazy! install" +qa
```

Then launch Neovim normally and let Mason finish, or run `:MasonToolsInstallSync`.

# Prerequisites

Mason cannot install Python, uv, Neovim, a C compiler, or Node.js/npm. Install these first:

- Neovim 0.12 or newer
- `uv` (the Python toolchain comes from uv; `uv python install 3.14` if needed)
- A C compiler, `git`, and `curl`
- `unzip`, `gzip`, and `tar`
- Node.js and `npm` for the Mason HTML/CSS language servers
- `ripgrep` and `fd` for Telescope
- `stylua` for Lua formatting
- `lazygit` (optional, for `<leader>gg`)

On Fedora Silverblue, follow `../../SILVERBLUE.md`. On other systems, install the equivalent packages, then run `uv python install 3.14` if `python3 --version` is older.

# Python workflow

```sh
cd reference/todo-web
uv sync
uv run pytest
uv run python -m todo_web
```

- **LSP**: `basedpyright` (types) and `ruff` (lint), both installed by Mason. basedpyright uses the project `.venv` when present; `standard` type-checking mode keeps diagnostics focused.
- **Format on save**: `ruff_organize_imports` then `ruff_format`. Lua is not formatted on save; use `:ConformInfo` to inspect formatters.
- **Tests**: `neotest-python` runs pytest. It uses `.venv/bin/python` when the project has one, otherwise `python3`.
- **Debug**: `nvim-dap-python` launches debugpy through `uv run --with debugpy`, so no separate debugpy install is needed. Breakpoints and stepping are available immediately.

# Workflow

| Keys | Action |
| --- | --- |
| `<leader>gg` | Open lazygit |
| `<leader>gf` | Open lazygit for the current file |
| `<leader>dd` | Toggle the diagnostics panel |
| `<leader>dq` | Toggle the quickfix panel |
| `<leader>sr` | Search and replace across the project |
| `u` / `<C-r>` / `U` | Undo / redo / redo (normal mode) |
| `[<Space>` / `]<Space>` | Add an empty line above/below |
| `<A-j>` / `<A-k>` | Move the current line or visual selection down/up |
| `ys` / `cs` / `ds` / visual `S` | Add/change/delete surrounding characters |
| `miw` / `maw` | Select inside/around word |
| `miW` / `maW` | Select inside/around WORD |
| `ms"` / `mr"'` / `md"` | Helix-style add/change/delete surround (visual mode) |

Yanked text is briefly highlighted. `scrolloff` and `sidescrolloff` are set to 8, `confirm` is enabled, floating windows use rounded borders, swap files are disabled, and undo history is persistent. The file explorer sits on the right, closes after opening a file, and shows Git status plus LSP diagnostics in its sign column. Buffer tabs omit per-buffer close buttons; use `<leader>x` to close the current buffer.

# Files and navigation

| Keys | Action |
| --- | --- |
| `<leader>ff` | Find files |
| `<leader>fa` | Find all files, including hidden and ignored |
| `<leader>fw` | Live grep |
| `<leader>fb` | Switch buffers |
| `<leader>fo` | Recent files |
| `<leader>e` | Toggle the file tree |
| `<leader>b` / `<leader>x` | New / close buffer |
| `<Tab>` / `<S-Tab>` | Next / previous buffer |
| `gd` / `K` | Definition / hover |
| `grn` / `gra` / `grr` | Rename / code action / references |
| `grt` / `gO` | Type definition / document symbols |
| `]d` / `[d` | Next / previous diagnostic |
| `<leader>dd` / `<leader>dq` | Diagnostics / quickfix panel |
| `<leader>fm` / `<leader>/` | Format / toggle comment |

LSP progress is shown by `fidget.nvim` in the bottom-right corner.

# Projects and tabs

| Keys | Action |
| --- | --- |
| `<leader>pa` | Add a project folder |
| `<leader>po` | Open the project picker |
| `<leader>pc` | Close the current tab, warning about unsaved buffers |
| `<C-]>` / `<C-\>` | Previous / next tab |
| `gt` / `gT` | Next / previous tab (standard) |

Each project opens in a real tab with a tab-local working directory (`:tcd`) and immediately shows a Telescope file picker at the project root. The top line shows project tabs labeled by their directory name; the line below shows the current tab's buffers. In the project picker, `<C-d>` removes the selected project. `:ProjectAdd [path]` and `:ProjectOpen` are also available. `<leader>pc` leaves the last tab open.

# Terminal

| Keys | Action |
| --- | --- |
| `<leader>tt` | Toggle the project terminal |
| `<C-t>` | Toggle the project terminal from terminal mode |
| `<C-x>` | Return to normal mode from terminal mode |

There is one persistent bottom terminal per project directory, shared by tabs on the same directory. Tabs for different projects get different shells. Closing and reopening reuses the shell; if the terminal is the last window, it is replaced by the alternate buffer instead of closing Neovim. Closing a project tab removes an idle terminal; `<leader>pc` refuses to close while a process is running and focuses the terminal instead.

# Display and indentation

- Every buffer has an 80-column guide (`colorcolumn=80`).
- Tabs are 4 columns wide everywhere. `expandtab` is on by default, so indentation uses 4 spaces; filetypes that require hard tabs, such as Make, keep tabs at a 4-column width.
- Relative line numbers are enabled.
- The tabline shows project tabs only; buffers are shown on the `winbar` line below it. Each project tab uses its own working directory.
- `cursorlineopt=both` makes `cursorline` highlight both the current line and its line number.
- Whitespace is visible: tabs show as `» `, trailing spaces as `·`, and non-breaking spaces as `␣`.
- Git signs and fold markers share one column: `│`/`_`/`~`/`┆` show changes, while ``/`` show open/closed folds. Diagnostics are shown to the right of the line number.
- Code does not wrap. Markdown, plain text, git commit messages, and AsciiDoc soft-wrap.
- Live substitution previews (`inccommand=split`), case-insensitive command-line completion, `shiftround`, capped completion popups, and smoother scrolling/jumps are enabled.

# Code navigation and folds

Tree-sitter textobjects provide Helix-style motions between code structures.

| Keys | Action |
| --- | --- |
| `]f` / `[f` | Next/previous function |
| `]t` / `[t` | Next/previous type/class |
| `]a` / `[a` | Next/previous parameter/argument |
| `]c` / `[c` | Next/previous comment |
| `<C-Space>` | Expand selection to the parent node |
| `<BS>` | Contract selection to the child node (visual mode) |
| `zR` / `zM` | Open/close all folds |
| `zr` / `zm` | Open folds except kinds / close folds by kind |
| `za` | Toggle the fold under the cursor |
| `K` | Peek folded lines, otherwise LSP hover |

Counts work (`3]f`), and jumps are added to the jumplist. `]c` / `[c` keep the built-in diff-mode change motions. `gf` remains available for the built-in file-under-cursor jump. Neovim's `an` / `in` also expand and contract nodes in visual and operator modes.

Folds use `nvim-ufo` with Treesitter and indentation fallbacks. All folds start open (`foldlevel=99`), and the fold level column is hidden (`foldcolumn=0`); fold markers are drawn in the same status column as Git signs. A folded block keeps its closing bracket visible at the end of the folded line.

# Tests and debugging

Neotest and DAP load on first use, so opening a Python file does not start the debugger UI or test adapter.

| Keys | Action |
| --- | --- |
| `<leader>tr` | Run the nearest Python test |
| `<leader>tf` | Run the current Python test file |
| `<leader>ts` | Toggle the test summary |
| `<leader>td` | Debug the nearest Python test |
| `<F5>` | Continue |
| `<F10>` / `<F11>` / `<F12>` | Step over / into / out |
| `<leader>db` | Toggle a breakpoint |
| `<leader>du` | Toggle the DAP UI |

Tests run through pytest using `neotest-python`. DAP uses `nvim-dap-python` and `uv run --with debugpy`; `:Neotest` and the `:Dap*` commands load their plugins on demand.

# Multiple cursors

`multicursor.nvim` lazy-loads on its first key. Leader is Space.

| Keys | Action |
| --- | --- |
| `<leader>mj` / `<leader>mk` | Add a cursor below/above |
| `<leader>mn` | Add the next match |
| `<leader>ma` | Add all matches |
| `<leader>mc` | Clear all cursors |
| `<Esc>` | Clear cursors while active, or re-enable disabled cursors |

Insert, delete, and visual-mode changes apply to every active cursor.

# Credits

1. Lazyvim starter https://github.com/LazyVim/starter, as NvChad's starter was inspired by LazyVim's.
