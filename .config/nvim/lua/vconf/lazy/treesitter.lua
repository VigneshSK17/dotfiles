-- highlight = {
--   enable = true,
--   additional_vim_regex_highlighting = false,
-- },
-- indent = {
--   enable = true,
--   disable = { "python", "c" }
-- },

return {
	"nvim-treesitter/nvim-treesitter",
	lazy = false,
	build = ":TSUpdate",
	branch = "main",
}
