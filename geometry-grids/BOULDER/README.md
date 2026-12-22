# BOULDER — Move the boulder (SPOJ)

https://www.spoj.com/problems/BOULDER/

## Problem

Each citizen stands along a fixed line through a boulder and may push, pull, or stay idle with given push and pull strengths. Find the largest possible magnitude of the sum of all chosen force vectors.

Input gives `T` test cases. Each case gives `N`, then `N` lines with four integers: `dx`, `dy`, `F_pull`, and `F_push`. The vector `(dx, dy)` sets the push direction; pulling acts in `(-dx, -dy)`. Vector length does not matter.

Output one decimal number per test case, accurate to 6 digits after the decimal point.

Constraints and judge limits appear below.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 15` |
| Citizens `N` | `1 <= N <= 10^5` |
| Direction components `dx, dy` | `|dx|, |dy| <= 10^9` |
| Forces `F_pull, F_push` | `1 <= F_pull, F_push <= 10^5` |
| Time limit | `5 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output are copied verbatim below.

Input:
```
2
3
1 0 5 3
-3 0 12 6
0 1 4 7
1
13 6 58 24
```

Output:
```
16.5529
58
```

## Idea

Spin a giant half-circle compass around the boulder and let every citizen push or pull into the chosen half.

Fold every direction into the upper half-plane `[0, pi)` by flipping downward vectors and swapping their pull and push forces. Sort the lines by exact `int64` cross product, merge identical directions, and check all `2M` cyclic half-circle windows with double-double prefix and suffix sums. Trying all `3^N` citizen choices directly takes exponential time, while the sweep visits each distinct line twice.

That reduces the problem to one angle sort and one linear scan.

## Why It Works

1. Any optimal sum vector `V` maximizes its length along its own unit direction `w = V / ||V||`.
2. Each citizen contributes `max(w . push, w . pull, 0)`. Because `F_pull >= 1` and `F_push >= 1`, staying idle never beats pushing or pulling when `w` is not perpendicular to the line.
3. No line can be perpendicular to an optimal `V`. If one were, adding or dropping that line changes `||V||^2` by `+||c||^2 > 0`, which contradicts optimality.
4. Thus `w` strictly separates all `2M` opposite rays into two halves. After folding all lines into `[0, pi)`, every valid separation picks a prefix from one side and the matching suffix from the opposite side.
5. For two vectors in `[0, pi)`, `ax * by - ay * bx > 0` orders angles strictly without floating-point calls. Since `|ax|, |ay|, |bx|, |by| <= 10^9`, the cross product stays within `[-2 * 10^18, 2 * 10^18]`, fitting inside signed 64-bit integers.
6. Double-double arithmetic (`hi + lo`, about 31 decimal digits) prevents cancellation when `N = 10^5` forces of `10^5` sum to `10^10`.

The table below lists each term used in the reduction.

| Term | Meaning |
| --- | --- |
| `H` | Upper half-plane where `dirY > 0`, or `dirY == 0` and `dirX > 0` |
| `M` | Count of distinct folded lines in `H` (`M <= N`) |
| `push[k]` | Combined vector `sumPush * unitDir` along line `k` |
| `pull[k]` | Combined vector `-sumPull * unitDir` along line `k` |
| `prefPull[k] + suffPush[k]` | Window taking pulls on `0..k-1` and pushes on `k..M-1` |
| `prefPush[k] + suffPull[k]` | Window taking pushes on `0..k-1` and pulls on `k..M-1` |

The first sample case walks through the sweep below.

- Input citizens: `(1, 0, 5, 3)`, `(-3, 0, 12, 6)`, and `(0, 1, 4, 7)`.
- Fold into `H`: `(1, 0)` keeps `pull=5, push=3`; `(-3, 0)` flips to `(3, 0)` with `pull=6, push=12`; `(0, 1)` keeps `pull=4, push=7`.
- Merge equal lines: line 0 along `(1, 0)` gets `push=(15, 0)` and `pull=(-11, 0)`; line 1 along `(0, 1)` gets `push=(0, 7)` and `pull=(0, -4)`.

All four cyclic windows appear below.

| Window | Vector | Squared Length | Magnitude |
| --- | --- | --- | --- |
| `push0 + push1` | `(15, 7)` | `274` | `16.552945` |
| `pull0 + push1` | `(-11, 7)` | `170` | `13.038405` |
| `pull0 + pull1` | `(-11, -4)` | `137` | `11.704700` |
| `push0 + pull1` | `(15, -4)` | `241` | `15.524175` |

The maximum magnitude is `16.552945`, matching the sample.

Rounding uses half-up scaling by `10^6` into `int64` via `ddToInt64Floor`, keeping integer and fractional digits exact up to `10^10`.

## Code

Each block below comes verbatim from [solution.nim](solution.nim).

Role: exact angle comparison on `[0, pi)` without floating-point math.

```nim
proc angleLess(first, second: Citizen): bool {.inline.} =
  result = (first.dirX * second.dirY - first.dirY * second.dirX) > 0'i64
```

The cross product stays within `2 * 10^18`, avoiding `int64` overflow and `atan2` rounding ties. It runs in `O(1)` time per comparison.

Role: fold each citizen into `H` and skip zero direction vectors.

```nim
    if dirX == 0'i64 and dirY == 0'i64:
      continue
    if dirY < 0'i64 or (dirY == 0'i64 and dirX < 0'i64):
      dirX = -dirX
      dirY = -dirY
      let savedPull = pullForce
      pullForce = pushForce
      pushForce = savedPull
```

Swapping `pullForce` and `pushForce` keeps the push and pull force vectors unchanged in the plane. Zero vectors are skipped so division by zero cannot happen.

Role: merge identical sorted rays and accumulate double-double prefix sums.

```nim
  while scanIdx < citizenCount:
    let repX = citizens[scanIdx].dirX
    let repY = citizens[scanIdx].dirY
    var groupPush = citizens[scanIdx].pushForce
    var groupPull = citizens[scanIdx].pullForce
    inc scanIdx
    while scanIdx < citizenCount and
        repX * citizens[scanIdx].dirY == repY * citizens[scanIdx].dirX:
      groupPush += citizens[scanIdx].pushForce
      groupPull += citizens[scanIdx].pullForce
      inc scanIdx
```

The inner loop runs across identical lines once per citizen, totaling `O(N)` work. Grouping in `int64` before normalizing avoids redundant square roots and preserves exact counts up to `10^10`.

Role: sweep all `2M` cyclic windows using pure prefix and suffix sums.

```nim
  for idx in countdown(lineCount - 1, 0):
    suffPushX = ddAdd(suffPushX, pushX[idx])
    suffPushY = ddAdd(suffPushY, pushY[idx])
    suffPullX = ddAdd(suffPullX, pullX[idx])
    suffPullY = ddAdd(suffPullY, pullY[idx])

    let candAX = ddAdd(prefPullX[idx], suffPushX)
    let candAY = ddAdd(prefPullY[idx], suffPushY)
    let candASq = ddAdd(ddMul(candAX, candAX), ddMul(candAY, candAY))
    if ddGreater(candASq, bestSq):
      bestSq = candASq

    if idx > 0:
      let candBX = ddAdd(prefPushX[idx], suffPullX)
      let candBY = ddAdd(prefPushY[idx], suffPullY)
      let candBSq = ddAdd(ddMul(candBX, candBX), ddMul(candBY, candBY))
      if ddGreater(candBSq, bestSq):
        bestSq = candBSq
```

Comparing squared lengths avoids calling `ddSqrt` inside the loop, calling it once per case instead. Pure additions eliminate subtraction drift across large opposing vectors in `O(M)` time.

Role: read integers in `256 KiB` chunks and flush output in `256 KiB` blocks.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0
```

Chunked `readBuffer` and `writeBuffer` keep I/O bounded at `O(input + output)` bytes with few system calls.

## Complexity

Per test case, the table below lists time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Parse and fold into `H` | `O(N)` | `O(N)` |
| Iterative bottom-up merge sort | `O(N log N)` | `O(N)` |
| Group rays and build prefix sums | `O(N)` | `O(M)` |
| Cyclic half-circle sweep | `O(M)` | `O(1)` |
| Total per test case | `O(N log N)` | `O(N)` |

Total time across `T` cases is `O(T * N log N)` with static `O(max N)` memory and no heap allocation per case. Brute force checks `3^N` combinations per case, which fails far below `N = 10^5`.
