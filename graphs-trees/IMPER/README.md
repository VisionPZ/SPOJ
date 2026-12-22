# IMPER — Imperialism (SPOJ)

<https://www.spoj.com/problems/IMPER/>

## Problem

The input describes several trees of `N` fortresses, each initially ruled by its own empire. Every year, one living empire conquers all neighboring empires and takes their fortresses. Compute the minimum number of years until one empire rules every fortress.

Each test case uses two lines. The first line holds an integer `N`, the fortress count. The second line holds `N - 1` integers `P_i` (`1 <= P_i <= i`), linking fortress `i + 1` to earlier fortress `P_i`.

Input ends with a single `-1`. Print one line per test case with the minimum year count.

The bounds from the statement and judge:

| Item | Bound |
|---|---|
| Test cases | Multiple cases, ending at `-1` |
| Fortresses per case | `2 <= N <= 10^4` |
| Parent link | `1 <= P_i <= i` for `1 <= i <= N - 1` |
| Time limit | `0.600 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The tight `0.600 s` limit and multiple cases reward a linear pass and buffered I/O.

The sample input:

```
6
1 2 2 4 5
7
1 1 3 3 4 4
6
1 2 2 2 2
-1
```

The sample output:

```
2
2
1
```

## Idea

Think of folding a ribbon in half from its middle rather than from one end. The answer is half the tree diameter (longest path length between two fortresses), rounded up. Because every fortress links only to an earlier index, a single backward sweep finds the diameter in `O(N)` time without building an adjacency list.

Each node passes its longest downward chain up to its parent. The naive approach tries different conquest sequences or runs repeated graph searches from many starting fortresses. Folding from the diameter midpoint cuts the remaining span in the fewest possible years.

## Why It Works

Five short facts prove both the formula and the single-pass algorithm.

1. Merging an empire with its neighbors contracts a star (one hub plus all edges touching it) in the current tree.
2. Any simple path enters and leaves that hub at most once, so its length shrinks by at most `2` per year.
3. Reaching diameter `0` from starting diameter `D` therefore requires at least `ceil(D / 2)` years.
4. A midpoint on a longest path lies within distance `ceil(D / 2)` of every node. Each year pulls all remaining nodes one step closer.
5. Since `P_i <= i`, every child index exceeds its parent index, so a countdown loop visits every child before its parent.

The main terms used in the proof and code:

| Term | Meaning |
|---|---|
| `diameter` | Edge count on the longest simple path in the tree |
| `maxDepth[node]` | Longest downward path from `node` into higher-indexed descendants |
| `branchLength` | `maxDepth[node] + 1`, the downward length from `parentNode` through `node` |
| `pathThroughParent` | `maxDepth[parentNode] + branchLength`, pairing two distinct branches at `parentNode` |
| `(diameter + 1) div 2` | Exact integer value of `ceil(diameter / 2)` |

Tracking only the single best downward length per node captures every longest path at its lowest-indexed vertex.

A traced run of the backward pass on the first sample (`N = 6`, `P = [1, 2, 2, 4, 5]`):

```
n=6, parents[2..6]=[1, 2, 2, 4, 5]
node=6 -> parent=5: branch=1, path=0+1=1, diameter=1, maxDepth[5]=1
node=5 -> parent=4: branch=2, path=0+2=2, diameter=2, maxDepth[4]=2
node=4 -> parent=2: branch=3, path=0+3=3, diameter=3, maxDepth[2]=3
node=3 -> parent=2: branch=1, path=3+1=4, diameter=4, maxDepth[2]=3
node=2 -> parent=1: branch=4, path=0+4=4, diameter=4, maxDepth[1]=4
answer = (4 + 1) // 2 = 2
```

When `node=3` arrives, `maxDepth[2]` already holds `3` from `node=4`, producing `diameter = 4` and answer `2`.

## Code

**Compiler directives and constants.** Turns off runtime checks, enables C `-O3`, and names byte constants.

```nim
{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
```

Named chunk constants cap buffer growth at `256 KiB` per read or flush block.

**Bulk input read.** Loads all of standard input into `inputData` using raw block reads.

```nim
var inputData = ""
var totalBytes = 0
while true:
  inputData.setLen(totalBytes + readChunkBytes)
  let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
  if bytesRead <= 0:
    inputData.setLen(totalBytes)
    break
  totalBytes += bytesRead
```

This loop handles arbitrary line lengths, blank lines, and missing trailing newlines. Total cost is linear in the input byte count.

**Hand integer scanner.** Reads the next signed integer from `inputData` starting at `scanPos`.

```nim
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  if pos >= data.len:
    return -1
  var isNegative = false
  if data[pos] == '-':
    isNegative = true
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  if isNegative:
    return -value
  return value
```

Keeping the `'-'` check preserves the `-1` stop marker instead of parsing it as `1`. It allocates nothing and returns `-1` at EOF.

**Buffered output writer.** Appends each answer line to `outputBuffer` and writes in `256 KiB` blocks.

```nim
var outputBuffer = ""

proc appendAnswer(answer: int) =
  outputBuffer.add($answer)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Reusing `outputBuffer` with `setLen(0)` avoids repeated allocations and caps output memory at one block.

**Per-case backward diameter pass.** Reuses `parentOf` and `maxDepth` across cases and sweeps from `fortressCount` down to `2`.

```nim
var parentOf: seq[int] = @[]
var maxDepth: seq[int] = @[]

while true:
  let fortressCount = nextInt(inputData, scanPos)
  if fortressCount < 0:
    break
  if fortressCount <= 1:
    appendAnswer(0)
    continue
  if fortressCount + 1 > parentOf.len:
    parentOf.setLen(fortressCount + 1)
    maxDepth.setLen(fortressCount + 1)
  maxDepth[1] = 0
  for node in 2..fortressCount:
    parentOf[node] = nextInt(inputData, scanPos)
    maxDepth[node] = 0
  var diameter = 0
  for node in countdown(fortressCount, 2):
    let parentNode = parentOf[node]
    let branchLength = maxDepth[node] + 1
    let pathThroughParent = maxDepth[parentNode] + branchLength
    if pathThroughParent > diameter:
      diameter = pathThroughParent
    if branchLength > maxDepth[parentNode]:
      maxDepth[parentNode] = branchLength
  appendAnswer((diameter + 1) div 2)

if outputBuffer.len > 0:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
```

The forward read zeroes `maxDepth[node]` so old cases never leak into new ones. The final check flushes any remaining buffered output.

## Complexity

The cost per phase for `S` total input bytes and `N` fortresses in one case:

| Phase | Time | Space |
|---|---|---|
| Input read and scan | `O(S)` | `O(S)` |
| Parent load and zeroing | `O(N)` per case | `O(max N)` |
| Backward diameter sweep | `O(N)` per case | `O(1)` extra |
| Output buffering | `O(1)` per case | `O(256 KiB)` |

Both array reads and the countdown sweep touch each element a constant number of times.

The overall asymptotic bounds across `C` test cases with total size `sum N`:

| Measure | Big O |
|---|---|
| Time | `O(S + sum N)` |
| Space | `O(S + max N)` |

A naive all-pairs distance search costs `O(N^2)` per case, while the backward sweep finishes in linear time with zero graph lists.
