"""Overlay a labelled pixel grid on a page render, to read crop boxes and overlay coordinates.

usage: python tools/grid.py PAGE.png OUT.png [step=100] [scale=0.5]
Make PAGE.png with: pdftoppm -r 300 -png -f N -l N -singlefile paper.pdf page
"""
import sys

from PIL import Image, ImageDraw


def main(src, dst, step=100, scale=0.5):
    im = Image.open(src).convert('RGB')
    d = ImageDraw.Draw(im)
    for x in range(0, im.width, step):
        d.line([(x, 0), (x, im.height)], fill=(255, 0, 0), width=1)
        d.text((x + 2, 2), str(x), fill=(255, 0, 0))
    for y in range(0, im.height, step):
        d.line([(0, y), (im.width, y)], fill=(0, 0, 255), width=1)
        d.text((2, y + 2), str(y), fill=(0, 0, 255))
    im.resize((int(im.width * scale), int(im.height * scale))).save(dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(int(sys.argv[3]),) if len(sys.argv) > 3 else (),
         *(float(sys.argv[4]),) if len(sys.argv) > 4 else ())
