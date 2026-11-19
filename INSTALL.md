# INSTALL.md

Install notes for this repository's `mobile` branch, in seven phases: assumptions, the pinned versions, the packages, the services, the dotfiles, the extras, and the first login.

## Before you start

Start after a working Artix install with dinit, network and a normal sudo user; the base set is assumed rather than pinned: `base`, a kernel, bash, git, curl, sudo, grub, a network daemon, elogind, and a user-service spawner such as `userspawn`.

The niri login depends on a working dinit user service, stated as a prerequisite and never managed: on a stock Artix install, `niri` and `niri.target` do not exist as dinit user services — `dbus-dinit-user` is installed before the service files are used — so `niri-session` fails until they do. Upstream ships the files — `resources/dinit/niri` and `resources/dinit/niri.target`, per [niri's packaging wiki](https://niri-wm.github.io/niri/Packaging-niri.html) — and this doc writes nothing: it does not create the files, does not version them, does not symlink them and does not enable the niri service; `niri-session` starts `niri.target` on each login.

Clone the repository on the `mobile` branch into `~/dotfiles`:

    git clone -b mobile https://github.com/berinhardt/dotfiles.git ~/dotfiles

and `cd ~/dotfiles` so every later command runs from the checkout root.

If `~/dotfiles` already exists and is non-empty, use it when it is this repository; otherwise choose another path and keep the later commands running from it.

The previous session's legacy `config/hypr/` is never linked.

## Pinned versions

Versions are the reference machine's `pacman -Q` output, captured 2026-11-18. The table is a snapshot, not a target: a later install may print a newer `pkgrel`, and the print-only check in Packages is never a failure signal — compare the printed names and versions to the table.

Group one — log in and see the bar:

| Package | Repo | Version |
| --- | --- | --- |
| niri | world | 26.04-1 |
| waybar | world | 0.16.0-1 |
| greetd | world | 0.10.3-2.1 |
| greetd-dinit | world | 20230923-3 † |
| greetd-tuigreet | world | 0.11.1-2 |
| alacritty | world | 0.17.0-1 |
| fuzzel | galaxy | 1.15.0-2 |
| hyprpaper | world | 0.8.5-3 |
| hyprpolkitagent | world | 0.2.0-3 |
| dbus-dinit-user | system | 20250819-3 † |
| pulseaudio | world | 17.0+r134+g77d25a1e6-2 |
| ttf-bitstream-vera-mono-nerd | galaxy | 3.5.1-2 |
| papirus-icon-theme | world | 20260801-1 † |

Group two — everything else the configs invoke:

| Package | Repo | Version |
| --- | --- | --- |
| firefox | galaxy | 160.0-1 |
| thunar | galaxy | 4.20.10-1 |
| pavucontrol | world | 1:6.2-2 † |
| playerctl | world | 2.4.1-5 |
| brightnessctl | world | 0.5.1-3 |
| swaylock | world | 1.8.6-1 |
| slurp | world | 1.5.0-2 |
| grim | world | 1.5.0-2 |
| wl-clipboard | world | 1:2.3.0-1 |
| python | system | 3.14.10-1 |
| neovim | world | 0.12.6-1 |

Footnote †: not present on the reference machine at capture time; the version is Artix's repository version from the same date.

Footnote — package and binary: `greetd-tuigreet` provides `tuigreet`; `wl-clipboard` provides `wl-copy`/`wl-paste`; `neovim` provides `nvim`; `python` provides `python3`; `pulseaudio` is the server behind `pactl`, which arrives through `libpulse`; `hyprpolkitagent` has no PATH binary and is spawned from its absolute path.

Footnote — waybar: the bar's `display-condition: only-populated` requires waybar 0.16; with 0.15 every workspace renders, including inactive empty ones.

Every row is in Artix's own repositories; no AUR helper and no `artix-archlinux-support` repository is needed.

## Packages

On a stock Artix ISO dated 2026-04-02 or later, PipeWire is the default audio system and `pipewire-pulse` conflicts with `pulseaudio`. PulseAudio is pinned deliberately, against Artix's default; the `pulseaudio` table row is the choice. If the removal was skipped or reported nothing, continue: the remaining `pipewire`/`wireplumber` packages are harmless because this configuration does not use them. Remove the PulseAudio bridge first:

`sudo pacman -Rns pipewire-pulse pipewire-pulse-dinit`

If `pipewire-pulse` is not installed, skip this line.

Then install the packages that get the machine to the bar:

`sudo pacman -Syu --needed niri waybar greetd greetd-dinit greetd-tuigreet alacritty fuzzel hyprpaper hyprpolkitagent dbus-dinit-user pulseaudio ttf-bitstream-vera-mono-nerd papirus-icon-theme`

And the packages the shortcuts invoke — the terminal, launcher, file manager, screenshots, media keys, lock screen and editor:

Skipping the second line is a stated option, not an error: the session starts, but the terminal, launcher, file manager, lock screen and editor are missing.

`sudo pacman -Syu --needed firefox thunar pavucontrol playerctl brightnessctl swaylock slurp grim wl-clipboard python neovim`

The print-only check — `pacman -Q` followed by all 24 names, nothing else:

pacman -Q niri waybar greetd greetd-dinit greetd-tuigreet alacritty fuzzel hyprpaper hyprpolkitagent dbus-dinit-user pulseaudio ttf-bitstream-vera-mono-nerd papirus-icon-theme firefox thunar pavucontrol playerctl brightnessctl swaylock slurp grim wl-clipboard python neovim

The command changes nothing and never installs; its exit status is not a pass/fail signal — the reader compares the printed names and versions to the table.

Binary version prints:

`waybar --version` — expected `Waybar v0.16.0` or later; 0.15 or earlier renders every workspace, including inactive empty ones.

`niri --version` — expected `niri 26.04`; the printed commit suffix is not asserted.

## Services

The machine's login needs greetd: it starts the session at login, and niri is started per login by `niri-session`. The service phase is greetd's path; niri is deliberately not a service here.

Guard the `greeter` user idempotently:

`id greeter >/dev/null 2>&1 || sudo useradd -r -d / -s /usr/bin/nologin greeter`

Create the log directory dinit needs before it starts the service:

`sudo install -d /var/log/dinit`

Copy the repository's greetd drop-in over the packaged one, run from the checkout root:

`sudo install -Dm644 etc/greetd/config.toml /etc/greetd/config.toml`

The drop-in replaces the packaged default (`vt = 1`, agreety): it carries `user = "greeter"`, keeps the safe virtual terminal at `vt = 7`, and launches the greeter as tuigreet with `--cmd 'niri-session'`. The greeter runs on the seventh virtual terminal, clear of agetty's first six.

Enable the service, then check that it started:

`sudo dinitctl enable greetd`

`dinitctl status greetd`

Never enable niri as a service: `niri-session` starts `niri.target` on each login, and a user service makes it refuse to start.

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

The copy uses `-T`, so a second run replaces the destination in place instead of creating `darta/darta`. The lock binds the image at `/boot/grub/themes/darta/grub-arch.png`.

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
- Right-clicking that module opens the volume control (`pavucontrol`).
- `Mod+Return` opens a terminal.
- `Mod+D` opens the launcher with Papirus icons.
- `Mod+Z` shows the wallpaper image under the lock screen.
- `Print` copies a screenshot.
- `Mod+1` focuses displayed workspace 1.
- `Mod+Shift+Return` opens the ssh picker.
- An empty audio module means no PulseAudio-protocol server is running, so the audio row or its autospawn is the cause.
- If the bar's text does not match the expected font (for example it falls back to Adwaita Mono), the stylesheet edit did not land.

If the greeter sends you straight back to the login screen, the dinit user service is the first thing to check: `pgrep -u "$USER" dinit`, then `dinitctl --user list`.
