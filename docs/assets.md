# Files that are not included

The menu needs these files, and this repository does not provide them or link to them.
They belong to Nintendo or to davbarc. The names are listed so that you know what to
replace if you make your own. Everything goes into the layout folder,
`/opt/retropie/configs/all/attractmode/layouts/FamicomMini/`.

## Sounds and music

Any sounds you made or have the right to use will work.

| File | When it plays |
| --- | --- |
| `sounds/cursor.wav` | Moving |
| `sounds/select.wav` | Opening a page |
| `sounds/back.wav` | Going back |
| `sounds/save.wav` | Saving to a slot |
| `sounds/delete.wav` | Deleting a slot |
| `sounds/denied.wav` | An action that is not possible |
| `sounds/launch.wav` | Starting a game |
| `music/menu.mp3` | Looping in the menu |

Very short or very low sounds are hard to hear on the PiStation's small speaker.

## Artwork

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

Three scripts in `tools/` draw art that belongs to this project:

| Script | Output |
| --- | --- |
| `build_options_art.py` | Options page text. Needs Pillow 8 or newer, so run it on a desktop |
| `build_legal_art.py` | Legal Notices text. Also runs on the Pi |
| `build_qr.sh` | The QR code. Needs `qrencode`; change `URL` for your own address |
