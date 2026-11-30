#!/usr/bin/env python3
"""Tests for check_pointers.py: python3 skills/code-reading-map/scripts/test_check_pointers.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_pointers.py")

FILES = {
    "orders/views.py": "class OrderViewSet:\n    def list(self):\n        pass\n\n    def create(self):\n        return place_order()\n",
    "orders/services.py": "\n" * 9 + "def place_order():\n    return Order().save()\n",
    "orders/gateway.py": "def get_gateway():\n    return GATEWAYS[os.environ['PAYMENT_BACKEND']]\n",
    "tests/test_orders.py": "def test_place_order_happy_path():\n    pass\n",
}

MAP = """# Reading map: shop

## Slices

### Slice 1: Create order

**Path**
1. `orders/views.py:5` → `OrderViewSet.create`
2. `orders/services.py:10` → `place_order`
3. ⚠ unverified: `orders/gateway.py:2` → `get_gateway()` picks the class from env

**Tests:** `tests/test_orders.py::test_place_order_happy_path` (read first)

### Slice 2: Broken

**Path**
1. `orders/views.py:2` → `create`
2. `orders/gone.py:3` → `nothing`
3. `orders/views.py:99`
4. `tests/test_orders.py::test_missing`
5. `localhost:5173` is not a pointer, nor is `:31`

## Not traced
- `orders/views.py:1` → `OrderViewSet`
"""


def run(root: Path, *args: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(SCRIPT), str(root / "map.md"), "--root", str(root), *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout


def main() -> int:
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for rel, content in FILES.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(content)
        (root / "map.md").write_text(MAP)

        code, out = run(root, "--slice", "1")
        if code != 0 or "FAIL" in out:
            failures.append(f"slice 1 should pass:\n{out}")
        if "CHECK BY HAND" not in out or "get_gateway" not in out:
            failures.append(f"slice 1 should list its unverified step:\n{out}")
        if "checked 4 pointers" not in out:
            failures.append(f"slice 1 should check 4 pointers:\n{out}")

        expected = [
            "orders/views.py:2 → create: `create` not within ±1 lines (found at 5)",
            "orders/gone.py:3 → nothing: file not found",
            "orders/views.py:99: line out of range",
            "tests/test_orders.py::test_missing: test name not in the file",
        ]
        code, out = run(root, "--slice", "2", "--window", "1")
        if code != 1:
            failures.append(f"slice 2 should fail with exit 1, got {code}")
        for e in expected:
            if e not in out:
                failures.append(f"slice 2 output lacks {e!r}:\n{out}")
        if "localhost" in out or ":31" in out:
            failures.append(f"non-pointers should be skipped:\n{out}")

        code, out = run(root)
        if "checked 9 pointers" not in out:
            failures.append(f"whole map should check 9 pointers (incl. Not traced):\n{out}")

        code, out = run(root, "--slice", "7")
        if code != 2:
            failures.append(f"a missing slice should exit 2, got {code}")

        code, out = run(root, "--files")
        rows = set(out.split("\n")) - {""}
        want = {"1\torders/views.py", "1\torders/services.py", "1\torders/gateway.py",
                "1\ttests/test_orders.py",
                "2\torders/views.py", "2\torders/gone.py", "2\ttests/test_orders.py"}
        if rows != want:
            failures.append(f"--files rows differ: {sorted(rows ^ want)}")

    for f in failures:
        print(f)
    print(f"{'FAILED' if failures else 'all passed'} ({len(failures)} failures)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
