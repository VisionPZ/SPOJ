# GENETIC2 — Genetics (SPOJ)

https://www.spoj.com/problems/GENETIC2/

## Problem

Each line describes a circular chain of letters where every used letter appears twice.
Lowercase and uppercase letters represent two opposite faces of the same nucleotide.
Four allowed surgeries shrink the chain to empty while counting arms and legs, and one leg plus one arm becomes two arms.

Print the final count of arms or legs for each chain, ending at `END`.

The input holds one DNA string per line, followed by a line containing `END`.
Each string has even length from 2 to 52 using ASCII letters `a` to `z` and `A` to `Z`.
Each output line prints `none`, `1 arm`, `1 leg`, `<k> arms`, or `<k> legs`.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| String length `n` | Even integer, `2 <= n <= 52` |
| Letter pairs `m` | `n / 2`, from `1` to `26` |
| Terminator | Line containing `END` |
| Time limit | 100 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

These constraints keep every chain tiny and bound each answer to at most 26 arms or 13 legs.

Sample input:

```
rkrk
abcdeABCDE
shcoOCfFHS
END
```

Sample output:

```
1 arm
2 legs
none
```

## Idea

Treat the circular letter string like sewing instructions for matching edges around a paper polygon.
Each nucleotide pair glues two edges together, forming a closed surface whose shape fixes the final arm or leg count.

Count the surviving corner groups with a disjoint-set union (union-find, merging groups of connected items), and check whether any letter repeats the same face.
One linear pass per string computes the exact answer from Euler's formula (`V - E + F = 2 - defect`).
Simulating the four surgeries directly takes quadratic rewriting steps, whereas corner gluing finishes in one short pass.

Two numbers from a single scan determine the entire topology of the chain.

## Why It Works

1. Gluing every matched edge pair of a `2m`-gon produces a closed connected surface with `E = m` edges and `F = 1` face.
2. Each corner `0` through `n - 1` sits between two adjacent letters, and edge `i` connects corner `i` to `(i + 1) mod n`.
3. Lowercase letters point forward from `i` to `(i + 1) mod n`. Uppercase letters point backward.
4. Gluing two matching edges merges their tail corners and merges their head corners into shared vertex classes.
5. Removing an adjacent opposite pair (`aA`) drops one edge and one vertex class, so `V - E + F` stays unchanged.
6. Removing an adjacent same-face pair (`aa`) drops one edge and keeps `V` unchanged, adding 1 to the Euler defect (1 arm).
7. Removing an alternating opposite quad (`abAB`) drops two edges and keeps `V` unchanged, adding 2 to the Euler defect (1 leg).
8. Cut-and-paste preserves both the Euler characteristic and orientability, because it only cuts and re-glues the same surface.
9. Converting one leg plus one arm into two arms matches Dyck's theorem (one handle plus one cross-cap equals three cross-caps).
10. A surface is non-orientable (produces arms) if and only if at least one letter appears twice with the same face.

This table defines the terms used in the code and formula.

| Term | Meaning |
| --- | --- |
| `strandLen` | Even length `n` of the current DNA string |
| `pairCount` | Number of glued edge pairs, `m = strandLen shr 1` |
| `vertexCount` | Number of distinct corner groups `V` after all gluings |
| `hasSameFace` | True when some letter appears twice in the same case |
| `eulerDefect` | `2 - chi = pairCount + 1 - vertexCount` |
| `legCount` | `eulerDefect shr 1` when `hasSameFace` is false |

Every output follows directly from `hasSameFace` and `eulerDefect`.

Here is a generated trace for the second sample string `abcdeABCDE` (`n = 10`, `m = 5`).

| Index | Letter | Tail | Head | Action |
| --- | --- | --- | --- | --- |
| 0 | `a` | 0 | 1 | Record first `a` (lowercase) |
| 1 | `b` | 1 | 2 | Record first `b` (lowercase) |
| 2 | `c` | 2 | 3 | Record first `c` (lowercase) |
| 3 | `d` | 3 | 4 | Record first `d` (lowercase) |
| 4 | `e` | 4 | 5 | Record first `e` (lowercase) |
| 5 | `A` | 6 | 5 | Merge `(0, 6)` and `(1, 5)` |
| 6 | `B` | 7 | 6 | Merge `(1, 7)` and `(2, 6)` |
| 7 | `C` | 8 | 7 | Merge `(2, 8)` and `(3, 7)` |
| 8 | `D` | 9 | 8 | Merge `(3, 9)` and `(4, 8)` |
| 9 | `E` | 0 | 9 | Merge `(4, 0)` and `(5, 9)` |

Two corner groups remain: `{0, 2, 4, 6, 8}` and `{1, 3, 5, 7, 9}`.
That gives `V = 2` and `eulerDefect = 5 + 1 - 2 = 4`.
Since `hasSameFace` is false, `legCount = 2` (`2 legs`).

On `rkrk` (`n = 4`, `m = 2`), both pairs share one face.
Corners form `{0, 2}` and `{1, 3}`, giving `eulerDefect = 1` (`1 arm`).

On `shcoOCfFHS` (`n = 10`, `m = 5`), opposite pairs form six corner groups.
That gives `eulerDefect = 5 + 1 - 6 = 0` (`none`).

## Code

Fixed-size state arrays hold vertex parents and the first sighting of each nucleotide letter.

```nim
const
  MaxAlphabet = 26
  MaxStrandLen = 52
  ReadChunkBytes = 1 shl 18
  FlushBlockBytes = 1 shl 18
  AsciiUpperA = 65
  AsciiUpperZ = 90
  AsciiLowerA = 97
  AsciiZero = 48
  AsciiSpace = 32
  AsciiEndE = 69
  AsciiEndN = 78
  AsciiEndD = 68

var
  parentVertex: array[MaxStrandLen, int]
  firstTail: array[MaxAlphabet, int]
  firstHead: array[MaxAlphabet, int]
  firstFace: array[MaxAlphabet, int]
```

These global arrays avoid heap allocation inside the per-string loop and run in constant space.

`readAllInput` loads standard input in 256 KiB chunks into one growing string buffer.

```nim
proc readAllInput(): string =
  var totalRead = 0
  result = newString(ReadChunkBytes)
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)
```

One bulk read replaces per-line syscalls and keeps CRLF, spaces, and missing trailing newlines intact.

`findRoot` and `unionVertices` merge glued corner groups and track the remaining count.

```nim
proc findRoot(vertex: int): int =
  var currVertex = vertex
  while parentVertex[currVertex] != currVertex:
    parentVertex[currVertex] = parentVertex[parentVertex[currVertex]]
    currVertex = parentVertex[currVertex]
  result = currVertex

proc unionVertices(firstVertex, secondVertex: int, componentCount: var int) =
  let firstRoot = findRoot(firstVertex)
  let secondRoot = findRoot(secondVertex)
  if firstRoot != secondRoot:
    parentVertex[firstRoot] = secondRoot
    dec componentCount
```

Path halving keeps lookups near constant time, and decrementing `componentCount` avoids a final root-counting loop.

`appendSmallCount` formats two-digit counts directly into the output buffer without allocating strings.

```nim
proc appendSmallCount(outputBuffer: var string, countValue: int) =
  if countValue >= 10:
    outputBuffer.add(char(AsciiZero + (countValue div 10)))
    outputBuffer.add(char(AsciiZero + (countValue mod 10)))
  else:
    outputBuffer.add(char(AsciiZero + countValue))

proc flushIfFull(outputBuffer: var string) =
  if outputBuffer.len >= FlushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Buffered block writes keep memory bounded at 256 KiB while writing answers in bulk.

`processStrand` scans one DNA string, glues matched edges, and appends the formatted verdict.

```nim
proc processStrand(inputData: string, tokenStart, strandLen: int, outputBuffer: var string) =
  for letterIndex in 0 ..< MaxAlphabet:
    firstTail[letterIndex] = -1
  for vertexIndex in 0 ..< strandLen:
    parentVertex[vertexIndex] = vertexIndex
  var vertexCount = strandLen
  var hasSameFace = false
  for offset in 0 ..< strandLen:
    let nextVertex = if offset + 1 == strandLen: 0 else: offset + 1
    let byteVal = int(inputData[tokenStart + offset])
    var letterCode = 0
    var faceFlag = 0
    var tailVertex = offset
    var headVertex = nextVertex
    if byteVal <= AsciiUpperZ:
      letterCode = byteVal - AsciiUpperA
      faceFlag = 1
      tailVertex = nextVertex
      headVertex = offset
    else:
      letterCode = byteVal - AsciiLowerA
    if firstTail[letterCode] < 0:
      firstTail[letterCode] = tailVertex
      firstHead[letterCode] = headVertex
      firstFace[letterCode] = faceFlag
    else:
      if firstFace[letterCode] == faceFlag:
        hasSameFace = true
      unionVertices(firstTail[letterCode], tailVertex, vertexCount)
      unionVertices(firstHead[letterCode], headVertex, vertexCount)
  let pairCount = strandLen shr 1
  let eulerDefect = pairCount + 1 - vertexCount
  if hasSameFace:
    if eulerDefect == 1:
      outputBuffer.add("1 arm\n")
    else:
      appendSmallCount(outputBuffer, eulerDefect)
      outputBuffer.add(" arms\n")
  else:
    let legCount = eulerDefect shr 1
    if legCount == 0:
      outputBuffer.add("none\n")
    elif legCount == 1:
      outputBuffer.add("1 leg\n")
    else:
      appendSmallCount(outputBuffer, legCount)
      outputBuffer.add(" legs\n")
```

The loop runs `strandLen` times, flips tail and head for uppercase letters, and emits singular or plural wording directly.

`main` walks whitespace-delimited tokens in `inputData`, stops on `END`, and flushes remaining output.

```nim
proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  while scanPos < inputLen:
    while scanPos < inputLen and int(inputData[scanPos]) <= AsciiSpace:
      inc scanPos
    if scanPos >= inputLen:
      break
    let tokenStart = scanPos
    while scanPos < inputLen and int(inputData[scanPos]) > AsciiSpace:
      inc scanPos
    let strandLen = scanPos - tokenStart
    if strandLen == 3 and
       int(inputData[tokenStart]) == AsciiEndE and
       int(inputData[tokenStart + 1]) == AsciiEndN and
       int(inputData[tokenStart + 2]) == AsciiEndD:
      break
    processStrand(inputData, tokenStart, strandLen, outputBuffer)
    flushIfFull(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Checking `strandLen == 3` with exact letters `END` skips blank lines safely and ignores anything after `END`.

## Complexity

This table breaks down time and space across each phase for `T` strings of length at most `n <= 52` and input size `B` bytes.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(B)` | `O(B)` |
| Reset 26-slot table and `n` corners | `O(26 + n)` per string | `O(26 + n)` |
| Glue `n / 2` pairs via union-find | `O(n alpha(n))` per string | `O(1)` extra |
| Write buffered output | `O(T)` | `O(2^18)` |
| Total | `O(B + sum(n alpha(n)))` | `O(B + 2^18)` |

Because `n <= 52`, each string takes constant bounded work and uses fixed arrays.
Simulating the four surgeries directly rewrites the circular string repeatedly and costs `O(n^2)` or more per string.
The whole program scales linearly with total input bytes.
