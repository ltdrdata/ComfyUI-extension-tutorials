# make_files.py <dir>: the pictures of the matrix. Each one has a part that tells one decoding from another.
import sys
from pathlib import Path

import numpy as np
from PIL import Image

out = Path(sys.argv[1])


def rgba():
    img = Image.new("RGBA", (64, 64))
    px = img.load()
    for y in range(64):
        for x in range(64):
            if x < 32:
                px[x, y] = (255, 0, 0, 255)
            elif y < 16:
                px[x, y] = (0, 255, 0, 0)
            elif y < 32:
                px[x, y] = (10, 200, 90, 3)
            elif y < 48:
                px[x, y] = (0, 0, 255, 128)
            else:
                px[x, y] = (200, 100, 50, 1)
    return img


def photo(w=96, h=64):
    y, x = np.mgrid[0:h, 0:w]
    return Image.fromarray(np.stack([x * 255 // (w - 1), y * 255 // (h - 1), (x + y) * 255 // (w + h - 2)], -1).astype(np.uint8), "RGB")


rgba().save(out / "m-rgba.png")
rgba().save(out / "m-rgba.webp", lossless=True, exact=True)
rgba().save(out / "m-rgba.tiff")
photo().save(out / "m-photo.png")
photo().save(out / "m-photo.jpg", quality=90)
photo().save(out / "m-photo.webp", quality=90)
photo().save(out / "m-photo.bmp")
exif = Image.Exif()
exif[0x0112] = 6
photo().save(out / "m-exif6.jpg", quality=90, exif=exif)
photo().convert("CMYK").save(out / "m-cmyk.jpg", quality=90)
photo().convert("L").save(out / "m-gray8.png")
la = photo().convert("LA")
la.putalpha(Image.fromarray((np.mgrid[0:64, 0:96][1] * 255 // 95).astype(np.uint8)))
la.save(out / "m-la.png")
Image.fromarray((np.mgrid[0:64, 0:96][1] * 65535 // 95).astype(np.uint16)).save(out / "m-gray16.png")
pal = photo().quantize(16)
pal.save(out / "m-palette.png")
pal.save(out / "m-palette-transparent.png", transparency=0)
photo().convert("1").save(out / "m-1bit.png")
frames = [photo(), photo().transpose(Image.FLIP_LEFT_RIGHT)]
frames[0].save(out / "m-anim.gif", save_all=True, append_images=frames[1:], duration=200, loop=0)
frames[0].save(out / "m-anim.webp", save_all=True, append_images=frames[1:], duration=200, lossless=True)
photo().save(out / "m-photo.avif", quality=90)
rgba().save(out / "m-rgba.avif", quality=100)
photo().save(out / "m-icc-swapped.png", icc_profile=Path("/usr/share/color/icc/colord/SwappedRedAndGreen.icc").read_bytes())
(out / "m-shape.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="48"><rect width="64" height="48" fill="#ff8000"/><circle cx="32" cy="24" r="16" fill="#0040ff"/></svg>')
# 16 bits per channel RGB and RGBA
import struct, zlib
def png16(path, channels):
    w, h = 32, 16
    ct = {3: 2, 4: 6}[channels]
    raw = b""
    for y in range(h):
        raw += b"\0"
        for x in range(w):
            v = [x * 65535 // (w - 1), y * 65535 // (h - 1), 0x1234, 0x8000][:channels]
            raw += struct.pack(f">{channels}H", *v)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 16, ct, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
png16(out / "m-rgb16.png", 3)
png16(out / "m-rgba16.png", 4)
for p in sorted(out.iterdir()):
    try:
        with Image.open(p) as i:
            print(p.name, i.mode, i.size, getattr(i, "n_frames", 1))
    except Exception as e:
        print(p.name, "PIL cannot open:", type(e).__name__)
