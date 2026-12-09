return {
  {
    "nvim-neotest/neotest",
    cmd = "Neotest",
    keys = {
      { "<leader>tr", desc = "Run nearest Python test" },
      { "<leader>tf", desc = "Run Python test file" },
      { "<leader>ts", desc = "Toggle test summary" },
      { "<leader>td", desc = "Debug nearest Python test" },
    },
    dependencies = {
      "nvim-neotest/nvim-nio",
      "nvim-lua/plenary.nvim",
      "antoinemadec/FixCursorHold.nvim",
      "nvim-treesitter/nvim-treesitter",
      "nvim-neotest/neotest-python",
    },
    config = function()
      require "configs.neotest"
    end,
  },

  {
    "mfussenegger/nvim-dap",
    module = "dap",
    cmd = {
      "DapClearBreakpoints",
      "DapContinue",
      "DapDisconnect",
      "DapEval",
      "DapNew",
      "DapPause",
      "DapRestartFrame",
      "DapSetLogLevel",
      "DapShowLog",
      "DapStepInto",
      "DapStepOut",
      "DapStepOver",
      "DapTerminate",
      "DapToggleBreakpoint",
      "DapToggleRepl",
    },
    keys = {
      { "<F5>", desc = "DAP continue" },
      { "<F10>", desc = "DAP step over" },
      { "<F11>", desc = "DAP step into" },
      { "<F12>", desc = "DAP step out" },
      { "<leader>db", desc = "Toggle breakpoint" },
      { "<leader>du", desc = "Toggle DAP UI" },
    },
    dependencies = {
      "rcarriga/nvim-dap-ui",
      "nvim-neotest/nvim-nio",
      "mfussenegger/nvim-dap-python",
    },
    config = function()
      require "configs.dap"
    end,
  },
}
