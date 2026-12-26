-- Language support: errors, autocomplete, docs, go-to-definition
local servers = {
  "pyright",        -- Python
  "rust_analyzer",  -- Rust (installed through rustup, not Mason)
  "gopls",          -- Go
  "bashls",         -- Bash
  "terraformls",    -- Terraform
  "lua_ls",         -- Lua (for this config)
  "ts_ls",          -- JavaScript / TypeScript
  "html",           -- HTML
}

return {
  {
    "williamboman/mason.nvim",
    lazy = false,
    priority = 900,
    config = function()
      require("mason").setup()

      -- Extra tools that aren't language servers
      local registry = require("mason-registry")
      registry.refresh(function()
        for _, tool in ipairs({ "tree-sitter-cli", "shellcheck" }) do
          local ok, pkg = pcall(registry.get_package, tool)
          if ok and not pkg:is_installed() then
            pkg:install()
          end
        end
      end)
    end,
  },
  {
    "williamboman/mason-lspconfig.nvim",
    dependencies = { "williamboman/mason.nvim", "neovim/nvim-lspconfig" },
    config = function()
      require("mason-lspconfig").setup({
        ensure_installed = vim.tbl_filter(function(s)
          return s ~= "rust_analyzer"
        end, servers),
        automatic_enable = false,
      })
    end,
  },
  {
    "neovim/nvim-lspconfig",
    lazy = false,
    dependencies = { "hrsh7th/cmp-nvim-lsp" },
    config = function()
      vim.lsp.config("*", {
        capabilities = require("cmp_nvim_lsp").default_capabilities(),
      })
      vim.lsp.enable(servers)

      -- Show error messages next to the line
      vim.diagnostic.config({ virtual_text = true, severity_sort = true })

      vim.keymap.set("n", "K", vim.lsp.buf.hover, { desc = "Show docs" })
      vim.keymap.set("n", "<leader>gd", vim.lsp.buf.definition, { desc = "Go to definition" })
      vim.keymap.set("n", "<leader>gr", vim.lsp.buf.references, { desc = "Find references" })
      vim.keymap.set("n", "<leader>ca", vim.lsp.buf.code_action, { desc = "Suggested fixes" })
    end,
  },
}
