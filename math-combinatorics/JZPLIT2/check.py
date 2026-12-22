import sys


def parse_input(path):
    raw = open(path, "r", encoding="utf-8").read()
    tokens = raw.split()
    if len(tokens) < 2:
        raise ValueError("input missing n and m")
    rows = int(tokens[0])
    cols = int(tokens[1])
    cells = []
    for tok in tokens[2:]:
        for ch in tok:
            if ch in "012":
                cells.append(int(ch))
    if len(cells) != rows * cols:
        raise ValueError(f"expected {rows * cols} cells, got {len(cells)}")
    grid = [cells[r * cols : (r + 1) * cols] for r in range(rows)]
    return rows, cols, grid


def verify(rows, cols, grid, raw_output):
    lines = raw_output.splitlines()
    if len(lines) != rows:
        return False, f"expected {rows} lines, got {len(lines)}"
    flips = []
    for r, line in enumerate(lines):
        if len(line) != cols:
            return False, f"row {r} length {len(line)} != {cols}"
        row_flips = []
        for c, ch in enumerate(line):
            if ch not in ("0", "1"):
                return False, f"invalid char {ch!r} at ({r},{c})"
            bit = 1 if ch == "1" else 0
            if grid[r][c] == 2 and bit != 0:
                return False, f"block cell ({r},{c}) has non-zero output"
            row_flips.append(bit)
        flips.append(row_flips)

    row_parity = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        c = 0
        while c < cols:
            if grid[r][c] == 2:
                c += 1
                continue
            start = c
            acc = 0
            while c < cols and grid[r][c] != 2:
                acc ^= flips[r][c]
                c += 1
            for k in range(start, c):
                row_parity[r][k] = acc

    col_parity = [[0] * cols for _ in range(rows)]
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == 2:
                r += 1
                continue
            start = r
            acc = 0
            while r < rows and grid[r][c] != 2:
                acc ^= flips[r][c]
                r += 1
            for k in range(start, r):
                col_parity[k][c] = acc

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                continue
            final_state = grid[r][c] ^ row_parity[r][c] ^ col_parity[r][c] ^ flips[r][c]
            if final_state != 0:
                return False, f"cell ({r},{c}) ended in state {final_state}"
    return True, "ok"


def main():
    if len(sys.argv) != 4:
        print("usage: check.py IN EXPECTED GOT", file=sys.stderr)
        return 2
    rows, cols, grid = parse_input(sys.argv[1])
    raw_output = open(sys.argv[3], "r", encoding="utf-8", errors="replace").read()
    ok, msg = verify(rows, cols, grid, raw_output)
    if not ok:
        print(msg, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
