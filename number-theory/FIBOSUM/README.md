# FIBOSUM — Fibonacci Sum (SPOJ)

<https://www.spoj.com/problems/FIBOSUM/>

## Problem

Given non-negative integers `N` and `M`, compute the sum of Fibonacci numbers `F(N) + F(N + 1) + ... + F(M)` modulo `1 000 000 007`.

Input starts with test count `T`, followed by `T` lines each containing `N` and `M`. Output prints one modulo sum per test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `T` | `<= 1000` |
| indices `N`, `M` | `0 <= N <= M <= 10^9` |
| modulus | `1 000 000 007` |
| judge limits | 1 s, 1536 MB |

One identity turns the entire range sum into two fast Fibonacci lookups.

Sample in, sample out:

```
3
0 3
3 5
10 19
```

```
4
10
10857
```

## Idea

Collapse the range sum to the difference of two single Fibonacci terms, like reading the distance between two mileposts instead of pacing every step between them.

The algorithm is fast doubling (computing `(F(2k), F(2k + 1))` directly from `(F(k), F(k + 1))`) in `O(log M)` steps per query. Each test case costs at most 31 doubling rounds.

Summing Fibonacci numbers one term at a time visits up to `10^9` steps per case and times out at `T = 1000`.

## Why It Works

Two facts carry the reduction.

1. The prefix sum `F(0) + F(1) + ... + F(n)` equals `F(n + 2) - 1` (by telescoping `F(i) = F(i + 2) - F(i + 1)`).
2. Subtracting the prefix before `N` cancels `-1`: `(F(M + 2) - 1) - (F(N + 1) - 1) = F(M + 2) - F(N + 1)`.

This table lists the fast-doubling identities used on each bit.

| term | formula |
|---|---|
| `F(2k)` | `F(k) * (2 * F(k + 1) - F(k))` |
| `F(2k + 1)` | `F(k)^2 + F(k + 1)^2` |
| range sum `[N, M]` | `(F(M + 2) - F(N + 1) + modValue) mod modValue` |

Watch the sample `N = 3, M = 5` evaluate with two lookups:

```
F(7) = 13, F(4) = 3 -> 13 - 3 = 10
check F(3) + F(4) + F(5) = 2 + 3 + 5 = 10
```

Adding `modValue` before the final `mod` keeps the result positive when `F(M + 2) mod P < F(N + 1) mod P`.

## Code

**Fast doubling.** Walking `targetIdx` bits from highest set bit down to bit 0 computes `F(targetIdx)` iteratively.

```nim
proc fibMod(targetIdx: int64): int64 =
  if targetIdx <= 0'i64:
    return 0'i64
  var curFib = 0'i64
  var nextFib = 1'i64
  var bitMask = 1'i64 shl 31
  while (targetIdx and bitMask) == 0'i64:
    bitMask = bitMask shr 1
  while bitMask > 0'i64:
    let twiceNextMinusCur = (2'i64 * nextFib - curFib + modValue) mod modValue
    let doubled = (curFib * twiceNextMinusCur) mod modValue
    let doubledNext = (curFib * curFib + nextFib * nextFib) mod modValue
    if (targetIdx and bitMask) == 0'i64:
      curFib = doubled
      nextFib = doubledNext
    else:
      curFib = doubledNext
      nextFib = (doubled + doubledNext) mod modValue
    bitMask = bitMask shr 1
  return curFib
```

Starting `bitMask` at `1 shl 31` covers `M + 2 <= 1 000 000 002 < 2^30`, and `+ modValue` prevents negative remainders in `twiceNextMinusCur`.

**Query loop.** Two calls compute each range sum, and answers flush in 128 KiB blocks.

```nim
var scanPos = 0
let caseCount = int(nextInt64(inputData, scanPos))
var outputBuffer = ""
for _ in 1 .. caseCount:
  let leftIdx = nextInt64(inputData, scanPos)
  let rightIdx = nextInt64(inputData, scanPos)
  let answer = (fibMod(rightIdx + 2'i64) - fibMod(leftIdx + 1'i64) + modValue) mod modValue
  outputBuffer.add $answer
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Passing `leftIdx + 1` avoids subtracting `1` from `0` when `N = 0`.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| each query | two `O(log M)` bit loops, at most 62 steps | constant |
| output write | one write per 128 KiB block | 128 KiB |
| total, for `T` queries | `O(T log M)` | `O(input bytes)` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(T log M)` |
| space | `O(input bytes)` |

Linear iteration costs `O(T * M)` additions and reaches `10^12` steps, while fast doubling uses 3 multiplies per bit instead of 8 in 2x2 matrix squaring.
