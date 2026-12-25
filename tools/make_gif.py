"""Assemble docs/tour.gif from the frames written by tools/capture_media.mjs. Optional tool.

Usage: python tools/make_gif.py <frames dir> docs/tour.gif   (needs Pillow)

The frame list and durations come from <frames dir>/frames.json, so the result is
deterministic. One adaptive 255-colour palette is computed from all frames together,
frames are quantized without dithering and the GIF loops forever. The script refuses
to write a GIF that breaks the README limits: 960-1100 px wide, 6-10 s, at most 3 MB.
"""

import io
import json
import sys
from pathlib import Path

from PIL import Image

MAX_BYTES = 3 * 1024 * 1024


def main(frames_dir, target):
    frames_dir, target = Path(frames_dir), Path(target)
    manifest = json.loads((frames_dir / "frames.json").read_text(encoding="utf-8"))
    entries = manifest["frames"]
    images = [Image.open(frames_dir / e["file"]).convert("RGB") for e in entries]
    durations = [int(e["duration_ms"]) for e in entries]
    width, height = images[0].size
    if any(im.size != (width, height) for im in images):
        raise SystemExit("all frames must have the same size")
    if not 960 <= width <= 1100:
        raise SystemExit(f"width {width} px is outside 960-1100 px")
    total = sum(durations)
    if not 6000 <= total <= 10000:
        raise SystemExit(f"duration {total} ms is outside 6-10 s")

    sheet = Image.new("RGB", (width, height * len(images)))
    for k, im in enumerate(images):
        sheet.paste(im, (0, k * height))
    palette = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]

    buffer = io.BytesIO()
    quantized[0].save(
        buffer,
        format="GIF",
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        disposal=1,
    )
    data = buffer.getvalue()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"GIF is {len(data)} bytes, above {MAX_BYTES}")
    target.write_bytes(data)
    print(f"{target}: {len(images)} frames, {width} x {height} px, {total} ms, {len(data)} bytes")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
