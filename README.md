# Famicom Mini UI

A Nintendo Famicom Mini replica built on a Raspberry Pi 4 in a Retroflag PiStation
case, running RetroPie 4.8 and Attract-Mode 2.7.0.

This page is the manual for that machine.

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

### Top menu

Four icons across the top. On every one of these pages, D-pad down returns to the
game list, B goes back and A confirms.

| Page | Contents |
| --- | --- |
| Display | Picture mode: CRT, 4:3 or Pixel Perfect |
| Options | Demo, Auto-Shutdown, Background Music, Sound Effects and Headphone Audio, plus a last row that leaves the menu for EmulationStation |
| Legal Notices | Credits, trademarks and version numbers |
| Manual | The QR code that leads to this page |

Auto-Shutdown appears in Options but is not wired to anything yet.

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
| POWER (on the case) | Shut the machine down safely |

## Adding games

The machine shares a folder over the network. Everything below is done from a file
manager, with no terminal involved.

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

## Idle demo

After a minute without input the machine plays a short pixel show and then starts a
random game in demo mode. Any button brings the menu back. It can be switched off
in Options.

## What this is built on

The interface is a heavily modified version of **davbarc's Famicom Mini / NES Mini
layout** for Attract-Mode, released on the Attract-Mode forum in March 2017. That
forum is offline at the time of writing.

Attract-Mode, RetroPie, RetroArch, FCEUmm and Nestopia are free software released
under the GNU General Public License, and their source is available from the
original projects.

The menu artwork and music come from the Nintendo Entertainment System: NES Classic
Edition and remain the property of Nintendo. They are not part of this repository.
Nintendo, Family Computer, Famicom and Nintendo Entertainment System are trademarks
of Nintendo. Games remain the property of their respective owners.

This is a personal, non-commercial project. It is not affiliated with or endorsed
by Nintendo.

## Status

The machine works; this repository is new. The scripts written for it are being
cleaned up and added here. Neither Nintendo's artwork nor davbarc's layout will be
included.
