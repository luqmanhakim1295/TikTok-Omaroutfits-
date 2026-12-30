"""Short product-feature labels on a finished video (owner, 2026-11-12, after
TikTok Shop's "non-interactive content" violation: the video has to say what
the product does). One label per chosen cut, e.g. "Elastic waist",
"Deep side pockets", centred horizontally, easing in (fade plus a small
upward slide) and fading out.

usage: python3 tools/feature_text.py in.mp4 out.mp4 labels.json [--style S]

Styles (owner, 2026-12-29: "kena tukar text, bagi nampak aesthetic"):
  editorial (default)  white Playfair Display italic with a short hairline
                       under it and a soft shadow, no box
  minimal              spaced Montserrat capitals between two thin rules
  glass                frosted-glass pill (blurred video behind it, thin
                       white outline), Montserrat semibold
  pill                 the old white-bold-on-dark-pill look
  headline             big centred intro title: Playfair italic name, hairline,
                       spaced capitals under it ("Name|Sub")
  boutique             upright Cormorant Garamond like boutique shop videos:
                       "Name|Colour" text gives a two-line title card,
                       other labels read "- Feature"
A label entry can override the style with "style".

labels.json: [{"start": 2.0, "end": 3.5, "text": "Elastic waist", "y": 0.12}, ...]
y (optional, default 0.12) is the top of the text as a fraction of the
height. Keep labels off the product: for trousers use the shirt area at the
top (y about 0.10-0.14); for shirts use the trouser area (y about 0.68-0.72),
above TikTok's caption. Only state what the footage shows (never invent
fabric, sizes or prices). Run it before tools/raya_fx.py and watermark.py.
Fonts (SIL OFL) are in tools/fonts.
"""
import json, os, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
SERIF = os.path.join(FD, "PlayfairDisplay-Italic.ttf")
SANS = os.path.join(FD, "Montserrat.ttf")
GARAMOND = os.path.join(FD, "CormorantGaramond.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FADE, SLIDE, RISE = 0.25, 0.45, 16      # fade s, slide-in s, slide px
PAD = 40                                 # room around text for the shadow


def font(path, size, weight=None):
    if not os.path.exists(path):
        path = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
    f = ImageFont.truetype(path, size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def width(text, f, track=0):
    return sum(f.getlength(c) for c in text) + track * max(len(text) - 1, 0)


def draw_tracked(d, x, y, text, f, fill, track):
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += f.getlength(c) + track


def with_shadow(layer, blur=10, strength=150, dy=4):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * strength // 255)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(layer)
    return out


def editorial(text):
    f = font(SERIF, 72, 500)
    bb = f.getbbox(text)
    w, h = int(f.getlength(text)), bb[3] - bb[1]
    img = Image.new("RGBA", (w + 2 * PAD, h + 46 + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((PAD, PAD - bb[1]), text, font=f, fill=(255, 255, 255, 255))
    cx, ly = img.width // 2, PAD + h + 30
    d.line([(cx - 70, ly), (cx + 70, ly)], fill=(255, 255, 255, 230), width=2)
    return with_shadow(img, 12, 160), None


def minimal(text):
    f = font(SANS, 40, 600)
    t, tr = text.upper(), 10
    bb = f.getbbox("A")
    w, h = int(width(t, f, tr)), bb[3] - bb[1]
    rule, gap = 62, 28
    img = Image.new("RGBA", (w + 2 * (rule + gap) + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = PAD + rule + gap
    draw_tracked(d, x, PAD - bb[1], t, f, (255, 255, 255, 255), tr)
    my = PAD + h // 2
    d.line([(PAD, my), (PAD + rule, my)], fill=(255, 255, 255, 220), width=2)
    d.line([(x + w + gap, my), (x + w + gap + rule, my)], fill=(255, 255, 255, 220), width=2)
    return with_shadow(img, 8, 210), None


def glass(text):
    f = font(SANS, 40, 600)
    tr, px, py = 2, 46, 26
    bb = f.getbbox("Ag")
    w, h = int(width(text, f, tr)), bb[3] - bb[1]
    pw, ph = w + 2 * px, h + 2 * py
    img = Image.new("RGBA", (pw + 2 * PAD, ph + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    box = [PAD, PAD, PAD + pw - 1, PAD + ph - 1]
    d.rounded_rectangle(box, radius=ph // 2, fill=(255, 255, 255, 34), outline=(255, 255, 255, 170), width=2)
    t = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_tracked(ImageDraw.Draw(t), PAD + px, PAD + py - bb[1], text, f, (255, 255, 255, 255), tr)
    img.alpha_composite(with_shadow(t, 6, 120, 2))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=ph // 2, fill=255)
    return img, mask


def pill(text):
    f = font(INTER, 52)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    img = Image.new("RGBA", (tw + 68 + 2 * PAD, th + 36 + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([PAD, PAD, img.width - PAD - 1, img.height - PAD - 1],
                        radius=(th + 36) // 2, fill=(15, 15, 15, 150))
    d.text((PAD + 34 - bb[0], PAD + 18 - bb[1]), text, font=f, fill=(255, 255, 255, 255))
    return img, None


def boutique(text):
    """Upright Cormorant Garamond, no box. "Title|Sub" gives a two-line title
    card (bold name, lighter colour line under it); plain text gives a
    small "- Feature" line."""
    if "|" in text:
        t1, t2 = [x.strip() for x in text.split("|", 1)]
        f1, f2 = font(GARAMOND, 84, 700), font(GARAMOND, 62, 500)
        b1, b2 = f1.getbbox(t1), f2.getbbox(t2)
        w = int(max(f1.getlength(t1), f2.getlength(t2)))
        h1, h2, gap = b1[3] - b1[1], b2[3] - b2[1], 22
        img = Image.new("RGBA", (w + 2 * PAD, h1 + gap + h2 + 2 * PAD), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text(((img.width - f1.getlength(t1)) / 2, PAD - b1[1]), t1, font=f1, fill=(255, 255, 255, 255))
        d.text(((img.width - f2.getlength(t2)) / 2, PAD + h1 + gap - b2[1]), t2, font=f2, fill=(255, 255, 255, 245))
        return with_shadow(img, 10, 150), None
    t = "- " + text
    f = font(GARAMOND, 54, 700)
    bb = f.getbbox(t)
    img = Image.new("RGBA", (int(f.getlength(t)) + 2 * PAD, bb[3] - bb[1] + 2 * PAD), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((PAD, PAD - bb[1]), t, font=f, fill=(255, 255, 255, 255))
    return with_shadow(img, 9, 150), None


def headline(text):
    """Big centred intro title: Playfair italic name, a hairline, and an
    optional spaced-capitals line ("Name|Sub")."""
    t1, t2 = ([x.strip() for x in text.split("|", 1)] + [""])[:2]
    f1, f2 = font(SERIF, 128), font(SANS, 38, 500)
    # long names ("Ironless Premium Slack") would run off the 1080 frame:
    # shrink the name to fit 920 px
    if f1.getlength(t1) > 920:
        f1 = font(SERIF, max(64, int(128 * 920 / f1.getlength(t1))))
    b1 = f1.getbbox(t1)
    t2s = " ".join(t2.upper()) if t2 else ""
    b2 = f2.getbbox(t2s) if t2 else (0, 0, 0, 0)
    w = int(max(f1.getlength(t1), f2.getlength(t2s) if t2 else 0))
    h1, h2, gap = b1[3] - b1[1], b2[3] - b2[1], 34
    img = Image.new("RGBA", (w + 2 * PAD, h1 + 2 * gap + h2 + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text(((img.width - f1.getlength(t1)) / 2, PAD - b1[1]), t1, font=f1, fill=(255, 255, 255, 255))
    ly = PAD + h1 + gap
    d.line([(img.width / 2 - 90, ly), (img.width / 2 + 90, ly)], fill=(255, 255, 255, 220), width=2)
    if t2:
        d.text(((img.width - f2.getlength(t2s)) / 2, ly + gap - b2[1]), t2s, font=f2, fill=(255, 255, 255, 235))
    return with_shadow(img, 12, 170), None


STYLES = {"headline": headline, "editorial": editorial, "minimal": minimal, "glass": glass, "pill": pill, "boutique": boutique}


def main():
    args = sys.argv[1:]
    style = "editorial"
    if "--style" in args:
        i = args.index("--style"); style = args[i + 1]; del args[i:i + 2]
    src, dst, spec = args[0], args[1], json.load(open(args[2]))
    W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src],
                                   capture_output=True, text=True).stdout.strip().split(","))
    T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                             capture_output=True, text=True).stdout.strip())
    tmp = tempfile.mkdtemp(prefix=".ft_", dir=os.path.dirname(os.path.abspath(dst)))
    inputs, chain, last, k = [], [], "0:v", 1
    for n, lab in enumerate(spec):
        img, mask = STYLES[lab.get("style", style)](lab["text"])
        ew, eh = img.width + img.width % 2, img.height + img.height % 2   # even size for yuv420 crops
        if (ew, eh) != img.size:
            pad = Image.new("RGBA", (ew, eh), (0, 0, 0, 0)); pad.paste(img, (0, 0)); img = pad
            if mask is not None:
                pm = Image.new("L", (ew, eh), 0); pm.paste(mask, (0, 0)); mask = pm
        p = os.path.join(tmp, f"l{n}.png"); img.save(p)
        s, e = float(lab["start"]), float(lab["end"]); dur = e - s
        x = (W - img.width) // 2
        y = int(lab.get("y", 0.12) * H) - PAD
        # ease-out slide: offset = RISE*(1-p)^2, p = clip((t-s)/SLIDE, 0, 1)
        ye = f"{y}+{RISE}*pow(1-clip((t-{s:.3f})/{SLIDE},0,1),2)"
        fades = (f"fade=in:st={s:.3f}:d={FADE}:alpha=1,"
                 f"fade=out:st={max(e - FADE, s):.3f}:d={FADE}:alpha=1")
        if mask is not None:   # frosted glass: blurred video behind the pill
            mp = os.path.join(tmp, f"m{n}.png"); mask.save(mp)
            inputs += ["-loop", "1", "-t", f"{T:.3f}", "-i", mp]
            chain.append(f"[{last}]split[b{n}][c{n}]")
            chain.append(f"[c{n}]crop={img.width}:{img.height}:{x}:{max(y, 0)},gblur=sigma=18,eq=brightness=-0.14:saturation=0.85,"
                         f"format=rgba[g{n}];[{k}:v]format=gray,scale={img.width}:{img.height}[gm{n}];"
                         f"[g{n}][gm{n}]alphamerge,{fades}[gb{n}]")
            chain.append(f"[b{n}][gb{n}]overlay={x}:{max(y, 0)}:enable='between(t,{s:.3f},{e:.3f})'"
                         f":shortest=1[q{n}]")
            last, k = f"q{n}", k + 1
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", p]
        chain.append(f"[{k}:v]format=rgba,setpts=PTS+{s:.3f}/TB,{fades}[l{n}]")
        chain.append(f"[{last}][l{n}]overlay=x={x}:y='{ye}':eval=frame:eof_action=pass[v{n}]")
        last, k = f"v{n}", k + 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, *inputs, "-filter_complex", ";".join(chain),
                    "-map", f"[{last}]", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-an", dst], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(len(spec), "labels", style)


if __name__ == "__main__":
    main()
