"""Puts the pictures together. python3 sheet.py <weapon> <out folder>: <weapon>.jpg (three designs side by side) and <weapon>.gif (their attacks).
Names and one-line pitches are in names.json."""
import sys, os, json, glob, io, subprocess
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__)); IN = '/work/out/gear'
def font(n, s):
    b = io.BytesIO(); f = TTFont(f'{HERE}/../../fonts/{n}.woff2'); f.flavor = None; f.save(b); b.seek(0); return ImageFont.truetype(b, s)
BIG, MID, SML = font('bagel-fat-one', 44), font('bagel-fat-one', 34), font('grandstander-700', 21)
INK, CREAM, SEA = '#26352f', '#fffaf0', '#7f9f9b'
def wrap(d, t, f, w):
    L = ['']
    for x in t.split(): L = L + [x] if d.textlength(L[-1] + ' ' + x, f) > w and L[-1] else L[:-1] + [(L[-1] + ' ' + x).strip()]
    return L
def sheet(w, out):
    N = json.load(open(f'{HERE}/names.json'))[w]; ids = [k for k in N if k != 'title']; W, G = 620, 16; H = 130 + 700 + G + 300 + G + 500 + G + 440 + G; S = Image.new('RGB', (len(ids) * (W + G) + G, H + 84), CREAM); d = ImageDraw.Draw(S); d.text((G + 6, 16), N['title'], INK, BIG)
    for i, k in enumerate(ids):
        x, y = G + i * (W + G), 84; n, p = N[k]; r = d.textlength('ABC'[i], MID); d.rounded_rectangle((x, y, x + 54, y + 46), 12, '#de6b55'); d.text((x + 27 - r / 2, y + 2), 'ABC'[i], CREAM, MID); d.text((x + 68, y + 2), n, INK, MID); [d.text((x + 4, y + 54 + j * 25), l, INK, SML) for j, l in enumerate(wrap(d, p, SML, W - 8)[:3])]; y += 130
        def panel(h, c=SEA): return Image.new('RGBA', (W, h), c)
        def fit(q, im, x0, w1, h1, pad=.95): s = min(w1 * pad / im.width, h1 * pad / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); q.alpha_composite(im, (int(x0 + (w1 - im.width) / 2), int((h1 - im.height) / 2)))
        q = panel(700); im = Image.open(f'{IN}/{k}_hero.png'); fit(q, im.crop(im.getbbox()), 0, W, 700, .93); S.paste(q.convert('RGB'), (x, y)); y += 700 + G
        q = panel(300, '#d8cdb4'); [fit(q, Image.open(f'{IN}/{k}_{v}.png'), j * W / 3, W / 3, 300) for j, v in enumerate(('front', 'side', 'back'))]; S.paste(q.convert('RGB'), (x, y)); y += 300 + G
        im = Image.open(f'{IN}/{k}_hold.png').convert('RGB'); s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS); t = max(0, im.height - 500) * 2 // 3; S.paste(im.crop((0, t, W, t + 500)), (x, y)); y += 500 + G
        im = Image.open(f'{IN}/{k}_play.png').convert('RGB'); cx, cy = im.width // 2, im.height // 2 + 60; S.paste(im.crop((cx - W // 2, cy - 220, cx + W // 2, cy + 220)), (x, y))
    S.save(f'{out}/{w}.jpg', quality=88)
def film(w, out, fw=440):
    N = json.load(open(f'{HERE}/names.json'))[w]; ids = [k for k in N if k != 'title']; F = [sorted(glob.glob(f'{IN}/{k}_film/*.jpg')) for k in ids]; n = max(map(len, F)) + 6; t = f'/tmp/film_{w}'; os.makedirs(t, exist_ok=True); [os.remove(f) for f in glob.glob(t + '/*')]
    for i in range(n):
        I = [Image.open(f[min(i, len(f) - 1)]) for f in F]; h = I[0].height * fw // I[0].width; S = Image.new('RGB', (len(I) * (fw + 6) - 6, h), CREAM); d = ImageDraw.Draw(S)
        for j, im in enumerate(I): S.paste(im.resize((fw, h), Image.BILINEAR), (j * (fw + 6), 0)); d.rounded_rectangle((j * (fw + 6) + 8, 8, j * (fw + 6) + 60 + d.textlength(N[ids[j]][0], SML), 42), 10, CREAM); d.text((j * (fw + 6) + 18, 13), 'ABC'[j], '#c14d38', SML); d.text((j * (fw + 6) + 44, 13), N[ids[j]][0], INK, SML)
        S.save(f'{t}/{i:03d}.jpg', quality=95)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '25', '-i', t + '/%03d.jpg', '-vf', 'split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', f'{out}/{w}.gif'], check=True)
if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); sheet(*sys.argv[1:3]); film(*sys.argv[1:3])
