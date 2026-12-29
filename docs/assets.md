# Artwork and sounds

The menu needs the files below. Nintendo's originals are not in this repository and are
not linked from it. The names are listed so that you know what to replace. Everything
goes into the layout folder,
`/opt/retropie/configs/all/attractmode/layouts/FamicomMini/`.

## Sounds: included

The files in `sounds/` were made for this project with `tools/build_sounds.py`. They are
plain square waves, not recordings of the real console. Copy the folder as it is, or use
any sounds you have the right to use.

| File | When it plays |
| --- | --- |
| `sounds/cursor.wav` | Moving |
| `sounds/select.wav` | Opening a page |
| `sounds/back.wav` | Going back |
| `sounds/save.wav` | Saving to a slot |
| `sounds/delete.wav` | Deleting a slot |
| `sounds/denied.wav` | An action that is not possible |
| `sounds/launch.wav` | Starting a game |

## Music: not included

`music/menu.mp3` loops in the menu. Without it the menu is silent and everything else
works. [How to add your own](../README.md#menu-music).

## Artwork: not included

These belong to Nintendo, to other game companies or to davbarc.

If you want the look of the original console, you have to supply these files yourself, and
only if you have the right to use them. Owning the console does not always give you that
right; it depends on where you live. Please do not ask for the files here or post links to
them. You can also draw your own.

| Files | What they show |
| --- | --- |
| `systems/*.png` | Backgrounds |
| `ui/1P.png`, `ui/2P.png`, `ui/2sP.png` | Player badges, 152 x 88 |
| `ui/slot_*.png`, `ui/suspend_plate.png` | Suspend point list |
| `ui/wings*.png`, `ui/wg_*.png`, `ui/cloud.png` | Winged window |
| `ui/icons.png`, `ui/ic/*.png` | Icons and button hints |
| `ui/gamefc.png`, `ui/selectbox*.png` | Game cards and selection frame |
| `idle/*.png` | Idle show |

## What can be generated

These scripts in `tools/` draw art that belongs to this project:

| Script | Output |
| --- | --- |
| `build_options_art.py` | Options page text. Needs Pillow 8 or newer, so run it on a desktop |
| `build_legal_art.py` | Legal Notices text. Also runs on the Pi |
| `build_qr.sh` | The QR code. Needs `qrencode`; change `URL` for your own address |
