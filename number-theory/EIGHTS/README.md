# EIGHTS — Triple Fat Ladies (SPOJ)

<https://www.spoj.com/problems/EIGHTS/>

## Problem

Given a rank `k`, find the `k`-th positive integer whose cube ends with the digits `888`.

Input starts with test count `t`, followed by `t` lines each holding one positive integer `k`. Output prints the `k`-th matching integer on its own line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| rank `k` | `1 <= k <= 2 * 10^12` |
| answer bound | `< 2^63` |
| judge limits | 1 s, 1536 MB |

Every fourth-root cycle repeats with exact spacing `250`.

Sample in, sample out:

```
1
1
```

```
192
```

## Idea

Step along a fixed arithmetic ladder starting at `192` with stride `250`, like reading mile markers placed every quarter kilometer.

The algorithm is constant-time 64-bit arithmetic per query. Each test case costs one subtraction, one multiplication, and one addition.

Testing consecutive integers or odd-ending cubes one by one visits up to `5 * 10^14` candidates instead of one formula.

## Why It Works

Two facts prove the arithmetic progression.

1. A cube modulo `1000` depends only on `x mod 1000`, and testing `0..999` yields four roots: `192`, `442`, `692`, and `942`.
2. Those four roots sit evenly spaced by `250` (`442 - 192 = 250`, `692 - 442 = 250`, `942 - 692 = 250`, `1192 - 942 = 250`), so the entire infinite sequence is `192 + 250 * (k - 1)`.

This table names each term in the formula.

| term | meaning |
|---|---|
| `firstMatch` | smallest positive root `192`, whose cube is `7077888` |
| `stepStride` | constant spacing `250` between consecutive roots |
| `rankIndex - 1` | zero-based step count from `192` |

Verify the first four cubes modulo `1000`:

```
k = 1 -> 192^3 =   7,077,888  (ends in 888)
k = 2 -> 442^3 =  86,350,888  (ends in 888)
k = 3 -> 692^3 = 331,373,888  (ends in 888)
k = 4 -> 942^3 = 835,896,888  (ends in 888)
```

For `k = 2 * 10^12`, the result reaches `5 * 10^14 - 58`, which overflows 32-bit integers and requires 64-bit `int64`.

## Code

**Constants.** Using `int64` literals keeps all intermediate arithmetic in 64 bits.

```nim
const firstDigitValue = 48
const firstMatch = 192'i64
const stepStride = 250'i64
const flushBlockBytes = 1 shl 17
```

Typing `192'i64` and `250'i64` prevents 32-bit overflow when `rankIndex` exceeds `8.5 * 10^6`.

**Scanner and driver.** A 64-bit hand scanner walks the input buffer and writes buffered lines.

```nim
var scanPos = 0
let caseCount = int(nextInt64(inputData, scanPos))
var outputBuffer = ""
for _ in 1 .. caseCount:
  let rankIndex = nextInt64(inputData, scanPos)
  let answer = firstMatch + (rankIndex - 1'i64) * stepStride
  outputBuffer.add $answer
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Every test case executes in constant time and writes in 128 KiB blocks.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| formula per case | constant 64-bit arithmetic | constant |
| output write | one write per 128 KiB block | 128 KiB |
| total, for `t` cases | `O(t)` plus IO | `O(input bytes)` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(t)` for `t` test cases |
| space | `O(input bytes)` |

Checking candidate cubes one by one costs `O(250 * k)` steps per query and times out for large `k`.
