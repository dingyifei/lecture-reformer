#!/usr/bin/env python3
"""Convert PDF lecture slides to markdown with image processing."""

import argparse
import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HASH_SIZE = 32
HAMMING_THRESHOLD = 50
ICON_SIZE = (411, 411)


def phash(img_path: Path) -> str:
    """Compute a perceptual hash for an image."""
    im = Image.open(img_path).convert("L").resize(
        (HASH_SIZE, HASH_SIZE), Image.LANCZOS
    )
    pixels = list(im.getdata())
    avg = sum(pixels) / len(pixels)
    return "".join("1" if p > avg else "0" for p in pixels)


def hamming(a: str, b: str) -> int:
    """Compute the Hamming distance between two hash strings."""
    return sum(c1 != c2 for c1, c2 in zip(a, b))


def convert_pdf(pdf_path: Path, md_file: Path) -> None:
    """Run pdfmd to convert a PDF to markdown."""
    subprocess.run(
        [
            "pdfmd",
            str(pdf_path),
            "-o",
            str(md_file),
            "--export-images",
            "--page-breaks",
            "hidden",
            "--no-progress",
        ],
        check=True,
    )


def rename_assets(folder: Path, basename: str) -> None:
    """Rename _assets folder to images and update markdown references."""
    assets_dir = folder / f"{basename}_assets"
    images_dir = folder / "images"
    md_file = folder / f"{basename}.md"

    if not assets_dir.is_dir():
        return

    if images_dir.exists():
        shutil.rmtree(images_dir)
    assets_dir.rename(images_dir)

    text = md_file.read_text()
    text = text.replace(f"{basename}_assets/", "images/")
    md_file.write_text(text)


def remove_icons_and_annotate(md_file: Path) -> int:
    """Remove 411x411 speaker icons and annotate remaining images with resolution.

    Returns the number of icons removed.
    """
    md_dir = md_file.parent
    text = md_file.read_text()
    lines = text.splitlines(keepends=True)

    # First pass: find speaker icon images (411x411)
    icons: set[str] = set()
    for line in lines:
        m = re.search(r"!\[.*?\]\((images/[^)]+)\)", line)
        if m:
            img_path = md_dir / m.group(1)
            if img_path.is_file():
                im = Image.open(img_path)
                if im.width == ICON_SIZE[0] and im.height == ICON_SIZE[1]:
                    icons.add(m.group(1))
                    img_path.unlink()

    # Second pass: strip icon references and annotate remaining images
    out: list[str] = []
    for line in lines:
        m = re.search(r"!\[.*?\]\((images/[^)]+)\)", line)
        if m and m.group(1) in icons:
            continue
        out.append(line)
        if m and m.group(1) not in icons:
            img_path = md_dir / m.group(1)
            if img_path.is_file():
                try:
                    im = Image.open(img_path)
                    out.append(f"<!-- {im.width}x{im.height} -->\n")
                except Exception:
                    pass

    md_file.write_text("".join(out))

    if icons:
        print(f"  Removed {len(icons)} speaker icon(s)")
    return len(icons)


def deduplicate_images(md_file: Path) -> int:
    """Deduplicate perceptually identical images using phash.

    Returns the number of duplicates removed.
    """
    md_dir = md_file.parent
    text = md_file.read_text()
    lines = text.splitlines(keepends=True)

    # Collect image references: (line_idx, rel_path, page_num, abs_path)
    refs: list[tuple[int, str, int, Path]] = []
    for i, line in enumerate(lines):
        m = re.search(r"!\[p(\d+)-\d+\]\((images/[^)]+)\)", line)
        if m:
            page = int(m.group(1))
            rel = m.group(2)
            img_path = md_dir / rel
            if img_path.is_file():
                refs.append((i, rel, page, img_path))

    # Compute hashes and pixel counts
    hashed: list[tuple[int, str, int, Path, str, int]] = []
    for line_idx, rel, page, img_path in refs:
        h = phash(img_path)
        im = Image.open(img_path)
        pixels = im.width * im.height
        hashed.append((line_idx, rel, page, img_path, h, pixels))

    # Group duplicates
    assigned: set[int] = set()
    groups: list[list[int]] = []

    for i in range(len(hashed)):
        if i in assigned:
            continue
        group = [i]
        assigned.add(i)
        for j in range(i + 1, len(hashed)):
            if j in assigned:
                continue
            if hamming(hashed[i][4], hashed[j][4]) <= HAMMING_THRESHOLD:
                group.append(j)
                assigned.add(j)
        if len(group) > 1:
            groups.append(group)

    # Map duplicates to canonical (largest pixel count)
    canonical_map: dict[int, tuple[str, int]] = {}
    deduped = 0
    for group in groups:
        best = max(group, key=lambda idx: hashed[idx][5])
        best_rel = hashed[best][1]
        best_page = hashed[best][2]
        for idx in group:
            if idx == best:
                continue
            canonical_map[hashed[idx][0]] = (best_rel, best_page)
            dup_path = hashed[idx][3]
            if dup_path.is_file():
                dup_path.unlink()
                deduped += 1

    # Rewrite markdown
    out: list[str] = []
    skip_next_resolution = False
    prev_line_idx = -1

    for i, line in enumerate(lines):
        if skip_next_resolution:
            skip_next_resolution = False
            if line.strip().startswith("<!--") and line.strip().endswith("-->"):
                info = canonical_map.get(prev_line_idx)
                if info:
                    out.append(f"<!-- duplicate of image from page {info[1]} -->\n")
                    continue
            out.append(line)
            continue

        if i in canonical_map:
            best_rel, best_page = canonical_map[i]
            new_line = re.sub(r"\(images/[^)]+\)", f"({best_rel})", line)
            out.append(new_line)
            skip_next_resolution = True
            prev_line_idx = i
        else:
            out.append(line)

    md_file.write_text("".join(out))

    if deduped:
        print(f"  Deduped {deduped} image(s)")
    return deduped


def process_one_pdf(pdf_path: Path, output_dir: Path) -> None:
    """Process a single PDF through the full pipeline."""
    basename = pdf_path.stem
    outdir = output_dir / basename
    md_file = outdir / f"{basename}.md"

    print(f"Converting: {basename}")
    outdir.mkdir(parents=True, exist_ok=True)

    convert_pdf(pdf_path, md_file)
    rename_assets(outdir, basename)
    remove_icons_and_annotate(md_file)
    deduplicate_images(md_file)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert PDF lecture slides to markdown with image processing."
    )
    parser.add_argument("input_dir", type=Path, help="Directory containing PDF files")
    parser.add_argument(
        "output_dir", type=Path, help="Output directory for markdown files"
    )
    args = parser.parse_args()

    input_dir: Path = args.input_dir.resolve()
    output_dir: Path = args.output_dir.resolve()

    if not input_dir.is_dir():
        parser.error(f"Input directory does not exist: {input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(input_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDF files found in {input_dir}")
        return

    for pdf in pdfs:
        process_one_pdf(pdf, output_dir)

    converted = sum(1 for d in output_dir.iterdir() if d.is_dir())
    print(f"Done. Converted {converted} PDFs.")


if __name__ == "__main__":
    main()
