# Famicom Mini UI

[中文说明](README.zh-CN.md)

A Nintendo Famicom Mini replica built on a Raspberry Pi 4 in a Retroflag PiStation
case, running RetroPie 4.8 and Attract-Mode 2.7.0.

![The machine with its screen open](docs/images/machine.jpg)

This page is the manual for that machine. If you want to build something similar, read
[Where it runs](#where-it-runs) first, then the [build notes](docs/build-notes.md).

## Why this exists

This is for people who love the NES and Famicom era.

The first electronic thing I ever had was a Famicom-style console in China. My grandmother
bought it for 100 yuan, and she was the one who played it with me. I still remember the
64-in-1 cartridge and Contra. Those games are where my interest in computers and
programming began.

I also love the menu of the NES Classic. I looked for a Raspberry Pi version that had its
idle demo and suspend points too, and could not find one. So I made it: one small machine
that is a console at home and has its own screen on the road.

What I wanted back is simple. Two people sit next to each other, talk, tell each other
what to do, and get through a hard game together. Everything runs on the machine itself,
with no account and no online play. NES games have nothing to buy once you start. Most of
them ask for patience and give you a challenge, and I believe that plain kind of fun is
something modern games cannot replace.

It should also work for people who never open a terminal. You copy a game into a folder,
press RESET and play.

## How I suggest playing

- **With someone next to you.** Two wired controllers, one screen.
- **Without suspend points.** They are here because the NES Classic has them, but loading
  one after every mistake breaks the difficulty the game was built around. An idea for a
  later version is a hardcore mode without them, where RESET simply ends the game, as it
  did back then.
- **With the CRT filter on.** My own machine is set up this way: wired controller, the small
  built-in screen, CRT mode.

Good games for a first evening with two players:

- **Chip 'n Dale Rescue Rangers.** Great music, easy to pick up, and a fair difficulty. Start
  here.
- **Contra.** The classic.
- **Snow Bros.**
- **Battle City.**

Games are not included.

## Ports

| Front | Back |
| --- | --- |
| ![Two controller ports on the front](docs/images/front-ports.jpg) | ![Power and HDMI on the back](docs/images/rear-ports.jpg) |
| Two USB ports for wired controllers. RESET and POWER are on top, on the left | DC IN for power, HDMI OUT for an external screen |

## Controls

### Game list

| Button | Action |
| --- | --- |
| D-pad left / right | Move between games (hold to scroll faster) |
| D-pad up | Open the top menu |
| D-pad down | Open the Suspend Point List |
| SELECT | Sort the game list |
| START | Start the selected game |

SELECT offers three orders: **Default**, **Title** (A to Z) and **2 Players**
(two-player games first). The choice survives a reboot.

After you leave a game with RESET, a small winged window floats over the game list. It
is the point you just left, and it is not saved yet:

| Button | Action |
| --- | --- |
| A | Go back into that game where you left it |
| B | Discard it |
| D-pad down | On that game: open its list, then press A to save into a slot. On any other game: discard it and open the other game's list |
| START | Start the selected game from the beginning, discarding any unsaved point it has |

### Top menu

Four icons across the top. On every one of these pages, D-pad down returns to the
game list, B goes back and A confirms.

| Page | Contents |
| --- | --- |
| Display | Picture mode: CRT, 4:3 or Pixel Perfect |
| Options | Demo, Auto-Shutdown, Background Music, Sound Effects and Headphone Audio, plus a last row that leaves the menu for EmulationStation |
| Legal Notices | Credits, trademarks and version numbers |
| Manual | The QR code that leads to this page |

With Auto-Shutdown on, the machine saves the running game and shuts itself down after
about an hour without input. The screen and the LED go dark, but the case fan keeps
spinning until you press POWER. This was tested with a shortened timer, not with the
full hour.

### Suspend Point List

Each game has one unsaved point and four numbered slots, as on the real machine.
The hint row at the bottom changes with the slot you are on.

| Button | Action |
| --- | --- |
| D-pad left / right | Move between slots |
| A | Save to an empty slot; hold to overwrite one already in use |
| START | Start the game from the selected slot |
| D-pad down | Lock or unlock a slot. A locked slot cannot be overwritten or deleted |
| SELECT | Enter move and delete mode |
| B | Back |

In move and delete mode, left and right travel across the four slots and a trash
can in the fifth position. A on another slot swaps the two; A on the trash can
deletes.

Restoring a suspend point overwrites the game's own save data.

### In a game

| Button | Action |
| --- | --- |
| RESET (on the case) | Return to the menu, leaving an unsaved suspend point |
| POWER (on the case) | Shut the machine down |
| SELECT + START | Open RetroArch's Quick Menu |

Press RESET before POWER. Whether POWER alone keeps your place in a running game has
not been tested.

RESET behaves differently in the menu: there it restarts the whole machine.

## Adding games

The machine shares a folder over your home network. Everything below is done from a file
manager on a computer in the same network, with no terminal involved.

Open the folder first:

- **Linux and macOS:** `smb://retropie.local/roms`
- **Windows:** `\\RETROPIE\roms` in the address bar of File Explorer (not tested yet)

If the name is not found, use the machine's IP address instead, for example
`smb://192.168.0.50/roms`. Your router's list of devices shows it.

- **Add a game.** Copy a `.nes` file into the shared folder, then press RESET. The
  new card appears in the list.
- **Add cover art.** Put an image (png, jpg, bmp or webp, any size) into `covers/`
  and name it after the ROM file without its extension. `Contra.webp` also matches
  `Contra (Japan).nes`. The machine resizes it, files it away and moves your
  original into `covers/done/`. A game with no cover gets a plain placeholder.
- **Remove a game.** Delete the `.nes` file and press RESET. Its cover art and its
  suspend points are kept on purpose, so putting the file back restores everything.
- **Rename a game.** A renamed file counts as a new game: its old suspend points no
  longer match it, and its cover art has to be added again. Renaming it back
  restores both.
- **Set the player count.** Add `(1P)`, `(2P)` or `(2sP)` to the file name. `2sP`
  is the orange badge for games two people can play at the same time and `2P` is
  the grey badge for taking turns. Without a tag the machine looks the game up in a
  database, and that lookup cannot tell those two apart.

## Menu music

The menu plays one file in a loop, and it does not come with one. To add your own mp3, name
it `menu.mp3` and send it from a computer. This needs a terminal, and SSH switched on in the
machine's RetroPie settings:

```
ssh pi@retropie.local mkdir -p /opt/retropie/configs/all/attractmode/layouts/FamicomMini/music
scp menu.mp3 pi@retropie.local:/opt/retropie/configs/all/attractmode/layouts/FamicomMini/music/
```

Then turn on **Background Music** in Options.

## Idle demo

After a minute without input the machine plays a short pixel show and then starts a
random game in demo mode. Any button brings the menu back. It can be switched off
in Options.

## Sound on an external screen

Plugging a monitor or TV into the PiStation's HDMI port switches off the built-in screen
and its speaker. The LCD board does this by itself and the Pi cannot override it. If the
external screen has no speakers, plug headphones into the 3.5 mm jack and turn on
**Headphone Audio** in Options.

## Where it runs

| Setup | What to expect |
| --- | --- |
| Pi 4 in a Retroflag PiStation with its LCD, RetroPie 4.8 | Everything on this page. It was built for this setup and has not been tested on any other |
| Pi 4 in another case, RetroPie 4.8 | Should mostly work, untested. Without a RESET button you need to assign another way out of a game |
| Linux PC with Attract-Mode | Needs porting: the scripts assume RetroPie's folders and launch hooks, and this controller's button numbers |
| RetroArch alone | Not possible. The menu runs in Attract-Mode, outside RetroArch |

The Retroflag case is not what makes this work. It provides the screen, the RESET and POWER
buttons and the power cut at shutdown. In another case, let SELECT + START close the game
instead of RESET: in the controller file from `scripts/examples/`, set
`input_exit_emulator_btn` to `"9"` and `input_menu_toggle_btn` to `"nul"`. Leave out
`mini-poweroff`.

There is no installer and no SD card image. The menu needs davbarc's layout and
Nintendo's artwork, and neither can be redistributed here. That includes the idle show, the
Options page and the winged window, which are all part of the menu. See
[how far you can get today](docs/build-notes.md#how-far-you-can-get-today).

## What this is built on

The interface is a heavily modified version of **davbarc's Famicom Mini / NES Mini
layout** for Attract-Mode, released on the Attract-Mode forum in March 2017. That
forum is offline at the time of writing. The layout came without a license, so neither
it nor the modified version is included.

Attract-Mode, RetroPie, RetroArch, FCEUmm and Nestopia are free software released
under the GNU General Public License, and their source is available from the
original projects.

The menu artwork and music come from the Nintendo Entertainment System: NES Classic
Edition and remain the property of Nintendo. They are not part of this repository.
Nintendo, Family Computer, Famicom and Nintendo Entertainment System are trademarks
of Nintendo. Games remain the property of their respective owners.

This is a personal, non-commercial project. It is not affiliated with or endorsed
by Nintendo.

## In this repository

| Folder | Contents |
| --- | --- |
| [scripts/](scripts/README.md) | The scripts behind the menu: automatic game list, suspend points, idle demo, display and audio switches |
| [docs/build-notes.md](docs/build-notes.md) | What it took to build this, and the problems along the way |
| [docs/assets.md](docs/assets.md) | Which artwork and sounds the menu needs, and which are not included |
| `sounds/` | Menu sounds made for this project |
| `tools/` | Scripts that make the sounds, the player-count table, the Options and Legal pages and the QR code |

The MIT license covers what was written for this project. The Open Sans font in
`tools/fonts/` is under the SIL Open Font License, included next to it.

## How it was made

This project was developed jointly with Claude, an AI model made by Anthropic. I came up
with the design, tested every change on the real machine and tracked down the bugs with it.
Claude wrote the code added on top of davbarc's layout, the scripts and most of this
documentation. A second pair of eyes on any of it is welcome.

## Status and known issues

This is an early version. It works on the machine it was built for, but expect bugs.

- Whether POWER keeps your place in a running game has not been tested. Press RESET first.
- Auto-Shutdown has only been tested with a shortened timer.
- Thin black lines used to flicker in CRT mode. They have not come back since a change to
  the core options on 29 December 2026, and this is still being watched.
- During the idle demo, the selection frame sometimes sits between two games. It corrects
  itself when the menu comes back.

The scripts are the ones running on the machine, with minor cleanup.

## Contributing

Help is welcome, including from people who do not write code.

- **Found a bug?** Open an issue. Say which Pi, case and RetroPie version you use, what you
  did, and what happened.
- **Tried it on other hardware?** Open an issue even if it failed. Nothing beyond the setup
  above has been tested.
- **Fixed or improved something?** Send a pull request. Small ones that change one thing are
  the easiest to check.

Please do not post ROMs, Nintendo's artwork, sounds or music, or links to them. This is
looked after in spare time, so answers may take a while.
