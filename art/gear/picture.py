"""The store pictures of the picked weapons, from their hero renders. python3 picture.py [slot ...] -> pictures/<slot>.webp"""
import sys, os
from PIL import Image, ImageOps
from pack import PICKS
HERE = os.path.dirname(os.path.abspath(__file__))
for slot in sys.argv[1:] or PICKS:
    im = Image.open(f'/work/out/gear/{PICKS[slot][0]}_hero.png').convert('RGBA'); im = ImageOps.mirror(im.crop(im.getbbox())) # the other pictures lean to the right
    k = 446 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = Image.new('RGBA', (512, 512)); out.paste(im, ((512 - im.width) // 2, (512 - im.height) // 2)); out.save(f'{HERE}/../../pictures/{slot}.webp', quality=88)
