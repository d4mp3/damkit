#!/usr/bin/env python3
"""Check the code pointers in a reading map against the repo.

Prints only what needs attention: pointers whose file, line or name doesn't match the code, and
the steps marked unverified. A slice that passes costs one summary line of context.

    check_pointers.py <map.md | -> [--slice N] [--root DIR] [--window W]
    check_pointers.py <map.md> --files        # "<slice>\t<path>" for every file a slice points to

Pointer forms, as the map template writes them:
    `path:line` → `name`     the name must occur within ±W lines of `line`
    `path:line` / `path:a-b`  the file must exist and have that line
    `path::test_name`         the file must exist and contain the test name
"""
import argparse
import re
import sys
from pathlib import Path

STEP = re.compile(
    r"`(?P<path>[^`\s:]+):(?P<line>\d+)(?:-(?P<end>\d+))?`(?:\s*→\s*`(?P<name>[^`]+)`)?"
)
TEST_ID = re.compile(r"`(?P<path>[^`\s:]+)::(?P<rest>[\w:\[\]., -]+)`")
HEADING = re.compile(r"^(#{1,3})\s")
SLICE_HEADING = re.compile(r"^###\s+Slice\s+(\d+)\b")
IDENT = re.compile(r"[A-Za-z_]\w*")


def looks_like_path(path: str) -> bool:
    return "/" in path or re.search(r"\.\w+$", path) is not None


def slices(text: str) -> dict[str, str]:
    """Map slice number -> its section text."""
    out, current, buf = {}, None, []
    for line in text.splitlines():
        m = SLICE_HEADING.match(line)
        if m or (current and HEADING.match(line)):
            if current:
                out[current] = "\n".join(buf)
            current, buf = (m.group(1), [line]) if m else (None, [])
            continue
        if current:
            buf.append(line)
    if current:
        out[current] = "\n".join(buf)
    return out


class Checker:
    def __init__(self, root: Path, window: int):
        self.root, self.window = root, window
        self.cache: dict[str, list[str] | None] = {}
        self.checked, self.failures, self.unverified = 0, [], []

    def lines(self, path: str) -> list[str] | None:
        if path not in self.cache:
            f = self.root / path
            self.cache[path] = f.read_text(errors="replace").splitlines() if f.is_file() else None
        return self.cache[path]

    def fail(self, pointer: str, why: str) -> None:
        self.failures.append(f"FAIL {pointer}: {why}")

    def check_step(self, m: re.Match) -> None:
        path, name = m.group("path"), m.group("name")
        if not looks_like_path(path) or path.startswith("http"):
            return
        self.checked += 1
        line = int(m.group("line"))
        end = int(m.group("end") or line)
        pointer = f"{path}:{m.group('line')}" + (f"-{m.group('end')}" if m.group("end") else "")
        pointer += f" → {name}" if name else ""
        src = self.lines(path)
        if src is None:
            return self.fail(pointer, "file not found")
        if line < 1 or end > len(src):
            return self.fail(pointer, f"line out of range (file has {len(src)} lines)")
        if not name:
            return
        idents = IDENT.findall(name)
        if not idents:
            return
        word = re.compile(rf"\b{re.escape(idents[-1])}\b")
        lo, hi = max(1, line - self.window), min(len(src), end + self.window)
        if any(word.search(src[i - 1]) for i in range(lo, hi + 1)):
            return
        found = [i for i, text in enumerate(src, 1) if word.search(text)]
        hint = f"found at {', '.join(map(str, found[:5]))}" if found else "not in the file"
        self.fail(pointer, f"`{idents[-1]}` not within ±{self.window} lines ({hint})")

    def check_test(self, m: re.Match) -> None:
        path = m.group("path")
        name = re.sub(r"\[.*\]$", "", m.group("rest").split("::")[-1]).strip()
        self.checked += 1
        src = self.lines(path)
        if src is None:
            return self.fail(f"{path}::{name}", "file not found")
        if not any(re.search(rf"\b{re.escape(name)}\b", text) for text in src):
            self.fail(f"{path}::{name}", "test name not in the file")

    def check(self, text: str) -> None:
        for line in text.splitlines():
            for m in STEP.finditer(line):
                self.check_step(m)
            for m in TEST_ID.finditer(line):
                self.check_test(m)
            if "⚠" in line:
                self.unverified.append(f"CHECK BY HAND {line.strip()[:160]}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Check the code pointers in a reading map against the repo.")
    ap.add_argument("map", help="the map file, or - for stdin")
    ap.add_argument("--slice", help="check only this slice number")
    ap.add_argument("--root", default=".", help="repo root the pointers are relative to")
    ap.add_argument("--window", type=int, default=3, help="lines around a pointer to search")
    ap.add_argument("--files", action="store_true", help="list the files each slice points to")
    args = ap.parse_args(argv)

    text = sys.stdin.read() if args.map == "-" else Path(args.map).read_text()

    if args.files:
        for number, section in slices(text).items():
            paths = {m.group("path") for m in STEP.finditer(section) if looks_like_path(m.group("path"))}
            paths |= {m.group("path") for m in TEST_ID.finditer(section)}
            for path in sorted(paths):
                print(f"{number}\t{path}")
        return 0

    if args.slice:
        found = slices(text)
        if args.slice not in found:
            print(f"no '### Slice {args.slice}' section", file=sys.stderr)
            return 2
        text = found[args.slice]

    checker = Checker(Path(args.root), args.window)
    checker.check(text)
    for line in checker.failures + checker.unverified:
        print(line)
    print(f"checked {checker.checked} pointers: {len(checker.failures)} failed, "
          f"{len(checker.unverified)} unverified steps to check by hand")
    return 1 if checker.failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
