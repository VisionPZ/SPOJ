# GCJ102A — Elegant Diamond (SPOJ)

https://www.spoj.com/problems/GCJ102A/

## Problem

You receive a diamond of single digits that may lack horizontal or vertical symmetry. Add digits to build the smallest larger diamond that contains the original shape and stays symmetric along both axes.

Input begins with the test case count `T`. Each case gives an integer `k`, followed by `2k - 1` lines holding a diamond of digits `0` through `9`. Line `i` has `k - i` leading spaces and `i` space-separated digits for `i <= k`, and `i - k` leading spaces and `2k - i` digits for `i > k`.

Output one line per case in the form `Case #x: y`, where `x` starts at `1` and `y` is the added digit count.

The constraints and judge limits appear below.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| Diamond size `k` | `1 <= k <= 51` |
| Cell digits | `0` to `9` |
| Time limit | `20 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

A diamond of size `M` always contains `M^2` digits, so the cost equals `M^2 - k^2`.

The sample input and output are copied verbatim below.

Input:
```
4
1
0
2
 1
2 2
 1
2
 1
1 2
 1
3
  1
 6 3
9 5 5
 6 3
  1
```

Output:
```
Case #1: 0
Case #2: 0
Case #3: 5
Case #4: 7
```

## Idea

Treat the original diamond like a sheet of paper and pick one horizontal crease and one vertical crease independently.

Every new center `(centerRow, centerCol)` fixes the minimum enclosing diamond size `M = k + |centerRow - mid| + |centerCol - mid|`. The two mirror checks decouple completely, so we search outward from `mid = k - 1` for the nearest valid row crease and column crease separately. Checking every `(centerRow, centerCol)` pair and every four-corner orbit together takes `O(k^4)` time, while decoupled axis scans take `O(k^3)` time.

Solving each axis on its own turns a two-dimensional search into two fast one-dimensional sweeps.

## Why It Works

1. Place the input digits on a `(2k - 1) x (2k - 1)` grid with center `mid = k - 1`. A cell `(row, col)` holds a digit when `|row - mid| + |col - mid| <= mid` and `row + col` matches the parity of `mid`.
2. To shift the original diamond into a larger diamond centered at `(centerRow, centerCol)`, the farthest original corner sits at Manhattan distance `mid + |centerRow - mid| + |centerCol - mid|`. The smallest enclosing diamond therefore has size `M = k + |centerRow - mid| + |centerCol - mid|`.
3. Parity always stays aligned for every integer center `(centerRow, centerCol)` because `|a|` shares the parity of `a`. Moving the center by one unit shifts both `M - 1` and the placed coordinate sum by one unit.
4. Any two cells `(r1, c1)` and `(r2, c2)` paired by a 180-degree turn around `(centerRow, centerCol)` satisfy `r1 + r2 = 2 * centerRow` and `c1 + c2 = 2 * centerCol`. Writing `a_i = |r_i - mid|` and `b_i = |c_i - mid|`, the sum `(a1 + b2) + (a2 + b1)` equals `(a1 + b1) + (a2 + b2) <= 2 * mid`.
5. Thus at least one bridge cell `(r1, c2)` or `(r2, c1)` stays inside the diamond and shares the digit parity, because `c2 - c1` is even. If both single-axis checks pass, that bridge cell forces `grid[r1][c1] == grid[r2][c2]` automatically.
6. Centers outside `0 .. 2k - 2` never beat the boundary center `0` or `2k - 2`, because boundary centers already produce zero conflicting pairs.

The table below lists each term used in the reduction.

| Term | Meaning |
| --- | --- |
| `mid` | Original center coordinate `k - 1` |
| `bestRowShift` | Smallest `|centerRow - mid|` with valid vertical reflection |
| `bestColShift` | Smallest `|centerCol - mid|` with valid horizontal reflection |
| `expandedSize` | Smallest enclosing size `k + bestRowShift + bestColShift` |
| `enhanceCost` | Added digits `expandedSize^2 - k^2` |

Sample 4 (`k = 3`, `mid = 2`) illustrates the independent axis search.

- Original digit rows are `[1]` at row `0`, `[6, 3]` at row `1`, `[9, 5, 5]` at row `2`, `[6, 3]` at row `3`, and `[1]` at row `4`.
- Valid vertical creases `centerRow` in `0..4` are `[0, 2, 4]`, so the closest is `centerRow = 2` with `bestRowShift = 0`.
- Valid horizontal creases `centerCol` in `0..4` are `[0, 3, 4]`, so the closest is `centerCol = 3` with `bestColShift = 1`.

Combining the two shifts gives the minimum enclosing size and cost below.

| Quantity | Formula | Value |
| --- | --- | --- |
| `expandedSize` | `3 + 0 + 1` | `4` |
| Original digits | `3^2` | `9` |
| Result digits | `4^2` | `16` |
| `enhanceCost` | `16 - 9` | `7` |

The result matches `Case #4: 7` from the sample output.

## Code

Each block below comes verbatim from [solution.nim](solution.nim).

Role: verify one horizontal crease across every row of the diamond.

```nim
proc isHorizontalAxisValid(size, centerCol: int): bool =
  let lastIdx = 2 * size - 2
  for row in 0 .. lastIdx:
    let rowDigits = if row < size: row + 1 else: lastIdx - row + 1
    let firstCol = size - rowDigits
    let lastCol = size + rowDigits - 2
    let mirroredStart = 2 * centerCol - lastCol
    var col = if firstCol > mirroredStart: firstCol else: mirroredStart
    while col < centerCol:
      if diamondGrid[row][col] != diamondGrid[row][2 * centerCol - col]:
        return false
      col += 2
  result = true
```

Starting at `max(firstCol, 2 * centerCol - lastCol)` keeps both `col` and `2 * centerCol - col` inside the active row without bounds branches. Stepping by `2` preserves digit parity and visits each mirror pair once in `O(k^2)` time.

Role: verify one vertical crease across every column of the diamond.

```nim
proc isVerticalAxisValid(size, centerRow: int): bool =
  let lastIdx = 2 * size - 2
  for col in 0 .. lastIdx:
    let colDigits = if col < size: col + 1 else: lastIdx - col + 1
    let firstRow = size - colDigits
    let lastRow = size + colDigits - 2
    let mirroredStart = 2 * centerRow - lastRow
    var row = if firstRow > mirroredStart: firstRow else: mirroredStart
    while row < centerRow:
      if diamondGrid[row][col] != diamondGrid[2 * centerRow - row][col]:
        return false
      row += 2
  result = true
```

Because a diamond is symmetric between rows and columns, the same bound formula prevents out-of-range reads without clearing old cases. Each call runs in `O(k^2)` time and returns on the first mismatch.

Role: load one diamond and find the closest valid row and column creases.

```nim
proc solveCase(size: int): int =
  let lastIdx = 2 * size - 2
  let midIdx = size - 1
  for row in 0 .. lastIdx:
    let rowDigits = if row < size: row + 1 else: lastIdx - row + 1
    let firstCol = size - rowDigits
    for offset in 0 ..< rowDigits:
      diamondGrid[row][firstCol + 2 * offset] = readNextDigit()
  var bestRowShift = midIdx
  for shift in 0 .. midIdx:
    if isVerticalAxisValid(size, midIdx - shift) or
        (shift > 0 and isVerticalAxisValid(size, midIdx + shift)):
      bestRowShift = shift
      break
  var bestColShift = midIdx
  for shift in 0 .. midIdx:
    if isHorizontalAxisValid(size, midIdx - shift) or
        (shift > 0 and isHorizontalAxisValid(size, midIdx + shift)):
      bestColShift = shift
      break
  let expandedSize = size + bestRowShift + bestColShift
  result = expandedSize * expandedSize - size * size
```

Scanning outward from `shift = 0` to `midIdx` stops at the first legal crease on each axis. Reading exactly `rowDigits` digits per row skips spaces, tabs, blank lines, and Windows line endings.

Role: read input in `256 KiB` blocks and skip non-digit separators.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0
```

Buffered `readBuffer` and matching `writeBuffer` flushing avoid per-digit system calls across all `T` cases in `O(input + output)` time.

## Complexity

The table below lists time and space per test case by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read `k^2` digits into `diamondGrid` | `O(k^2)` | `O(k^2)` |
| Search vertical creases (`<= 2k - 1` axes) | `O(k^3)` | `O(1)` |
| Search horizontal creases (`<= 2k - 1` axes) | `O(k^3)` | `O(1)` |
| Compute `expandedSize^2 - k^2` and append | `O(1)` | `O(1)` |
| Total per test case | `O(k^3)` | `O(k^2)` |

Across `T` cases, total time is `O(T * k^3)` with one static `101 x 101` byte grid and no per-case heap allocations. Testing every `(centerRow, centerCol)` pair directly takes `O(T * k^4)` time, which is roughly `k` times slower.
