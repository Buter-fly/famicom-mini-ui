# fc_readme.py: 在游戏文件夹里放使用说明(英文 README.txt + 中文 使用说明.txt)
# 每个文件没有才生成, 不会覆盖玩家改过的; 想重新生成就删掉它
import os

MAIN_EN = """Famicom Mini - How to use
=========================

In this folder you only need two things: the .nes game files and the
"covers" folder. Everything else (finished cover images, save points, ...)
is managed by the machine and hidden from you.

Add a game
  Drop a .nes file into this folder, then press RESET on the console
  (or reboot). The game appears in the menu, and its 1P / 2P badge is
  detected automatically.
  Do not leave a space right before ".nes" in the file name (for example
  "Tom and Jerry .nes"): the cover would not show. Spaces inside the name are fine.

Add a cover
  Put a picture (png / jpg / webp / bmp, any size) in the "covers" folder.
  Name it like the game - no need to type ".nes" - then press RESET.
  A picture that can't be matched stays in "covers" untouched:
  rename it and try again.
  Games without a cover get a plain card showing the game's name.

Remove a game
  Delete the .nes file, then press RESET. It disappears from the menu.

Renaming a game (read this first!)
  The machine treats a renamed file as a NEW game:
  - The old suspend points (saves) no longer match, so they look lost.
    Rename it back and they return.
  - The cover has to be added again under the new name.

Player count (optional)
  The machine detects 1 or 2 players from the game itself (a gray 2P badge).
  For the orange "simultaneous 2P" badge, put (2sP) in the file name,
  for example:  Contra (2sP).nes
  (1P) and (2P) work too.
"""

MAIN_ZH = """红白机迷你 使用说明
====================

这个文件夹里, 你只需要碰两样东西: .nes 游戏文件, 和 covers 文件夹。
其余的(封面成品、存档点等)机器会自己管理, 已经替你藏起来了。

加游戏
  把 .nes 文件拖进这个文件夹, 然后按机身 RESET 键(或重启)。
  游戏会自动出现在菜单里, 1P / 2P 角标也会自动识别。
  文件名里 .nes 前面不要留空格(例如 "Tom and Jerry .nes"), 否则封面显示不出来;
  名字中间的空格没关系。

加封面
  把图片(png / jpg / webp / bmp, 大小不限)放进 covers 文件夹。
  图片名要和游戏名一样(不用写 .nes), 然后按 RESET。
  对不上的图片会原样留在 covers 里, 改个名字再试。
  没有封面的游戏会显示一张写着游戏名的占位图。

删游戏
  直接删掉 .nes 文件, 按 RESET, 它就从菜单里消失了。

改名(请先看这条!)
  机器会把改了名字的文件当成一个全新的游戏:
  - 原来的存档点对不上了, 看起来像丢了(把名字改回去, 存档点就回来)
  - 封面要用新名字重新放一次

指定人数(可选)
  机器会按游戏内容自动判断 1 人还是 2 人(灰色 2P 角标)。
  想要橙色的"可同时玩"2P 角标, 在文件名里加 (2sP), 例如:
    Contra (2sP).nes
  也可以写 (1P) 或 (2P)。
"""

COVERS_EN = """Cover pictures
==============

Put cover pictures in this folder, then press RESET on the console.

- Name the picture like the game file; the extension can differ.
  Example: game "Super Mario Bros.nes" -> picture "Super Mario Bros.png".
  Tags in brackets such as (USA) or (Japan) can be left out.
- png / jpg / webp / bmp, any size. Large pictures are shrunk automatically.
- Once processed, the original picture is moved to the "done" folder
  (you can empty "done" at any time).
- A picture that can't be matched to exactly one game stays here:
  rename it and press RESET again.
- Games without a cover show a plain title card until you add a real one.
- The game file name must not have a space right before ".nes"
  (e.g. "Tom and Jerry .nes"), or its cover will not show.
"""

COVERS_ZH = """封面图片
========

把封面图片放进这个文件夹, 然后按机身 RESET 键。

- 图片名要和游戏文件名一样, 扩展名不同没关系。
  例: 游戏是 Super Mario Bros.nes, 图片就叫 Super Mario Bros.png
  括号里的 (USA) (Japan) 之类可以不写。
- 支持 png / jpg / webp / bmp, 大小不限, 会自动缩小。
- 处理完的原图会被移到 done 文件夹(done 里的东西随时可以清空)。
- 对不上某一个游戏的图片会留在这里, 改个名字再按 RESET。
- 没放图的游戏会显示一张只有游戏名的占位封面, 放进真图后会被替换。
- 游戏文件名里 .nes 前面不要留空格(例如 "Tom and Jerry .nes"), 否则封面显示不出来。
"""

FILES = [
    ("", "README.txt", MAIN_EN),
    ("", "使用说明.txt", MAIN_ZH),
    ("covers", "README.txt", COVERS_EN),
    ("covers", "使用说明.txt", COVERS_ZH),
]


def ensure(rom_dir, dry):
    for sub, name, text in FILES:
        d = os.path.join(rom_dir, sub) if sub else rom_dir
        p = os.path.join(d, name)
        if os.path.exists(p):
            continue
        if dry:
            print("[dry] 说明文件: 将生成", os.path.join(sub, name) if sub else name)
            continue
        os.makedirs(d, exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, p)
        print("说明文件: 已生成", os.path.join(sub, name) if sub else name)
