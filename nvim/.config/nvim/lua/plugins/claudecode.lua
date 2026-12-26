-- Claude Code inside Neovim
return {
  "coder/claudecode.nvim",
  dependencies = { "folke/snacks.nvim" },
  opts = {
    terminal = { split_side = "right", split_width_percentage = 0.38 },
  },
  cmd = { "ClaudeCode", "ClaudeCodeFocus", "ClaudeCodeSend", "ClaudeCodeAdd" },
  keys = {
    { "<leader>ac", "<cmd>ClaudeCode<cr>", desc = "Open or close Claude" },
    { "<leader>af", "<cmd>ClaudeCodeFocus<cr>", desc = "Jump to Claude" },
    { "<leader>ar", "<cmd>ClaudeCode --resume<cr>", desc = "Resume a session" },
    { "<leader>ab", "<cmd>ClaudeCodeAdd %<cr>", desc = "Share this file" },
    { "<leader>as", "<cmd>ClaudeCodeSend<cr>", mode = "v", desc = "Send selection" },
    { "<leader>aa", "<cmd>ClaudeCodeDiffAccept<cr>", desc = "Accept edit" },
    { "<leader>ad", "<cmd>ClaudeCodeDiffDeny<cr>", desc = "Reject edit" },
    -- From Claude's panel, back to your code
    { "<C-w><C-w>", "<C-\\><C-n><C-w>w", mode = "t", desc = "Back to code" },
  },
}
