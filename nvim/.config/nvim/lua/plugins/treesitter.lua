-- Better syntax highlighting
local languages = {
  "python", "rust", "go", "gomod", "bash", "terraform", "hcl",
  "lua", "javascript", "typescript", "html", "css",
  "json", "yaml", "toml", "markdown", "markdown_inline",
}

return {
  "nvim-treesitter/nvim-treesitter",
  branch = "main",
  lazy = false,
  build = ":TSUpdate",
  dependencies = { "williamboman/mason.nvim" },
  config = function()
    -- Installs missing languages once Mason has the tree-sitter tool
    local function install()
      require("nvim-treesitter").install(languages)
    end
    if vim.fn.executable("tree-sitter") == 1 then
      install()
    else
      require("mason-registry"):on("package:install:success", function(pkg)
        if pkg.name == "tree-sitter-cli" then
          vim.schedule(install)
        end
      end)
    end

    vim.api.nvim_create_autocmd("FileType", {
      pattern = "*",
      callback = function()
        pcall(vim.treesitter.start)
      end,
    })
  end,
}
