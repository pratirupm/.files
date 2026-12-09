local neotest = require "neotest"
local map = vim.keymap.set

local function project_python()
  local root = vim.fs.root(0, { "pyproject.toml", "setup.py", "setup.cfg", ".git" }) or vim.fn.getcwd()
  local python = root .. "/.venv/bin/python"

  if vim.uv.fs_stat(python) then
    return python
  end

  return "python3"
end

neotest.setup {
  adapters = {
    require "neotest-python" {
      runner = "pytest",
      python = project_python,
      dap = { justMyCode = false },
    },
  },
}

map("n", "<leader>tr", neotest.run.run, { desc = "Run nearest Python test" })
map("n", "<leader>tf", function()
  neotest.run.run(vim.fn.expand "%")
end, { desc = "Run Python test file" })
map("n", "<leader>ts", neotest.summary.toggle, { desc = "Toggle test summary" })
map("n", "<leader>td", function()
  neotest.run.run { strategy = "dap" }
end, { desc = "Debug nearest Python test" })
