# Build notes

What was learned building this machine, for anyone attempting something similar. All of
it comes from one setup: Raspberry Pi 4, Retroflag PiStation with its LCD, RetroPie 4.8
(Raspbian Buster, 32-bit), Attract-Mode 2.7.0 and RetroArch 1.10.0. Nothing here has been
checked on other hardware.

This is not an installer. See [Where it runs](../README.md#where-it-runs).

## How far you can get today

With a Pi 4, a PiStation with its LCD, and what is in this repository:

| Step | Possible? | Notes |
| --- | --- | --- |
| 1. Play NES games on the machine | Yes | Install the RetroPie 4.8 image for the Pi 4. It has everything needed |
| 2. Make RESET and POWER work | Yes | Retroflag's buttons need a script, see below |
| 3. Start Attract-Mode | Yes | See the next section. It opens with one of its own layouts |
| 4. Add games and covers by copying files | Yes | The `fc` files in `scripts/`, plus `examples/samba-roms.conf` |
| 5. Use suspend points | By command | `mini-suspend.sh` and `mini-pick.sh` over SSH. No screen for them |
| 6. Get the menu in the photo | **No** | It needs davbarc's layout, the changes made to it, and the artwork |
| 7. Idle show, Options, Sort, winged window | **No** | They are part of that menu. `mini-demo.sh` only handles the games the menu starts |

Step 6 changes only if davbarc allows the modified layout to be published. He has been
asked.

### RESET and POWER

This machine uses the Multi Switch script from
[crcerror/retroflag-picase](https://github.com/crcerror/retroflag-picase). In a game, RESET
closes the emulator, so RetroArch saves the unsaved point. In the menu it restarts the
machine. The PiStation is not on that project's list of cases, but the script works here.
It runs as root, so download it and read it before you start it. The SAFE SHUTDOWN switch in
the case must be on.

## Building Attract-Mode on RetroPie 4.8

RetroPie 4.8's own Attract-Mode build script no longer matches current Attract-Mode. These
are the problems and what fixed them:

1. **Package downloads fail.** `raspbian.raspberrypi.org` no longer serves Buster. Point
   `/etc/apt/sources.list` at `legacy.raspbian.org`.
2. **The compiler flags are ignored.** The script passes `EXTRA_CFLAGS`, but the Makefile
   reads `EXTRA_CXXFLAGS`.
3. **SFML is not found.** RetroPie's `sfml-pi` does not generate pkg-config files by
   default. Build and install it by hand, configured with:

   ```
   cmake .. -DSFML_DRM=1 -DSFML_OPENGL_ES=1 -DSFML_INSTALL_PKGCONFIG_FILES=ON
   ```

4. **Linking fails.** `sfml-window.pc` leaves out some libraries. Set its `Libs.private`
   to `-lgbm -ldrm -lEGL`.

Going back to Attract-Mode 2.6.1 does not help: it has no DRM support.

Quit EmulationStation before starting Attract-Mode by hand. Only one program can own the
display, and the second one stops with `Failed to set mode: Permission denied`.

Quit Attract-Mode before editing `attract.cfg`. It writes the file again when it exits and
your changes are lost.

## How suspend points work

There is no emulator patch. Everything is built from RetroArch's automatic save state.

- RetroArch runs with `savestate_auto_save`, `savestate_auto_load` and
  `savestate_thumbnail_enable` set to true. Leaving a game writes `<game>.state.auto` and
  a screenshot.
- **Saving to a slot** copies that file to `<game>.slotN.state`.
- **Loading a slot** copies it back, so RetroArch picks it up by itself at launch.
- **Starting fresh** deletes the automatic state before launch.

RetroPie's `runcommand-onstart.sh` and `runcommand-onend.sh` hooks do the copying. They
receive the system, the core and the full ROM path as `$1`, `$2` and `$3`.

Because of this, games should not also be launched from EmulationStation. It does not
choose a slot first, so the hook treats the launch as a fresh start and deletes the
unsaved point.

## Writing an Attract-Mode layout

Behaviour seen with Attract-Mode 2.7.0 on this machine:

- **Held directions do not repeat.** Holding a direction for almost three seconds produced
  no further signals. Poll `fe.get_input_state()` in a tick callback instead.
- **Handlers run in reverse order.** The last registered signal handler is called first,
  and returning `true` keeps the signal from the others.
- **Equal `zorder` values are not stable.** Changing one object re-sorts them all. Give
  overlapping objects different values.
- **The layout reloads after every game.** The transition you get is `FromGame`, not
  `ToNewList`, so anything set up only in `ToNewList` is missing after a game.
- **`fe.list.name` is the display's name,** not the romlist's.
- **Sorting needs filters.** A layout cannot reorder the list itself.
- **Playing mp3 through Attract-Mode crashed it here.** Menu music uses `mpg123` and
  sound effects use `aplay`, both as separate processes.
- **Large cover images cause stutter.** Shrinking covers to 400 px on the longest side
  fixed it.

## Black lines in CRT mode

Thin black horizontal lines flickered in every game with the CRT filter on. They have not
been seen since vertical overscan cropping was turned off for both NES cores:

```
fceumm_overscan_v = "disabled"
nestopia_overscan_v = "disabled"
```

The likely reason: cropping leaves 224 lines, which do not divide evenly into a 720-line
screen, while the full 240 lines scale exactly three times. The fix is recent and still
being watched. The picture is about 7% narrower, and some games show a few stray pixels at
the top and bottom.

Quit the running game before changing core options, or the change does not reach it.

## Audio

The HDMI port on the back of the PiStation passes through the LCD board. When a screen is
connected there, the board turns off its own display and speaker. `hdmi_drive=2` and
`hdmi_force_edid_audio=1` made no difference.

To switch output to the 3.5 mm jack without root, write a complete block to `~/.asoundrc`:

```
pcm.!default {
    type plug
    slave.pcm "hw:Headphones,0"
}
ctl.!default {
    type hw
    card Headphones
}
```

Setting only `defaults.pcm.card` failed silently: no sound and no error.

## Drawing art on the Pi

Buster ships Pillow 5.4.1. `font.getbbox()` and `draw.text(anchor=...)` need Pillow 8.0,
so use `getsize()` and `getoffset()` instead.
