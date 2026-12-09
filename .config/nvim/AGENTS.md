# AGENTS.md

Personal NvChad v2.5 config for Python/Lua editing. Edit this repo, never `~/.local/share/nvim/lazy/` (regenerated/replaced).

## Layout and load order

- `init.lua`: set `base46_cache` and leader first, prepend lazy.nvim, `lazy.setup` (NvChad then `plugins`), load the `defaults`/`statusline` base46 caches, then `options`/`autocmds`; `mappings` is deferred with `vim.schedule`. Do not reorder, and do not expect mappings to exist during startup.
- `lua/chadrc.lua` must match `NvChad/ui` v3.0's `nvconfig.lua`; theme is `vague`; NvChad is pinned to v2.5, `ui`/`base46` to v3.0. Its tabufline has `lazyload = false`, order `{ "tabs" }`, and the custom `tabs` module from `configs/tabufline.lua`; buffers live in `winbar`.
- `lua/plugins/init.lua` and auto-imported `lua/plugins/*.lua` hold specs. NvChad already supplies conform, lspconfig, telescope, nvim-tree, cmp, etc.; override in a same-name spec with `opts`/`config`, never add a duplicate plugin.
- `lua/configs/*.lua` wiring: `tabufline.lua` from `chadrc`; `terminal.lua` from `mappings`; `statuscolumn.lua`, `projects.lua`, and `bufferbar.lua` from `options`.
- `projects.lua` stores paths in `stdpath("data")/projects.json` and opens a project in a new `:tcd` tab with `Telescope find_files`. `:ProjectAdd`/`:ProjectOpen` are the command forms; `<C-d>` removes a project in the picker.
- `bufferbar.lua` renders `winbar` per window; it returns empty for nvim-tree, terminal, help, and quickfix windows.
- `nvimtree.lua` puts the tree on the right, closes it after opening, and enables diagnostics. It forces `update_lsp` on `FileType NvimTree`/`BufWritePost` because nvim-tree only reacts to `DiagnosticChanged`.
- `lua/options.lua`, `lua/mappings.lua`, and `lua/autocmds.lua` load NvChad defaults first; custom entries must come after. `mappings.lua` deletes unused NvChad defaults and built-in `]`/`[` list motions, so keep `<leader>e` as the tree toggle and do not re-add `<C-n>`.
- Project tabs use `<C-]>`/`<C-\>` and `<leader>pc`; `pc` warns about unsaved buffers and blocks the last project tab while its terminal has a process. `]t`/`[t` remain treesitter type jumps.
- FileType autocmds force 4-column indentation; `autocmds.lua` applies `wrap` per window on `FileType`/`BufWinEnter` so prose wraps and code resets it. Do not regress to a prose-only callback: `wrap`/`linebreak` are window-local.
- `options.lua` sets `signcolumn=yes` and calls `configs/statuscolumn.lua`, `configs/projects.lua`, and `configs/bufferbar.lua`; `plugins/init.lua` overrides gitsigns with font-independent signs.
- LSP uses the native API: add servers to `vim.lsp.enable` in `configs/lspconfig.lua`, not `require("lspconfig").server.setup()`. NvChad enables `lua_ls` in its `defaults()`. `plugins/fidget.lua` loads fidget.nvim on `LspAttach` for progress.

## Python setup and traps

- `plugins/mason.lua` is the declarative Mason install list (`run_on_start` after 3 s). It installs `basedpyright`, `ruff`, `stylua`, and `tree-sitter-cli`, plus NvChad's Lua/HTML/CSS servers. Mason cannot install Python, uv, Neovim, a C compiler, or Node/npm.
- `configs/lspconfig.lua` enables `basedpyright` + `ruff` (plus html/cssls). `basedpyright` runs in `standard` mode and is pointed at `<project>/.venv/bin/python` in `before_init` when the venv exists. Do not add pyright/ty alongside it; duplicate type diagnostics.
- `plugins/python.lua` lazy-loads neotest on commands/keys and nvim-dap on commands/keys. `nvim-dap-python` is a dependency of nvim-dap so `configs/dap.lua` can always require it.
- `configs/dap.lua` calls `require("dap-python").setup("uv")`; debugpy is launched through `uv run --with debugpy`. No Mason debugpy package is used.
- `configs/neotest.lua` uses `neotest-python` with `runner = "pytest"`. The interpreter is `<project>/.venv/bin/python` if present, otherwise `python3`. Run `uv sync` first so `.venv` exists.
- `configs/conform.lua`: Python formats on save with `ruff_organize_imports` then `ruff_format`; Lua is not formatted on save. `:ConformInfo` lazy-loads conform.
- Treesitter parsers install on demand from `FileType`; `plugins/treesitter.lua` sets `build = false` to disable NvChad's `TSInstallAll`. Do not switch to `install "all"`. This needs the `tree-sitter` CLI (Mason installs it); pending installs retry after `MasonToolsUpdateCompleted`.
- `plugins/multicursor.lua` lazy-loads on the first `<leader>m`; keys are `mj`/`mk` (below/above), `mn` (next match), `ma` (all), `mc` (clear). Mappings live in `configs/multicursor.lua`.
- Visual-mode `m` needs the explicit which-key trigger `{ "m", mode = "x" }` in `plugins/init.lua`; auto-triggers skip single-letter prefixes other than `g`/`z`/`Z`.
- `plugins/navigation.lua` customizes nvim-ufo. Keep `enable_get_fold_virt_text = true` and the provider function, or folded signatures break.
- `lazy-lock.json` is generated and committed; do not hand-edit it.

## Prerequisites

A fresh machine needs Neovim 0.12+, uv, Python 3.14 (Silverblue already includes it), a C compiler, `git`/`curl`/`unzip`/`gzip`/`tar`, Node/npm (Mason HTML/CSS servers), `ripgrep`/`fd`, and `stylua` for checks; `lazygit` is optional. The host config is in `../../SILVERBLUE.md`.

## Commands

- Load check: `nvim --headless "+qa" 2>&1`; read the output because exit status can be 0 even with init errors.
- Format: `stylua --check .`; `stylua .` fixes.
- Install plugins: `nvim --headless "+Lazy! install" +qa`; restore lockfile: `nvim --headless "+Lazy! restore" +qa`.
- Install Mason tools: `:MasonToolsInstallSync` in a normal session (first launch also runs them after ~3 s).
- Do not use `:Lazy sync` or `:Lazy update` for routine checks; both update plugins and rewrite `lazy-lock.json`.
- Python tooling: `:lsp` or `:checkhealth vim.lsp`, `:Mason`, `:ConformInfo`. `:LspInfo` is not defined on Neovim 0.12.
- Test a real project: `uv sync`, then `:Neotest` or `<leader>tr`; `uv run --with debugpy python -m debugpy.adapter` must work for DAP.

## Style

- Follow `.stylua.toml`: 2 spaces, 120 columns, double quotes, no call parentheses (`require "foo"` unless chaining).
- `README.md` documents user-facing keymaps and behavior; update it when behavior changes.
