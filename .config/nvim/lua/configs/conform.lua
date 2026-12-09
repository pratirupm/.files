local options = {
  formatters_by_ft = {
    lua = { "stylua" },
    python = { "ruff_organize_imports", "ruff_format" },
  },

  format_on_save = function(bufnr)
    if vim.bo[bufnr].filetype ~= "python" then
      return nil
    end

    return {
      timeout_ms = 1000,
      lsp_format = "never",
    }
  end,
}

return options
