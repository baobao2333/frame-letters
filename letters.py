"""Create correspondence rounds and turn cue sheets into offline screening rooms."""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import sys

BASE = Path(__file__).resolve().parent
TEMPLATES = BASE / "templates"
COLUMNS = ("start", "end", "focus", "question", "experiment", "decision", "b_start", "b_end")
TIME = re.compile(r"(?:([0-9]+):)?([0-9]+):([0-5][0-9])(?:\.([0-9]{1,3}))?")


def new_round(root):
    rounds = root / "rounds"
    if not (root / "brief.md").is_file() or not rounds.is_dir():
        raise ValueError("Not a project. Use init first or point to its root.")
    ids = [int(p.name[1:]) for p in rounds.iterdir() if re.fullmatch(r"r[0-9]+", p.name)]
    dest = rounds / f"r{max(ids, default=0) + 1:03}"
    shutil.copytree(TEMPLATES / "round", dest)
    return dest


def init(root):
    root.mkdir(parents=True, exist_ok=False)
    for name in ("brief.md", "production.md", "release.md"):
        shutil.copyfile(TEMPLATES / name, root / name)
    (root / "rounds").mkdir()
    (root / "media").mkdir()
    (root / ".gitignore").write_text("/media/\n*.mp4\nreview.html\n", encoding="utf-8")
    return new_round(root)


def milliseconds(value):
    match = TIME.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid time {value!r}. Use MM:SS.mmm or HH:MM:SS.mmm.")
    hours, minutes, seconds, fraction = match.groups()
    if hours and int(minutes) >= 60:
        raise ValueError(f"Minutes out of range in {value!r}")
    total = int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds)
    return total * 1000 + int((fraction or "").ljust(3, "0"))


def interval(start, end):
    a, b = milliseconds(start), milliseconds(end)
    if a >= b:
        raise ValueError(f"End must follow start: {start} .. {end}")
    return [a, b]


def read_cues(path):
    cues = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames not in (list(COLUMNS), list(COLUMNS[:6])):
            raise ValueError("Expected header: " + ",".join(COLUMNS) + " (last pair optional)")
        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("Wrong column count. Quote fields containing commas.")
                data = {k: v.strip() for k, v in row.items()}
                if not data["focus"]:
                    raise ValueError("Missing focus")
                a = interval(data["start"], data["end"])
                b = a
                if data.get("b_start") or data.get("b_end"):
                    b = interval(data["b_start"], data["b_end"])
                cues.append({"ranges": [a, b], **{k: data[k] for k in COLUMNS[2:6]}})
            except ValueError as exc:
                raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc
    if not cues:
        raise ValueError("Cue sheet is empty. Add a first interval and focus.")
    return cues


def board(path, cues, output):
    if output.suffix.lower() != ".html":
        raise ValueError("Choose an .html destination.")
    players = [p.name if p.is_file() else None
               for p in (output.parent / "A.mp4", output.parent / "B.mp4")]
    data = {"name": path.resolve().parent.name, "cues": cues, "players": players}
    # Keep even a literal closing script tag inside the JSON data block.
    payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    source = (BASE / "tools" / "review.html.in").read_text(encoding="utf-8")
    html = source.replace("/*PROJECT_DATA*/", payload)
    with output.open("x", encoding="utf-8") as file:
        file.write(html)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("init", "Create a new project"), ("next", "Open a fresh round")):
        commands.add_parser(name, help=help_text).add_argument("directory", type=Path)
    for name, help_text in (("check", "Validate a cue sheet"), ("board", "Build a screening page")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("sheet", type=Path)
        if name == "board":
            command.add_argument("-o", "--output", type=Path, help="New .html file next to your cuts")
    args = parser.parse_args()
    try:
        if args.command in ("init", "next"):
            print((init if args.command == "init" else new_round)(args.directory))
        else:
            cues = read_cues(args.sheet)
            print(f"OK: {len(cues)} cues")
            if args.command == "board":
                print(board(args.sheet, cues, args.output or args.sheet.with_name("review.html")))
    except FileExistsError as exc:
        sys.exit(f"Already exists: {exc.filename}. Choose a new destination.")
    except (ValueError, csv.Error, OSError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
