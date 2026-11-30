# INSTALL.md

Install notes for this repository's `mobile-debian` branch on Debian 13, in ten phases: assumptions, niri, the pinned versions, the packages, waybar, the services, the console, the dotfiles, the extras, and the first login.

## Before you start

Start after a working Debian 13 (trixie) install with systemd, network and a normal sudo user; the base set is assumed rather than pinned: a kernel, bash, git, curl, sudo, grub, a network daemon and systemd-logind. There is no dinit, elogind or user-service spawner to install: Debian's systemd user manager starts the niri user service.

The niri login depends on a working systemd user manager, stated as a prerequisite and never managed: the niri package built in the Niri phase installs `niri-session`, `niri.service` and `niri-shutdown.target` into `/usr/lib/systemd/user`; greetd's PAM session starts the user manager, and `niri-session` starts `niri.service` on each login. This doc does not create or enable a niri service.

Clone the repository on the `mobile-debian` branch into `~/dotfiles`:

    git clone -b mobile-debian https://github.com/berinhardt/dotfiles.git ~/dotfiles

and `cd ~/dotfiles` so every later command runs from the checkout root.

If `~/dotfiles` already exists and is non-empty, use it when it is this repository; otherwise choose another path and keep the later commands running from it.

## Niri

Niri is a prerequisite and is not in Debian trixie. Build the pinned v26.04 release from source; the resulting package installs `niri`, `niri-session`, the Wayland session entry and the systemd user units.

If `~/niri` does not exist, clone the release:

    git clone --branch v26.04 --depth 1 https://github.com/niri-wm/niri.git ~/niri

Install the build dependencies listed in `~/niri/PACKAGES`:

    sudo apt install rustup gcc clang libudev-dev libgbm-dev libxkbcommon-dev libegl1-mesa-dev libwayland-dev libinput-dev libdbus-1-dev libsystemd-dev libseat-dev libpipewire-0.3-dev libpango1.0-dev libdisplay-info-dev

Select stable Rust and install the Debian packager:

    rustup default stable
    cargo install cargo-deb

Build and install the package from the source checkout:

    cd ~/niri
    cargo deb
    sudo dpkg -i target/debian/niri*.deb
    sudo apt install -f

The result is `target/debian/niri_26.4.0-1_amd64.deb`. Its declared dependencies are `alacritty` and `fuzzel`; `apt install -f` installs them. The installed binary prints `niri 26.04`; the package version is `26.4.0-1`.

## Pinned versions

Versions are the reference machine's `dpkg-query -W` and `apt-cache policy` output, captured 2026-11-19. The table is a snapshot, not a target: Debian may print a newer `+deb13uN` or `~deb13uN` suffix, and the print-only check in Packages is never a failure signal — compare the printed names and versions to the table.

Group one — log in and see the bar:

| Package | Source | Version |
| --- | --- | --- |
| niri | source v26.04 | 26.4.0-1 |
| waybar | source 0.16.0 | 0.16.0 |
| greetd | trixie | 0.10.3-4 |
| tuigreet | trixie | 0.9.1-5 |
| alacritty | trixie | 0.15.1-3 |
| fuzzel | trixie | 1.12.0+ds-1 |
| swaybg | trixie | 1.2.1-1 |
| lxpolkit | trixie | 0.5.6-2 |
| pipewire-audio | trixie | 1.4.2-1 |
| wireplumber | trixie | 0.5.8-2 |
| BitstromWera Nerd Font | nerd-fonts release | 3.x |
| papirus-icon-theme | trixie | 20250501-1 |

Group two — everything else the configs invoke:

| Package | Source | Version |
| --- | --- | --- |
| firefox-esr | trixie-security | 153.7.0esr-1~deb13u1 |
| thunar | trixie | 4.20.2-1+deb13u1 |
| pavucontrol | trixie | 6.1-1 |
| playerctl | trixie | 2.4.1-3 |
| brightnessctl | trixie | 0.5.1-3.1 |
| swaylock | trixie | 1.8.2-1 |
| swayidle | trixie | 1.8.0-1 |
| slurp | trixie | 1.5.0-1 |
| grim | trixie | 1.4.0+ds-2+b1 |
| wl-clipboard | trixie | 2.2.1-2 |
| python3 | trixie | 3.13.5-1 |
| neovim | upstream tarball | 0.11.2 or later |

Footnote — package and binary: `tuigreet` provides `tuigreet`; `wl-clipboard` provides `wl-copy`/`wl-paste`; the upstream Neovim tarball provides `nvim`; `python3` provides `python3`; `pipewire-audio` pulls `pipewire-pulse` for PulseAudio-protocol clients such as `pavucontrol`; `wireplumber` provides `wpctl`; `firefox-esr` provides both `firefox` and `firefox-esr`; `lxpolkit` is the polkit authentication agent.

Footnote — niri: trixie does not package niri. The Niri phase builds 26.04 from source; the package version is `26.4.0-1` and the binary prints `niri 26.04`.

Footnote — waybar: the bar's `display-condition: only-populated` requires waybar 0.16. The waybar phase builds 0.16.0 from source because trixie ships 0.12.0, which renders every workspace, including inactive empty ones.

Footnote — font: there is no BitstromWera Nerd Font package in trixie; the Extras phase installs the Nerd Fonts release into `~/.local/share/fonts`.

Every apt row is in Debian 13 main or Debian security. No third-party apt repository is used; niri, waybar, Neovim and the font come from upstream.

## Packages

Refresh the package index:

`sudo apt update`

Install the tools the later phases and the editor need:

`sudo apt install curl ca-certificates unzip ripgrep fd-find fzf`

`fd-find` installs the `fdfind` binary; LazyVim accepts either `fd` or `fdfind`.

Then install the packages that get the machine to the bar:

`sudo apt install greetd tuigreet alacritty fuzzel thunar pavucontrol playerctl brightnessctl swaylock swayidle slurp grim wl-clipboard python3 papirus-icon-theme lxpolkit swaybg pipewire-audio firefox-esr`

Debian's audio system is PipeWire, not PulseAudio. `pipewire-audio` pulls in `wireplumber`, `pipewire-pulse` and `pipewire-alsa`; the configuration uses WirePlumber directly through `wpctl`, while `pavucontrol` and other PulseAudio-protocol clients reach PipeWire through `pipewire-pulse`. Do not install `pulseaudio`: it conflicts with `pipewire-audio`.

Do not install `waybar` from apt: trixie ships 0.12.0, which cannot hide inactive empty workspaces. The waybar phase builds 0.16.0 from source. Do not install `niri` from apt either: trixie does not package it, and the Niri phase already built it.

`firefox-esr` provides both `/usr/bin/firefox` and `/usr/bin/firefox-esr`, so the `Mod+Space` binding works unchanged.

`foot` is optional: the farm links its config, but the session uses `alacritty`.

`sudo apt install foot`

The print-only check — `dpkg-query` followed by the apt-installed names, nothing else. Waybar is omitted because the next phase installs it:

    dpkg-query -W -f='${Package} ${Version}\n' niri greetd tuigreet alacritty fuzzel thunar pavucontrol playerctl brightnessctl swaylock swayidle slurp grim wl-clipboard python3 papirus-icon-theme lxpolkit swaybg pipewire-audio wireplumber firefox-esr

The command changes nothing and never installs; a missing name prints an error, and the exit status is not a pass/fail signal — the reader compares the printed names and versions to the table.

Binary version prints:

`niri --version` — expected `niri 26.04`; the printed commit suffix is not asserted.

`waybar --version` — checked after the waybar phase; expected `Waybar v0.16.0`.

`command -v wpctl` — expected `/usr/bin/wpctl`; `wpctl` comes from `wireplumber`.

## Waybar

Trixie ships waybar 0.12.0, whose `niri/workspaces` module has no `display-condition: only-populated`; it renders every workspace, including inactive empty ones. Build the pinned 0.16.0 from source into `/usr/local`; do not install the apt package.

Install the build dependencies:

    sudo apt install build-essential meson ninja-build cmake pkgconf scdoc git libgtkmm-3.0-dev libjsoncpp-dev libsigc++-2.0-dev libfmt-dev libspdlog-dev libwayland-dev wayland-protocols libxkbregistry-dev libgtk-layer-shell-dev libdbusmenu-gtk3-dev libnl-3-dev libnl-genl-3-dev libupower-glib-dev libinput-dev libevdev-dev libsystemd-dev libudev-dev libpipewire-0.3-dev libwireplumber-0.5-dev

Trixie's `wayland-protocols` is 1.44, but `ext-background-effect-v1` only appeared in 1.45. Waybar 0.16 still guards that protocol with `>= 1.41`, so raise the guard to 1.45. This disables Waybar's optional bar-blur support, which this configuration does not use.

Clone the pinned release and apply the guard before configuring:

    mkdir -p ~/build
    cd ~/build
    git clone --depth 1 --branch 0.16.0 https://github.com/Alexays/Waybar.git
    cd Waybar
    sed -i "s/version_compare('>=1.41')/version_compare('>=1.45')/" meson.build protocol/meson.build

Configure with only the modules this configuration uses, and with downloads disabled so a missing dependency fails instead of silently fetching a subproject:

    meson setup build --prefix=/usr/local -Dniri=true -Dmango=false -Dumbriel=false -Dwireplumber=enabled -Dpulseaudio=disabled -Dcava=disabled -Dtests=disabled -Dman-pages=enabled -Djack=disabled -Dsndio=disabled -Dmpd=disabled -Dgps=disabled -Dwwan=disabled -Dmpris=disabled --wrap-mode=nodownload

Build and install:

    ninja -C build
    sudo ninja -C build install
    sudo ldconfig
    hash -r

The install lands in `/usr/local/bin/waybar`, which precedes any apt copy in `/usr/bin`. A rerun after a source or option change starts with `rm -rf build`.

The arrival check:

`waybar --version` — expected `Waybar v0.16.0`.

If bar blur is wanted later, build `wayland-protocols` 1.45 or newer into `/usr/local` instead of patching the guard, then rebuild Waybar without the `sed` line.

## Services

The machine's login needs greetd: it starts the session at boot, and niri is started per login by `niri-session`. The service phase is greetd's systemd unit; niri is deliberately not a system service.

Installing the `greetd` package in the Packages phase creates the `_greetd` system user and enables the packaged unit. That unit may already be running with its default agreety configuration on virtual terminal 7; the restart below replaces it with the repository's drop-in.

Copy the repository's greetd drop-in over the packaged one, run from the checkout root:

`sudo install -Dm644 etc/greetd/config.toml /etc/greetd/config.toml`

The drop-in replaces the packaged default: it carries `user = "_greetd"`, keeps the safe virtual terminal at `vt = 7`, and launches the greeter as tuigreet with `--cmd 'niri-session'`. The greeter runs on the seventh virtual terminal, clear of agetty's first six.

Enable and restart the unit, then check that it started:

`sudo systemctl enable greetd`

`sudo systemctl restart greetd`

`systemctl status greetd`

A failed start is diagnosed with `journalctl -u greetd -b --no-pager`. The Debian unit is aliased to `display-manager.service`, so no separate display-manager selection is needed.

Never enable niri as a system service: `niri-session` starts the systemd user service `niri.service` on each login. There is no dinit user service, `/var/log/dinit` directory or `dinitctl` command in this install.

## Console

The console banner is the repository's `etc/issue`. Install it over Debian's default:

`sudo install -Dm644 etc/issue /etc/issue`

The banner draws the CG logo with the half-block glyphs `▀` (U+2580) and `▄` (U+2584). Trixie's default console font, `Lat15-Fixed16`, does not map either glyph, so the logo would render with gaps. `Ethiopian-Fixed16` (already in `/usr/share/consolefonts` from `console-setup`) is the same 8x16 Fixed face — 490 of its glyphs are byte-identical to `Lat15-Fixed16` — and maps `▀`, `▄` and `█`. Select it in `/etc/default/console-setup` (setting `FONT` takes precedence over `CODESET`, `FONTFACE` and `FONTSIZE`):

`FONT="Ethiopian-Fixed16.psf.gz"`

Then regenerate the console configuration and the cached early-boot font:

`sudo setupcon --save`

The arrival check on tty1–6 is `printf '\u2580\u2584\u2588\n'`, expected `▀▄█`.

`Ethiopian-Fixed16` is a 512-glyph font, which the framebuffer console accepts; the VGA 16-to-8 colour fallback only applies to VGA text mode. It drops 38 Latin-9 characters (including `Å Ø Ý Ð Š Ž ƒ`). If those matter, keep `Lat15-Fixed16` and load an 8x16 companion font that maps U+2580 and U+2584 next to it instead.

agetty reads the banner when it starts, so log out and back in, or restart the getty unit from another VT, to see the new issue.

## Dotfiles

The farm links the checkout's `bashrc` and the six configuration directories `alacritty`, `foot`, `fuzzel`, `niri`, `nvim` and `waybar` from `config/`. The farm runs as the normal user from the checkout root.

The farm is replace-on-rerun: remove the existing `~/.bashrc`, link it to the checkout's `bashrc`, create `~/.config`, and remove and link each of the six directories from `config/` into `~/.config/`:

`rm -f ~/.bashrc`

`ln -s "$PWD/bashrc" ~/.bashrc`

`mkdir -p ~/.config`

`rm -rf ~/.config/alacritty ~/.config/foot ~/.config/fuzzel ~/.config/niri ~/.config/nvim ~/.config/waybar`

A real directory at a link path is destroyed by design.

`ln -s "$PWD/config/alacritty" ~/.config/alacritty`

`ln -s "$PWD/config/foot" ~/.config/foot`

`ln -s "$PWD/config/fuzzel" ~/.config/fuzzel`

`ln -s "$PWD/config/niri" ~/.config/niri`

`ln -s "$PWD/config/nvim" ~/.config/nvim`

`ln -s "$PWD/config/waybar" ~/.config/waybar`

The link targets are absolute, inside the checkout, so the checkout must stay put.

The arrival check: `niri validate -c ~/.config/niri/config.kdl`.

## Extras

The lock screen image comes from the grub theme; this step is for the image, not the boot menu.

`sudo mkdir -p /boot/grub/themes`

`sudo cp -rT boot/grub/themes/darta /boot/grub/themes/darta`

The copy uses `-T`, so a second run replaces the destination in place instead of creating `darta/darta`. The lock binds the image at `/boot/grub/themes/darta/grub-background.png`.

The bar's stylesheet asks for BitstromWera Nerd Font, and trixie has no Nerd Font package. Install the Nerd Fonts release into the user font directory:

    mkdir -p ~/.local/share/fonts
    curl -fLo /tmp/BitstreamVeraSansMono.zip https://github.com/ryanoasis/nerd-fonts/releases/latest/download/BitstreamVeraSansMono.zip
    unzip -o /tmp/BitstreamVeraSansMono.zip -d ~/.local/share/fonts
    fc-cache -f

`fc-match "BitstromWera Nerd Font"` — expected to print a `BitstromWeraNerdFont-*` file, not DejaVu Sans or Adwaita Mono.

Trixie's `neovim` is 0.10.4, but the locked LazyVim 15.14 checks for Neovim 0.11.2 or later. Install the upstream tarball into `/opt` and put it first in `PATH` through `/usr/local/bin`:

    curl -fLo /tmp/nvim.tar.gz https://github.com/neovim/neovim/releases/download/v0.12.6/nvim-linux-x86_64.tar.gz
    sudo rm -rf /opt/nvim
    sudo tar -C /opt -xzf /tmp/nvim.tar.gz
    sudo mv /opt/nvim-linux-x86_64 /opt/nvim
    sudo ln -sf /opt/nvim/bin/nvim /usr/local/bin/nvim
    hash -r

The tarball is `nvim-linux-arm64.tar.gz` on arm64.

`nvim --version | head -1` — expected `NVIM v0.12.6`. `type -a nvim` — expected `/usr/local/bin/nvim` before `/usr/bin/nvim`.

Register Neovim as the system's `vi` and `vim` through Debian's alternatives, so tools that call `vi` or `vim` reach the same editor. Neovim is not a dpkg package, so it is registered by hand:

    sudo update-alternatives --install /usr/bin/vi  vi  /opt/nvim/bin/nvim 60
    sudo update-alternatives --install /usr/bin/vim vim /opt/nvim/bin/nvim 60
    sudo update-alternatives --set vi  /opt/nvim/bin/nvim
    sudo update-alternatives --set vim /opt/nvim/bin/nvim

The commands create the `vi` and `vim` link groups if trixie's `vim` package is not installed, and force Neovim to the front if it is. Neovim ignores the name it is called by, so `vi` and `vim` behave exactly like `nvim`; the `view`, `vimdiff` and `ex` groups are deliberately left alone.

The arrival check: `readlink -f "$(command -v vi)"` — expected `/opt/nvim/bin/nvim`.

Then run the editor once, so its plugins install from the lockfile rather than the doc:

`nvim`

Plugin versions come from `lazy-lock.json` — the only source.

## First login

Enter the session at tuigreet and check what you see.

- The bar appears with its wallpaper.
- A single window on the first workspace shows one pill numbered 1 — not a pill for the trailing empty workspace.
- Closing the last window leaves the focused empty workspace's pill visible.
- Each screen's bar describes that screen.
- The bar's text is BitstromWera Nerd Font, not Adwaita Mono.
- A volume key moves the audio module.
- Right-clicking that module opens the volume control (`pavucontrol` through `pipewire-pulse`).
- `Mod+Return` opens a terminal.
- `Mod+D` opens the launcher with Papirus icons.
- `Mod+Z` shows the wallpaper image under the lock screen.
- `Print` copies a screenshot.
- `Mod+1` focuses displayed workspace 1.
- `Mod+Shift+Return` opens the ssh picker.
- An empty audio module means WirePlumber is not running; check `systemctl --user status wireplumber`.
- If the bar's text does not match the expected font (for example it falls back to Adwaita Mono), the stylesheet edit did not land or `fc-cache` was not run.

If the greeter sends you straight back to the login screen, the systemd user manager is the first thing to check: `journalctl --user -b --no-pager`, then `systemctl --user status niri.service`.
