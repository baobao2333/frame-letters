"""Inspect a regular cel grid without rescaling, realigning or rewriting the artwork."""
import argparse
import json
from pathlib import Path
from statistics import median
import sys

try:
    from PIL import Image, ImageChops
except ModuleNotFoundError:
    if __name__ == "__main__":
        sys.exit("Cel inspection requires Pillow. Run: python -m pip install Pillow")
    raise


EDGES = ("left", "top", "right", "bottom")


def coverage(image, green_gap):
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    if green_gap is None:
        if alpha.getextrema() == (255, 255):
            raise ValueError("Opaque image. Supply an alpha mask or set --green-gap for a green screen.")
        return alpha
    if not 1 <= green_gap <= 255:
        raise ValueError("Green gap must be between 1 and 255.")
    red, green, blue, _ = rgba.split()
    excess = ImageChops.subtract(green, ImageChops.lighter(red, blue))
    return ImageChops.darker(alpha, excess.point(lambda x: 0 if x >= green_gap else 255))


def used(mask):
    return sum(mask.histogram()[1:])


def inspect_grid(image, columns, rows, *, gutter=0, green_gap=None, allow=()):
    if min(columns, rows) < 1 or gutter < 0:
        raise ValueError("Use positive grid dimensions and a nonnegative gutter.")
    if min(image.width // columns, image.height // rows) <= 2 * gutter:
        raise ValueError("Grid or gutter leaves no pixels in a cell.")
    alpha = coverage(image, green_gap)
    cells = []
    for row in range(rows):
        for col in range(columns):
            # Round shared boundaries once per coordinate, including fractional cell sizes.
            x0 = round(col * image.width / columns) + gutter
            x1 = round((col + 1) * image.width / columns) - gutter
            y0 = round(row * image.height / rows) + gutter
            y1 = round((row + 1) * image.height / rows) - gutter
            mask = alpha.crop((x0, y0, x1, y1))
            w, h = mask.size
            strips = [(0, 0, 1, h), (0, 0, w, 1), (w - 1, 0, w, h), (0, h - 1, w, h)]
            counts = {side: used(mask.crop(box)) for side, box in zip(EDGES, strips)}
            cells.append(dict(row=row + 1, column=col + 1, box=[x0, y0, x1, y1],
                              bbox=mask.getbbox(), area=used(mask), edges=counts))

    areas = [c["area"] for c in cells if c["area"]]
    typical = median(areas) if areas else 0
    for cell in cells:
        area = cell["area"]
        flags = []
        if not area:
            flags.append("empty")
        elif not typical * 0.35 <= area <= typical * 2.75:
            flags.append("area")
        for side, count in cell["edges"].items():
            if side not in allow and count:
                flags.append(side)
        cell["review"] = flags
    return dict(columns=columns, rows=rows, gutter=gutter, green_gap=green_gap,
                allowed_edges=list(allow), median_area=typical,
                review_count=sum(bool(c["review"]) for c in cells), cells=cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--columns", type=int, required=True)
    parser.add_argument("--rows", type=int, required=True)
    parser.add_argument("--gutter", type=int, default=0, help="Ignore this many pixels inside each edge")
    parser.add_argument("--green-gap", type=int, help="Ignore pixels where G - max(R, B) reaches this value")
    parser.add_argument("--allow-edge", action="append", choices=EDGES, default=[])
    parser.add_argument("-o", "--output", type=Path, help="Save a new JSON file instead of writing to stdout")
    args = parser.parse_args()
    try:
        with Image.open(args.image) as image:
            report = inspect_grid(image, args.columns, args.rows, gutter=args.gutter,
                                  green_gap=args.green_gap, allow=args.allow_edge)
        payload = json.dumps(dict(image=args.image.name, **report), indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as file:
                file.write(payload + "\n")
            print(f"{report['review_count']} cells to review in {args.output}")
        else:
            print(payload)
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
