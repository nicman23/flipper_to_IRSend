#!/usr/bin/env python3

import re
import string
from pathlib import Path

SYMBOLS = (
    list(string.ascii_uppercase) +
    [f"{a}{b}" for a in string.ascii_uppercase
                 for b in string.ascii_uppercase]
)


def round5(v):
    return int(round(v / 5.0) * 5)


def compress_raw(timings):
    symbol_map = {}
    next_symbol = 0
    output = []

    for idx, raw in enumerate(timings):
        value = round5(raw)

        mark = (idx % 2) == 0
        prefix = "+" if mark else "-"

        if value not in symbol_map:
            symbol_map[value] = SYMBOLS[next_symbol]
            next_symbol += 1
            output.append(f"{prefix}{value}")
        else:
            sym = symbol_map[value]

            if len(sym) == 1:
                sym = sym.upper() if mark else sym.lower()

            output.append(f"{prefix}{sym}")

    return "".join(output)


def parse_flipper_ir(filename):
    text = Path(filename).read_text(encoding="utf-8")

    blocks = [b.strip() for b in text.split("#") if b.strip()]

    signals = []

    for block in blocks:
        name_match = re.search(r"name:\s*(.+)", block)
        type_match = re.search(r"type:\s*(.+)", block)
        freq_match = re.search(r"frequency:\s*(\d+)", block)

        if not name_match or not freq_match:
            continue

        if type_match and type_match.group(1).strip() != "raw":
            continue

        lines = block.splitlines()

        collecting = False
        data_parts = []

        for line in lines:
            if line.startswith("data:"):
                collecting = True
                data_parts.append(line.split(":", 1)[1].strip())
                continue

            if collecting:
                if ":" in line:
                    break
                data_parts.append(line.strip())

        data = " ".join(data_parts)

        timings = [int(x) for x in re.findall(r"\d+", data)]

        signals.append({
            "name": name_match.group(1).strip(),
            "frequency": int(freq_match.group(1)),
            "timings": timings,
        })

    return signals


def convert_file(filename):
    for sig in parse_flipper_ir(filename):
        encoded = compress_raw(sig["timings"])

        print(f"\n{sig['name']}:")
        print(f"IRSend {sig['frequency']},{encoded}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} remote.ir")
        raise SystemExit(1)

    convert_file(sys.argv[1])
