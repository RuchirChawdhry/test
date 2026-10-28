"""Inspect the PE machine field to prove a packaged executable's native target."""

from __future__ import annotations

import argparse
import struct
from pathlib import Path

MACHINES = {0x8664: "x64", 0xAA64: "arm64"}


def read_machine(path: Path) -> str:
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"PE executable not found: {path}")
    with path.open("rb") as file:
        if file.read(2) != b"MZ":
            raise ValueError("Not a PE executable (MZ signature)")
        file.seek(0x3C)
        offset_bytes = file.read(4)
        if len(offset_bytes) != 4:
            raise ValueError("Truncated PE header")
        offset = struct.unpack("<I", offset_bytes)[0]
        file.seek(offset)
        if file.read(4) != b"PE\0\0":
            raise ValueError("Not a PE executable (PE signature)")
        machine_bytes = file.read(2)
        if len(machine_bytes) != 2:
            raise ValueError("Truncated PE machine field")
        machine = struct.unpack("<H", machine_bytes)[0]
    if machine not in MACHINES:
        raise ValueError(f"Unsupported PE machine code: 0x{machine:04x}")
    return MACHINES[machine]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    parser.add_argument("--expect", required=True, choices=("x64", "arm64"))
    args = parser.parse_args()
    found = read_machine(args.exe)
    if found != args.expect:
        parser.error(f"Expected {args.expect} but PE reports {found}")
    print(f"Native Windows {found} executable verified: {args.exe}")


if __name__ == "__main__":
    main()
