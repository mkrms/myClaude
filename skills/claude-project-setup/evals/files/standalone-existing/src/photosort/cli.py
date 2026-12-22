import argparse
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(prog="photosort")
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    for photo in args.source.glob("*.jpg"):
        shutil.copy2(photo, args.dest / photo.name)
