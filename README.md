# dotfiles

My Linux Mint desktop: i3, Polybar, rofi, picom, Alacritty and Neovim, set up for
two monitors (1440p main, 1080p vertical).

## Use it

Each folder mirrors the home folder, so [GNU Stow](https://www.gnu.org/software/stow/)
can link the parts you want:

    git clone <this repo> ~/dotfiles
    cd ~/dotfiles
    stow i3 polybar rofi picom alacritty nvim cheatsheet dunst shell

Move any existing configs out of the way first. The Neovim config works on its own:
`stow nvim`.

`system/` (login screen and mouse) and `obsidian/` (a CSS snippet) are copied by hand.

## Needs

- JetBrainsMono Nerd Font and the Papirus icon theme
- `feh`, `maim`, `xclip`, `playerctl`, `xss-lock`, `i3lock`
- Monitor names and sizes are set in `display.sh`, `workspaces.conf` and the Polybar config

## Privacy check

`scan.py` looks for names, emails, addresses and keys. To run it before every commit:

    git config core.hooksPath .githooks
