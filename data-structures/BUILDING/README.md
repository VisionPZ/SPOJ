# BUILDING — Buildings (SPOJ)

<https://www.spoj.com/problems/BUILDING/>

## Problem

A city is a row of M unit-width buildings with heights h_i. An advertisement is a rectangle with its base on the ground, an integer height, and vertical sides on building edges, and it must fit under the skyline. For each building x, count the advertisements that cover x fully or partly.

Input holds M, then M heights. Output holds M integers, one per building.

| Item | Bound |
|---|---|
| Buildings M | 1 to 100000 |
| Heights h_i | 1 to 10000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
4
2 1 4 4
```

The sample output:

```
5 6 12 10
```

Building 2 is short, yet it is covered by many wide rectangles.

## Idea

Picture a jagged ceiling and a pile of rectangular blankets, each tucked against the ceiling with its base on the floor. A blanket over buildings l through r can be any height from 1 to the shortest building in that span. So one span contributes exactly `min(h[l..r])` blankets, and building x is covered by every span that contains x.

The aha moment: the answer for x is a double sum, `S_x = sum over l <= x <= r of min(h[l..r])`. Moving from x-1 to x adds the spans that start at x and drops the spans that end at x-1, which gives `S_x = S_{x-1} + startSum[x] - endSum[x-1]`. Both helper sums come from a monotonic stack: the next strictly smaller building cuts each span's minimum into a constant part and a shorter span.

Each stack entry is pushed and popped once, so the whole pass is `O(M)`. Enumerating every span and updating every covered building costs `O(M^3)`, and even the `O(M^2)` span scan is 10^10 steps at the maximum.

The takeaway: one difference identity turns a per-building double sum into two linear passes.

## Why It Works

1. A rectangle is a span `[l, r]` plus an integer height from 1 to `min(h[l..r])`, so the span offers exactly `min(h[l..r])` rectangles.
2. It covers x exactly when `l <= x <= r`, so the answer is `S_x = sum over l <= x <= r of min(h[l..r])`.
3. Define `startSum[x] = sum over r >= x of min(h[x..r])` and `endSum[y] = sum over l <= y of min(h[l..y])`.
4. Splitting the double sum gives `S_x - S_{x-1} = startSum[x] - endSum[x-1]`, and `S_1 = startSum[1]`.
5. Let `nse` be the next index with a strictly smaller height. For `r < nse` the minimum stays `h[x]`; for `r >= nse` it equals `min(h[nse..r])`. So `startSum[x] = h[x] * (nse - x) + startSum[nse]`.
6. The same split with the previous strictly smaller index gives `endSum[y] = h[y] * (y - pse) + endSum[pse]`.
7. A monotonic stack finds each index's smaller neighbor in `O(M)` total, since every index enters and leaves the stack once.
8. Sums fit in signed 64-bit: at most `10^4 * 10^5 * 10^5 / 4` for one building.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `min(h[l..r])` | number of rectangles on the span `[l, r]` |
| `S_x` | rectangles covering building x |
| `startSum[x]` | sum of minima over spans starting at x |
| `endSum[y]` | sum of minima over spans ending at y |
| `nextSmaller` | first index right of x with a smaller height |
| `previousSmaller` | first index left of y with a smaller height |

The table names each quantity in the recurrence.

A script trace for the sample follows:

```
heights [2, 1, 4, 4]
startSum (subarrays starting at i): [5, 3, 8, 4]
endSum   (subarrays ending at i)  : [2, 2, 6, 10]
x=0: answer = startSum[0] = 5
x=1: answer = 5 + 3 - 2 = 6
x=2: answer = 6 + 8 - 2 = 12
x=3: answer = 12 + 4 - 6 = 10
```

The trace reproduces the judge's `5 6 12 10`.

## Code

**Input scan.** One buffer holds all of stdin, and a digit scanner reads integers by index.

```nim
proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner skips any non-digit separator, so spaces, tabs and CRLF all work. It costs one pass over the input bytes.

**Spans starting at x.** A stack of increasing heights finds the next smaller building.

```nim
var stackSize = 0
for index in countdown(buildingCount - 1, 0):
  while stackSize > 0 and buildingHeight[stack[stackSize - 1]] >= buildingHeight[index]:
    dec stackSize
  if stackSize == 0:
    startSum[index] = buildingHeight[index] * int64(buildingCount - index)
  else:
    let nextSmaller = stack[stackSize - 1]
    startSum[index] = buildingHeight[index] * int64(nextSmaller - index) + startSum[nextSmaller]
  stack[stackSize] = index
  inc stackSize
```

The scan runs right to left, so `startSum[nextSmaller]` is already known. Equal heights are popped, which keeps the neighbor strictly smaller. The loop is amortized `O(M)`.

**Spans ending at y.** The mirror pass runs left to right.

```nim
stackSize = 0
for index in 0..<buildingCount:
  while stackSize > 0 and buildingHeight[stack[stackSize - 1]] >= buildingHeight[index]:
    dec stackSize
  if stackSize == 0:
    endSum[index] = buildingHeight[index] * int64(index + 1)
  else:
    let previousSmaller = stack[stackSize - 1]
    endSum[index] = buildingHeight[index] * int64(index - previousSmaller) + endSum[previousSmaller]
  stack[stackSize] = index
  inc stackSize
```

The two passes share the stack buffer, and each pass is `O(M)`.

**Running answer.** One addition per building produces the output line.

```nim
var answer = startSum[0]
var outputBuffer = $answer
for index in 1..<buildingCount:
  answer = answer + startSum[index] - endSum[index - 1]
  outputBuffer.add ' '
  outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
```

The whole output is at most a few megabytes, so one buffer and one write are enough. The recurrence costs `O(1)` per building.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input scan | `O(M)` | `O(M)` |
| Start sums | `O(M)` | `O(M)` |
| End sums | `O(M)` | `O(M)` |
| Answer and output | `O(M)` | `O(M)` |

The phases are sequential linear passes over the same arrays.

| Measure | Big O |
|---|---|
| Time | `O(M)` |
| Space | `O(M)` |

A span-by-span scan that updates every covered building is `O(M^3)`, which is why the difference identity matters.
