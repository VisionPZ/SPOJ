# LWAR — Lethal Warfare (SPOJ)

https://www.spoj.com/problems/LWAR/

## Problem

Given N (up to 30000) and an N-bit binary string that identifies a ship, return its 0-based position in a recursively-defined bombing sequence.

N bits identify 2^N ships numbered 0 to 2^N-1. The bombing follows BombStrat:

1. Bomb the first half of the remaining range in left-to-right order.
2. Bomb the last quarter of the remaining range in reverse order.
3. Repeat BombStrat on the middle quarter.

| Parameter | Value |
|-----------|-------|
| N | ≤ 30000 |
| T (test cases) | ≤ 50 |
| Time | 1 s |
| Memory | 1536 MB |

For N=3 the bombing order is:
```
0 → 1 → 2 → 3 → 7 → 6 → 4 → 5
```

## Idea

The bombing order is a recursive shuffle of the binary range. Instead of simulating the recursion (which would require exponential time), scan the binary string once from left to right, processing the ranges from the outermost level inward.

Each step examines the next pair of most-significant bits. A `0` keeps the ship in the first half and its bomb index matches its own number. A `11` pair means the ship sits in the last quarter, so its bomb index is the bitwise complement of the remaining bits with a leading 1. A `10` pair means the ship is in the middle quarter — skip past it to the recursive subproblem and output the two leading 1s now.

## Why It Works

The recursion splits the N-bit range [0, 2^N) into three parts:

| Part | Ships | Size | Bombs assigned |
|------|-------|------|----------------|
| First half | [0, 2^(N-1)) | 2^(N-1) | 0 .. 2^(N-1)-1 |
| Last quarter | [2^(N-1)+2^(N-2), 2^N) | 2^(N-2) | 2^(N-1) .. 2^(N-1)+2^(N-2)-1 reversed |
| Middle quarter | [2^(N-1), 2^(N-1)+2^(N-2)) | 2^(N-2) | BombStrat recursively |

A ship whose MSB is 0 belongs to the first half — its bomb index equals its own number.

A ship whose top two bits are `11` belongs to the last quarter. Its bomb index within that quarter is distance from the far end: `(2^N - 1 - ship)`, which is the bitwise complement of the remaining N-1 bits. Adding back the `mid` offset sets the leading bit to 1.

A ship whose top two bits are `10` belongs to the middle quarter. The two leading 1s in the output encode `mid + qtr`, and the rest of the output comes from BombStrat applied to the remaining N-2 bits.

Example trace for N=3, ship `110` (ship 6):

```
ship = 110  (N=3)
bits[0..1] = 11 → output 1, complement remaining: 10 → 01
result = 101 = 5   ← bomb index 5
```

Example trace for N=3, ship `101` (ship 5):

```
ship = 101  (N=3)
bits[0..1] = 10 → output 11, skip to subproblem
subproblem N=1, bits[2] = 1
N=1 → output 1
result = 111 = 7   ← bomb index 7
```

## Code

```python
def bomb_index(s):
    n = len(s)
    res = []
    i = 0
    while i + 1 < n:
        if s[i] == '0':
            res.append('0')
            res.append(s[i+1:])
            return ''.join(res)
        if s[i:i+2] == '11':
            res.append('1')
            for j in range(i+1, n):
                res.append('1' if s[j] == '0' else '0')
            return ''.join(res)
        res.append('1')
        res.append('1')
        i += 2
    if i < n:
        res.append(s[i])
    return ''.join(res)
```

The loop peels two bits at a time from the left end of the string. `'0'` means the ship is in the first half and the answer is the ship itself. `'11'` means the last quarter — emit `1` and flip the rest of the bits. `'10'` means the middle quarter — emit `11` and continue on the remaining bits. A trailing unpaired bit (when N is odd) passes through unchanged.

```python
def main():
    data = sys.stdin.buffer.read().decode().split()
    if not data:
        return
    t = int(data[0])
    out_lines = []
    for k in range(1, t + 1):
        case = data[k]
        out_lines.append(bomb_index(case))
    sys.stdout.write('\n'.join(out_lines))
```

Bulk-read the input, split into tokens, process each test case, and write all output in one write call.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Input read | O(total bits) | O(total bits) |
| Per case | O(N) | O(N) output |
| Total | O(T × N) | O(N) per case |

O(T × N) overall. Each character of the input string is visited at most once. No big-integer arithmetic needed — the algorithm works on the string representation directly. The naive recursive simulation would take O(2^N) time, which is impossible for N=30000.