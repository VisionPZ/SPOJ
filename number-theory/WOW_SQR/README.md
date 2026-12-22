# WOW_SQR — Wow Square (SPOJ)

https://www.spoj.com/problems/WOW_SQR/

## Problem

Given an integer `n`, pick two positive integers `x` and `y` with `x < y <= n` whose product is a perfect square. Maximize the product `x * y` first, and break ties by maximizing the gap `y - x`.

The first line holds the case count `T`. Each of the next `T` lines holds one integer `n`. For each case, print `x*y` on its own line.

This table lists the input bounds and judge limits.

| Parameter | Value |
| --- | --- |
| Cases `T` | `1 <= T <= 10,000` |
| Bound `n` | `4 <= n <= 10,000,000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `1000 B` |

The limits keep every answer inside signed 32-bit integers.

Input:

```text
6
4
10
15
20
321
1020
```

Output:

```text
1*4
4*9
3*12
8*18
245*320
864*1014
```

## Idea

Think of choosing two adjacent rungs on a scaled ladder of square numbers. Every valid pair writes as `(ka^2, kb^2)` for a square-free `k` (no square divisor above `1`). For any `k`, take `b = floor(sqrt(n/k))` and `a = b - 1`.

A fixed check of `k` from `1` through `7` solves each query in `O(1)` time. Checking every pair `(x, y)` takes `O(n^2)` time, which exceeds the time limit.

## Why It Works

1. **Shared multiplier form.** Write `x = k1 * a^2` and `y = k2 * b^2` with square-free `k1` and `k2`. Their product is a square when `k1 * k2` is a square, which forces `k1 = k2 = k`.
2. **Adjacent rungs win.** For a fixed `k`, `y <= n` caps `b` at `floor(sqrt(n / k))`. Setting `b = floor(sqrt(n / k))` and `a = b - 1` maximizes `k * a * b`, the square root of `x * y`.
3. **Square-free multipliers win.** If `k = d^2 * k0` with `d > 1`, replacing `(k, b)` with `(k0, d * b)` keeps `y <= n`. The new root factor `k0*db*(db-1)` beats `k0*db*d*(b-1)`.
4. **Upper bound `k <= 7`.** Taking `k = 1` sets `s = floor(sqrt(n))` and reaches root factor `s * (s - 1)`. Any competing `k` meets `kb <= n-s(s-1) <= 3s` and `kb^2 > s(s-1)`. Dividing gives `k < 9 * s / (s - 1)`, so `k <= 9` for all `n >= 100`. Removing square-divisible `4`, `8`, and `9` leaves `k` in `{1, 2, 3, 5, 6, 7}`. Direct checks confirm the same bound for `4 <= n < 100`.
5. **Tie-breaker rule.** If `k1 < k2` yield the same root factor `P = k * b * (b - 1)`, then `b1 > b2`. The gap equals `P * (1 / b + 1 / (b - 1))`, which grows as `b` shrinks. Replacing on `>=` while scanning `k` upward picks the largest gap.
6. **Exact integer root.** Double-precision `sqrt` has 53 bits of precision, which covers every integer up to `10,000,000`.

This table defines every term used in the proof and code.

| Symbol | Meaning |
| --- | --- |
| `limit` | Upper bound `n` for the current query |
| `k` | Shared multiplier tested from `1` to `7` |
| `root` | Largest integer `b` with `k * b^2 <= limit` |
| `prod` | Square root of `x * y`, equal to `k * root * (root - 1)` |
| `bestX`, `bestY` | Best pair found so far for the current query |
| `flushBytes` | Output buffer flush threshold (`131072` bytes) |

All products and pairs stay below `10^7` and never overflow.

This worked example checks all seven values of `k` for `n = 15`.

| `k` | `root` | `x` | `y` | `prod` | `y - x` | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `1` | `3` | `4` | `9` | `6` | `5` | best |
| `2` | `2` | `2` | `8` | `4` | `6` | skip |
| `3` | `2` | `3` | `12` | `6` | `9` | best (tie broken by gap) |
| `4` | `1` | `0` | `4` | `0` | `4` | skip |
| `5` | `1` | `0` | `5` | `0` | `5` | skip |
| `6` | `1` | `0` | `6` | `0` | `6` | skip |
| `7` | `1` | `0` | `7` | `0` | `7` | skip |

When `k = 3` ties `prod = 6`, the gap rises from `5` to `9` and `3*12` wins.

## Code

Runtime pragmas and output buffer threshold keep the program fast and within the source cap.

```nim
{.push checks: off.}
{.passC: "-O3".}
import math
const flushBytes = 1 shl 17
```

`flushBytes` sets a 128 KiB block threshold. Disabling runtime checks avoids per-index overhead in the scanner loop.

The digit scanner reads one non-negative integer from the input buffer without allocating tokens.

```nim
proc nextInt(buf: string, pos: var int): int =
  while pos < buf.len and (buf[pos] < '0' or buf[pos] > '9'):
    inc pos
  while pos < buf.len and buf[pos] >= '0' and buf[pos] <= '9':
    result = result * 10 + int(buf[pos]) - 48
    inc pos
```

The first loop skips spaces, tabs, blank lines, and carriage returns. The second loop stops cleanly at end of input, and each character is visited once.

The input loader collects stdin into one string before parsing begins.

```nim
var inp, line, ob: string
while readLine(stdin, line):
  inp.add line
  inp.add ' '
var pos = 0
```

Adding a space separates lines across blanks and missing trailing newlines. Total work is linear in input bytes.

The solver loop evaluates `k` from `1` through `7` for each query.

```nim
for i in 1..nextInt(inp, pos):
  let limit = nextInt(inp, pos)
  var bestP, bestX, bestY = 0
  for k in 1..7:
    let root = int(sqrt(float(limit div k)))
    let prod = k * root * (root - 1)
    if prod >= bestP:
      bestP = prod
      bestX = k * (root - 1) * (root - 1)
      bestY = k * root * root
```

Using `>=` breaks equal-product ties toward larger `k`, which yields larger `y - x`. Each query runs exactly seven iterations. Values of `k` with `root < 2` produce `prod = 0`, which cannot replace `bestP >= 2`.

The writer appends each answer to `ob` and flushes in 128 KiB chunks.

```nim
  ob.add $bestX
  ob.add '*'
  ob.add $bestY
  ob.add '\n'
  if ob.len >= flushBytes:
    stdout.write ob
    ob.setLen 0
stdout.write ob
```

Reusing `ob` with `setLen 0` caps memory and removes per-line syscalls. The final write emits the remaining bytes.

## Complexity

This table summarizes time and space cost for each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(bytes)` | `O(bytes)` |
| Parse and solve `T` queries | `O(T)` | `O(1)` |
| Write output buffer | `O(T)` | `O(flushBytes)` |
| Total | `O(bytes + T)` | `O(bytes + flushBytes)` |

Scanning all pairs `(x, y)` costs `O(T * n^2)`, which is far too slow. Checking seven fixed multipliers reduces each query to constant work.
