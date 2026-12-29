# Scripts

The scripts that run behind the menu, copied from the working machine with minor cleanup. This is reference
code, not an installer: paths, the `pi` user and the controller's button numbers are
written into the files. Comments and log messages in the `fc` files and in
`attract-run.sh` are in Chinese.

The menu layout that calls most of these scripts is not included (see the
[main README](../README.md#what-this-is-built-on)). Two parts are useful without it, on
any RetroPie machine with Attract-Mode:

- **Automatic game list and covers:** the `fc` files.
- **Suspend points:** `mini-suspend.sh`, `mini-pick.sh` and the two `runcommand` hooks.
  They can be run by hand over SSH.

## Where the files go

| Here | On the Pi |
| --- | --- |
| `configs-all/*` | `/opt/retropie/configs/all/` |
| `attract-run.sh` | `/home/pi/` |
| `examples/*` | See [Examples](#examples) |

Back up first: `runcommand-onstart.sh` and `runcommand-onend.sh` replace any hooks of the
same name that you already have. The scripts must be executable:

```
chmod +x /opt/retropie/configs/all/mini-*.sh /opt/retropie/configs/all/mini-*.py \
         /opt/retropie/configs/all/runcommand-on*.sh /home/pi/attract-run.sh
```

## What each file does

### Games and covers

`attract-run.sh` runs `fc-scan.py` at every boot. A failure is logged and never stops
the machine from starting.

| File | Job |
| --- | --- |
| `fc-scan.py` | Adds new ROMs to the Attract-Mode romlists and removes the lines of deleted ones. `--dry` shows what would change without writing anything |
| `fc_cover.py` | Shrinks images from `covers/` to 400 px, files them in `flyer/`, and draws a placeholder for games without one. Needs `python3-pil` |
| `fc_players.py` | Looks up the player count in `nes-users.tsv`, first by the ROM's CRC32, then by name |
| `fc_demo.py` | Keeps the idle demo's game list in step with the ROM folder |
| `fc_readme.py` | Puts short English and Chinese instructions into the shared folder |

The player count comes from the file name tag first, then `players.txt`, then the
database, and is 1 if none of them knows. `nes-users.tsv` is not included, because the
data comes from [libretro-database](https://github.com/libretro/libretro-database) and is
under CC BY-SA 4.0. Build it with `tools/build_nes_users.py` and put it next to
`fc_players.py`. Without it everything still works, but untagged games show as 1P.

### Suspend points

| File | Job |
| --- | --- |
| `mini-suspend.sh` | Saves, loads, deletes, locks and swaps the four slots, and reports their status and play times |
| `mini-pick.sh` | Chooses the slot for the next launch. 0 means the unsaved point |
| `runcommand-onstart.sh` | Before a game: loads the chosen slot, or deletes the unsaved point and starts fresh |
| `runcommand-onend.sh` | After a game: adds up the play time and keeps the screenshot |
| `mini-abtn.py`, `mini-ahold.py` | Read the A button directly, for hold-to-overwrite |

Example, after leaving a game called `Example Game.nes`:

```
mini-suspend.sh save "Example Game" 1
mini-pick.sh "Example Game" 1
```

The next launch of that game continues from slot 1.

**With these hooks installed, a normal launch deletes the unsaved point.** That is how
the real console behaves, but it is a surprise if you rely on RetroArch's own auto-load.

### Everything else

| File | Job |
| --- | --- |
| `attract-run.sh` | Starts everything, and restarts Attract-Mode if it crashes |
| `mini-demo.sh`, `mini-demo-watch.py` | Runs a game as an idle demo. The player's unsaved point is moved aside and put back afterwards. The menu layout decides when a demo starts, so nothing here starts one by itself |
| `mini-options.sh` | Stores the Options page settings |
| `mini-display.sh`, `mini-display.d/` | Switches between CRT, 4:3 and Pixel Perfect |
| `mini-audio.sh` | Switches between HDMI and the 3.5 mm jack |
| `mini-music.sh` | Plays `music/menu.mp3` from the layout folder in a loop. Without that file it does nothing |
| `mini-sort.sh` | Remembers the sort order |
| `mini-autoshutdown.py` | Saves and shuts down after an hour without input. `--test 30` tries it with 30 seconds and skips the shutdown itself |

## Examples

Parts of the machine's configuration, to compare with your own rather than copy over it.

| File | Belongs to |
| --- | --- |
| `autostart.sh` | `/opt/retropie/configs/all/autostart.sh` |
| `attract-display-and-input.cfg` | Sections of `attract.cfg` |
| `nes-retroarch.cfg` | `/opt/retropie/configs/nes/retroarch.cfg` |
| `Microsoft X-Box 360 pad.cfg` | `/opt/retropie/configs/all/retroarch-joypads/`. This is how an 8BitDo SF30 Pro identifies itself |
| `players.txt`, `mini-demo-games.txt` | `/opt/retropie/configs/all/`. Empty lists with the format explained |
| `samba-roms.conf` | The `[roms]` section of `/etc/samba/smb.conf` |
| `mini-poweroff` | `/lib/systemd/system-shutdown/`. **Retroflag cases only:** it drives GPIO 4 to cut the power |

The shared folder lets anyone on your network add and delete games without a password.
RetroPie also shares its `configs` folder the same way, and that folder holds scripts that
run at boot. Remove the `[configs]` section from `smb.conf` if you do not need it.
