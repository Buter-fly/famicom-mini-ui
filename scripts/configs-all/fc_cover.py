# fc_cover.py: 由 fc-scan.py 在开机时调用, 处理游戏封面
# 1) covers/ 里的图片 -> 缩成最长边 400 px 的 JPG -> flyer/<游戏名>.jpg (原图移到 covers/done/)
# 2) 没有封面的游戏 -> 自动生成只有标题的占位封面
# 只处理 covers/ 里的图片和缺封面的游戏, 不动 flyer/ 里已有的封面; 出错只打印, 不阻塞开机
import os, shutil, time

COVER_MAX = 400
COVER_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]


def norm_key(name, title_fn):
    t = title_fn(name)
    return "".join(c for c in t.lower() if c.isalnum())


def find_target(stem, roms, title_fn):
    low = stem.lower()
    for r in roms:
        if r.lower() == low:
            return r, None
    k = norm_key(stem, title_fn)
    if not k:
        return None, "文件名里没有可识别的字"
    hits = [r for r in roms if norm_key(r, title_fn) == k]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, "对得上多个游戏: " + " | ".join(hits)
    return None, "没有对应的游戏"


def make_cover(src, dst):
    from PIL import Image
    im = Image.open(src)
    try:
        if im.format == "JPEG":
            im.draft("RGB", (COVER_MAX * 2, COVER_MAX * 2))
    except Exception:
        pass
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    res = getattr(Image, "LANCZOS", None) or Image.ANTIALIAS
    im.thumbnail((COVER_MAX, COVER_MAX), res)
    tmp = dst + ".tmp"
    im.save(tmp, "JPEG", quality=88)
    os.replace(tmp, dst)
    return im.size


def can_render(s):
    # 占位图字体只有拉丁字母, 中日文会变成方框
    return all(ord(c) < 0x250 or 0x2000 <= ord(c) <= 0x206F for c in s)


def text_w(font, s):
    if hasattr(font, "getlength"):
        return int(font.getlength(s))
    return font.getsize(s)[0]


def text_h(font):
    try:
        a, d = font.getmetrics()
        return a + d
    except Exception:
        return font.getsize("Ag")[1]


def wrap(font, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        while len(w) > 1 and text_w(font, w) > maxw:
            i = len(w)
            while i > 1 and text_w(font, w[:i]) > maxw:
                i -= 1
            if cur:
                lines.append(cur)
                cur = ""
            lines.append(w[:i])
            w = w[i:]
        t = (cur + " " + w).strip()
        if text_w(font, t) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_placeholder(title, dst):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 300, 400
    im = Image.new("RGB", (W, H), (38, 42, 54))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 9, H - 9], outline=(110, 118, 140), width=3)
    fpath = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)

    def font(sz):
        return ImageFont.truetype(fpath, sz) if fpath else ImageFont.load_default()

    text = title.strip() if (title.strip() and can_render(title)) else "NO COVER"
    maxw = W - 56
    size = 44
    while True:
        f = font(size)
        lines = wrap(f, text, maxw)
        lh = text_h(f) + 6
        if (len(lines) * lh <= H - 140 and all(text_w(f, l) <= maxw for l in lines)) or size <= 18 or not fpath:
            break
        size -= 2
    room = max(1, (H - 140) // lh)
    lines = lines[:room]
    y = (H - len(lines) * lh) // 2 - 10
    for l in lines:
        d.text(((W - text_w(f, l)) // 2, y), l, font=f, fill=(235, 238, 245))
        y += lh
    if text != "NO COVER":
        f2 = font(18)
        s = "NO COVER"
        d.text(((W - text_w(f2, s)) // 2, H - 52), s, font=f2, fill=(140, 148, 170))
    tmp = dst + ".tmp"
    im.save(tmp, "JPEG", quality=88)
    os.replace(tmp, dst)


def run(rom_dir, roms, dry, title_fn):
    cdir = os.path.join(rom_dir, "covers")
    fdir = os.path.join(rom_dir, "flyer")
    ddir = os.path.join(cdir, "done")
    try:
        import PIL  # noqa: F401
    except Exception:
        print("封面: 没有 python3-pil, 跳过封面处理 (sudo apt-get install python3-pil)")
        return
    if not dry:
        os.makedirs(ddir, exist_ok=True)
        os.makedirs(fdir, exist_ok=True)
    planned = set()
    if os.path.isdir(cdir):
        for f in sorted(os.listdir(cdir)):
            p = os.path.join(cdir, f)
            stem, ext = os.path.splitext(f)
            if not os.path.isfile(p) or ext.lower() not in COVER_EXT:
                continue
            target, why = find_target(stem, roms, title_fn)
            if not target:
                print("封面: %s 暂不处理 (%s)" % (f, why))
                continue
            dst = os.path.join(fdir, target + ".jpg")
            if dry:
                planned.add(target)
                print("[dry] 封面: %s -> flyer/%s.jpg" % (f, target))
                continue
            try:
                size = make_cover(p, dst)
            except Exception as e:
                print("封面: %s 处理失败: %r" % (f, e))
                continue
            mv = os.path.join(ddir, f)
            if os.path.exists(mv):
                mv = os.path.join(ddir, "%s.%d%s" % (stem, int(time.time()), ext))
            shutil.move(p, mv)
            print("封面: %s -> flyer/%s.jpg (%dx%d)" % (f, target, size[0], size[1]))
    have = set()
    if os.path.isdir(fdir):
        for f in os.listdir(fdir):
            have.add(os.path.splitext(f)[0])
    for r in roms:
        if r in have or r in planned:
            continue
        if dry:
            print("[dry] 占位封面: %s" % r)
            continue
        try:
            make_placeholder(title_fn(r), os.path.join(fdir, r + ".jpg"))
            print("封面: %s 没有封面, 已生成占位图" % r)
        except Exception as e:
            print("封面: %s 占位图失败: %r" % (r, e))
