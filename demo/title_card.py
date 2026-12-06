"""The opening title card, drawn frame by frame (a terminal has one font size; the name is twice the hook's).
    python3 demo/title_card.py <out.mp4> "<note>" [seconds]
"Never Say It Twice" on a band of the focus-box yellow, centred on the frame; the hook and a grey line under it;
the band and name fade in, then the hook, then the note, all in by 1.4 s, held to 3.0 s. Menlo, the terminal's colours. No logos.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, LENGTH = 1920, 1080, 25, 3.0
BG, BAND, BAND_TEXT, TEXT, GREY = (29, 29, 45), (254, 215, 135), (38, 38, 38), (205, 214, 244), (108, 112, 134)
FONT = "/System/Library/Fonts/Menlo.ttc"
NAME, HOOK_SIZE = "Never Say It Twice", 46
HOOK = ["Say it once. Claude keeps what was agreed,", "why, who said it, and where it applies."]


def mix(colour, alpha, under=BG):
    return tuple(round(u + (c - u) * alpha) for c, u in zip(colour, under))


def fade(t, start, length=0.5):
    return max(0.0, min(1.0, (t - start) / length))


def centred(draw, text, font, y, fill):
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (right - left)) / 2 - left, y), text, font=font, fill=fill)


def frame(t, note):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    name_font = ImageFont.truetype(FONT, HOOK_SIZE * 2, index=1)      # bold, twice the hook
    hook_font = ImageFont.truetype(FONT, HOOK_SIZE, index=1)
    note_font = ImageFont.truetype(FONT, 32, index=0)
    left, top, right, bottom = draw.textbbox((0, 0), NAME, font=name_font)
    band_w, band_h = (right - left) + 140, (bottom - top) + 70
    band_x, band_y = (W - band_w) / 2, 300                              # centred on the frame
    a = fade(t, 0.0, 0.3)
    draw.rectangle([band_x, band_y, band_x + band_w, band_y + band_h], fill=mix(BAND, a))
    draw.text(((W - (right - left)) / 2 - left, band_y + 35 - top), NAME, font=name_font,
              fill=mix(BAND_TEXT, fade(t, 0.1, 0.4), under=mix(BAND, a)))
    for k, line in enumerate(HOOK):
        centred(draw, line, hook_font, 520 + k * 66, mix(TEXT, fade(t, 0.5 + 0.15 * k, 0.4)))
    centred(draw, note, note_font, 700, mix(GREY, fade(t, 1.0, 0.4)))
    return image


def main():
    out, note = Path(sys.argv[1]), sys.argv[2]
    length = float(sys.argv[3]) if len(sys.argv) > 3 else LENGTH  # from the narration (demo/cues/title.json)
    with tempfile.TemporaryDirectory(prefix="nsit-title-") as folder:
        for i in range(round(length * FPS)):
            frame(i / FPS, note).save(Path(folder) / f"f{i:04d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(Path(folder) / "f%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], check=True)


if __name__ == "__main__":
    main()
