"""Prepare a new inspection index. Trusted local inputs only."""
import argparse
from pathlib import Path
from time import perf_counter

from .catalog import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--silver", type=Path)
    mode.add_argument("--star", type=int, choices=(1000, 10000, 100000))
    args = parser.parse_args()
    start = perf_counter()
    build(args.destination, silver=args.silver, size=args.star)
    print("index seconds", perf_counter() - start, "bytes", args.destination.stat().st_size)


if __name__ == "__main__":
    main()
