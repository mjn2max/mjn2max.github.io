#!/usr/bin/env python3
"""Removes hidden information from the images: python3 scripts/clean_images.py

Design apps and cameras save names, accounts, places and dates inside image
files. This takes them out without changing the picture. Color profiles stay.
scripts/check.py uses it to stop an image that still has some.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PNG = b"\x89PNG\r\n\x1a\n"


def clean(data):
    """Returns the image without its hidden information."""
    if data.startswith(PNG):
        out, i = [PNG], len(PNG)
        while i < len(data):
            end = i + 12 + int.from_bytes(data[i:i + 4], "big")
            if data[i + 4:i + 8] not in (b"eXIf", b"iTXt", b"tEXt", b"zTXt", b"tIME"):
                out.append(data[i:end])
            i = end
        return b"".join(out)
    if data.startswith(b"\xff\xd8"):
        out, i = [data[:2]], 2
        while data[i + 1] != 0xDA:  # the picture itself starts here
            end = i + 2 + int.from_bytes(data[i + 2:i + 4], "big")
            if data[i + 1] not in (0xE1, 0xED, 0xFE):  # Exif and XMP, Photoshop, comments
                out.append(data[i:end])
            i = end
        return b"".join(out) + data[i:]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        out, i = [], 12
        while i < len(data):
            size = int.from_bytes(data[i + 4:i + 8], "little")
            end = i + 8 + size + size % 2
            chunk = data[i:end]
            if chunk[:4] == b"VP8X":  # the header says whether Exif and XMP follow
                chunk = chunk[:8] + bytes([chunk[8] & ~0x0C]) + chunk[9:]
            if chunk[:4] not in (b"EXIF", b"XMP "):
                out.append(chunk)
            i = end
        body = b"WEBP" + b"".join(out)
        return b"RIFF" + len(body).to_bytes(4, "little") + body
    return data


def unclean():
    """The source images that have hidden information."""
    files = (f for d in ("content", "assets", "static") for f in sorted((ROOT / d).rglob("*")))
    return [f for f in files if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and clean(f.read_bytes()) != f.read_bytes()]


if __name__ == "__main__":
    for file in unclean():
        file.write_bytes(clean(file.read_bytes()))
        print("cleaned", file.relative_to(ROOT))
