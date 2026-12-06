"""Usage: python3 make_puzzle.py <puzzle_id> out.mp4 [--prev <puzzle_id>]
Renders a 1080x1920 "Can you solve it?" puzzle video from puzzles.json (repo root):
  1. hook (big question)  2. clue image(s) with the question, slow zoom
  3. "comment your answer"  4. optional: yesterday's answer (--prev)  5. game cover CTA
Music: random dark ambient bed from assets/music (never silent)."""
import sys, json, os, subprocess, tempfile, random, glob
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_video import base, ctext, FONTS, COL, W, H, FPS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
F = lambda k, s: ImageFont.truetype(FONTS[k], s)

def wrap(d, text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if d.textbbox((0, 0), t, font=font)[2] <= maxw: line = t
            else: out.append(line); line = w
        out.append(line)
    return "\n".join(out)

def tag(d, y, t, col=(150, 20, 0)):
    tf = F("sans_bold", 30); tg = " ".join(t.upper())
    d.text(((W - d.textbbox((0, 0), tg, font=tf)[2]) / 2, y), tg, font=tf, fill=col)

def text_scene(tg, big, small=None, bigsize=88, font="serif_italic"):
    im = base(); d = ImageDraw.Draw(im)
    bf = F(font, bigsize); bt = wrap(d, big, bf, 900)
    sf = F("sans", 44); st = wrap(d, small, sf, 880) if small else ""
    hb = len(bt.split("\n")) * int(bigsize * 1.25); hs = (len(st.split("\n")) * 55 + 50) if small else 0
    y = (H - (90 + hb + hs)) // 2
    tag(d, y, tg); y += 90
    y = ctext(d, y, bt, bf, COL["white"]) + 50
    if small: ctext(d, y, st, sf, COL["gray"])
    return im

def image_frame(imgs, question, p):
    im = base(); d = ImageDraw.Draw(im)
    qf = F("sans_bold", 50); qt = wrap(d, question, qf, 920)
    y = 170; tag(d, y - 70, "Look closely")
    y = ctext(d, y, qt, qf, COL["white"]) + 40
    avail_h = H - y - 220; n = len(imgs); gap = 30
    s = 1 + .05 * p
    for i, src in enumerate(imgs):
        mh = (avail_h - gap * (n - 1)) / n
        r = min(940 / src.width, mh / src.height) * s
        r = min(r, 980 / src.width)
        c = src.resize((int(src.width * r), int(src.height * r)))
        cx = (W - c.width) // 2; cy = int(y + i * (mh + gap) + (mh - c.height) / 2)
        ImageDraw.Draw(im).rectangle((cx - 10, cy - 10, cx + c.width + 10, cy + c.height + 10), fill=(235, 230, 222))
        im.paste(c, (cx, cy))
    ctext(d, H - 170, "pause the video if you need more time", F("sans", 36), COL["gray"])
    return im

def cover_scene(game):
    G = {"carol": ("cover_carol.jpg", "Midnight Carol", "a printable Christmas mystery"),
         "neon": ("cover_neon.jpg", "The Neon Heist", "a printable detective game"),
         "pip": ("cover_pip.jpg", "Where is Pip the Penguin?", "a printable detective game for kids 4–7")}[game]
    im = base(); d = ImageDraw.Draw(im)
    cov = Image.open(os.path.join(ROOT, "assets", "games", G[0])).convert("RGB")
    ch = 980; cw = int(cov.width * ch / cov.height); cov = cov.resize((cw, ch))
    cx = (W - cw) // 2; cy = 170
    d.rectangle((cx - 12, cy - 12, cx + cw + 12, cy + ch + 12), fill=(120, 0, 0)); im.paste(cov, (cx, cy))
    y = cy + ch + 60
    tag(d, y, "Solve the whole case"); y += 70
    y = ctext(d, y, wrap(d, G[1], F("serif_italic", 76), 960), F("serif_italic", 76), COL["white"]) + 10
    y = ctext(d, y, G[2], F("sans", 40), COL["gray"]) + 30
    ctext(d, y, "LINK IN BIO", F("sans_bold", 56), COL["red"])
    return im

def main():
    pid, out = sys.argv[1], sys.argv[2]
    prev = sys.argv[sys.argv.index("--prev") + 1] if "--prev" in sys.argv else None
    P = {p["id"]: p for p in json.load(open(os.path.join(ROOT, "puzzles.json")))["puzzles"]}
    pz = P[pid]
    imgs = [Image.open(os.path.join(ROOT, "assets", "games", f)).convert("RGB") for f in pz["images"]]
    tmp = tempfile.mkdtemp(); n = 0; black = Image.new("RGB", (W, H)); FD = 8
    def save(im):
        nonlocal n; im.save(f"{tmp}/{n:05d}.jpg", quality=90); n += 1
    def still(im, dur):
        fr = int(dur * FPS)
        for i in range(fr): save(Image.blend(black, im, max(0, min(1, (i + 1) / FD, (fr - i) / FD))))
    # 1 hook – shown from the very first frame (no fade-in), big and readable
    hook = text_scene("Can you solve it?", pz["hook"], bigsize=92)
    for i in range(int(2.8 * FPS)): save(hook if i < 2.8 * FPS - FD else Image.blend(black, hook, (2.8 * FPS - i) / FD))
    # 2 clue
    fr = int(pz.get("look", 8) * FPS)
    for i in range(fr): save(Image.blend(black, image_frame(imgs, pz["question"], i / fr), max(0, min(1, (i + 1) / FD, (fr - i) / FD))))
    # 3 comment
    still(text_scene("Your turn", "Comment your answer", "The answer comes in tomorrow's video. Follow so you don't miss it.", 96), 3.0)
    # 4 yesterday's answer
    if prev:
        q = P[prev]; still(text_scene("Yesterday's answer", q["answer"], "Puzzle: " + q["hook"], 64, "serif"), 5.0)
    # 5 CTA
    still(cover_scene(pz["game"]), 3.8)
    dur = n / FPS
    music = random.choice(sorted(glob.glob(os.path.join(ROOT, "assets", "music", "*.m4a"))))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%05d.jpg", "-i", music,
                    "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=1,afade=t=out:st={max(0, dur - 2):.2f}:d=2",
                    "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "21", "-movflags", "+faststart", out], check=True)
    print(out, f"{dur:.1f}s")

if __name__ == "__main__": main()
