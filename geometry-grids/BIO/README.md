# BIO — Biology (SPOJ)

<https://www.spoj.com/problems/BIO/>

## Problem

Each species lives in a convex polygonal biotope. A camera point must lie strictly inside every biotope it serves, so the task is to find the fewest points that touch all polygons.

Input holds several test cases separated by blank lines. Each case starts with the species count S, then S lines with a vertex count and the polygon coordinates. A case with S = 0 ends the input and is not evaluated. Output one integer per case.

| Item | Bound |
|---|---|
| Species per case | 0 to 20 |
| Vertices per polygon | 3 to 40 |
| Coordinates | -1000 to 1000, with decimals |
| Judge limit | 2 s, 1536 MB, 50000 B source |

The sample input:

```
3
3 11.00 0.00 -2.50 7.79 -2.50 -7.79
4 4.00 -3.00 -3.00 4.00 -10.00 -3.00 -3.00 -10.00
4 4.00 2.00 3.00 3.00 2.00 2.00 3.00 1.00

10
7 -317.00 99.00 -330.55 127.15 -361.01 134.10 -385.43 114.62 -385.43 83.38 -361.01 63.90 -330.55 70.85
6 -99.00 93.00 -238.50 334.62 -517.50 334.62 -657.00 93.00 -517.50 -148.62 -238.50 -148.62
4 113.00 -134.00 42.00 -63.00 -29.00 -134.00 42.00 -205.00
3 90.00 -68.00 -261.00 134.65 -261.00 -270.65
7 218.00 -342.00 147.22 -195.02 -11.83 -158.71 -139.38 -260.43 -139.38 -423.57 -11.83 -525.29 147.22 -488.98
6 131.00 -286.00 38.00 -124.92 -148.00 -124.92 -241.00 -286.00 -148.00 -447.08 38.00 -447.08
4 -170.00 -247.00 -172.00 -245.00 -174.00 -247.00 -172.00 -249.00
4 -332.00 -102.00 -395.00 -39.00 -458.00 -102.00 -395.00 -165.00
6 -52.00 -224.00 -196.50 26.28 -485.50 26.28 -630.00 -224.00 -485.50 -474.28 -196.50 -474.28
5 -101.00 163.00 -210.87 314.22 -388.63 256.46 -388.63 69.54 -210.87 11.78

0
```

The sample output:

```
2
5
```

## Idea

Think of a shared camera as a meeting room: a group of species can share one only if all their biotopes contain one common spot. The aha moment is that no group needs a direct check. Every biotope is convex, so Helly's theorem says the whole group overlaps when each triple inside it overlaps. Pairs and triples are cheap to test by clipping one polygon against another. At most 20 species means every subset fits in a bitmask of about one million entries. The search then needs the fewest servable groups, and a packing bound prunes branches that cannot beat the best answer. Enumerating point placements or partitions instead would grow far faster than the triple tests.

The takeaway: convexity turns an infinite point search into a finite check of pairs and triples.

## Why It Works

1. A point serves a set of species exactly when all their polygons share a point that is strictly inside each one.
2. Each polygon interior is an open convex set. Helly's theorem for the plane says a finite family of convex sets intersects when every three of them intersect.
3. Positive area of the clipped intersection is the same as a shared interior point, because an intersection with area contains an open patch.
4. A subset therefore fails when it contains a failing pair or a failing triple.
5. Superset propagation marks every mask that contains such a failure, so the remaining masks are exactly the servable groups.
6. The branch-and-bound search tries servable maximal groups, and its packing bound counts species that cannot share any group, so it never overestimates.

The main terms:

| Term | Meaning |
|---|---|
| `pairGood` | bitmask of polygons overlapping polygon i |
| `badPair` | masks containing a pair with no common interior point |
| `badTriple` | masks containing a triple with no common interior point |
| `hittable` | masks that one camera can serve |
| `maximalSets` | servable groups that cannot be extended |
| `bestAnswer` | fewest cameras found so far |

A script trace on three thin bands around the sides of a triangle follows:

| Subset | Common point |
|---|---|
| bottom and right | yes |
| bottom and left | yes |
| right and left | yes |
| all three | no |

Every pair overlaps, yet the three bands surround an empty middle, so the triple fails. The answer for that input is 2. A pairwise-only method would wrongly answer 1 here.

## Code

**Input.** Read the whole stream once, then scan whitespace-separated tokens.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'
```

```nim
proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\n', '\r'}:
    inc scanPos
  let start = scanPos
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\n', '\r'}:
    inc scanPos
  inputData[start ..< scanPos]
```

The scanner skips spaces, tabs, blank lines and carriage returns, and it returns an empty token at end of file.

**Clipping.** Sutherland-Hodgman keeps the part of a subject polygon on the left of each clipper edge.

```nim
proc clipPolygon(subject, clipper: Polygon): Polygon =
  result = subject
  for edgeIndex in 0 ..< clipper.len:
    if result.len == 0:
      return
    let edgeStart = clipper[edgeIndex]
    let edgeEnd = clipper[(edgeIndex + 1) mod clipper.len]
    let previousInput = result
    result = @[]
    var previous = previousInput[^1]
    var previousInside = cross(edgeStart, edgeEnd, previous) >= -coordinateEpsilon
    for current in previousInput:
      let currentInside = cross(edgeStart, edgeEnd, current) >= -coordinateEpsilon
      if currentInside:
        if not previousInside:
          result.add lineIntersection(previous, current, edgeStart, edgeEnd)
        result.add current
      elif previousInside:
        result.add lineIntersection(previous, current, edgeStart, edgeEnd)
      previous = current
      previousInside = currentInside
```

An edge crossing adds one intersection point, so the cost is vertices times edges per clip.

**Shared interior.** The clipped polygon must have real area, not a point or a segment.

```nim
proc hasPositiveArea(polygon: Polygon): bool =
  polygon.len >= 3 and abs(signedArea2(polygon)) > areaEpsilon
```

A shared edge or vertex gives zero area and is rejected.

**Failing triples.** Pair clashes are recorded directly; a triple is tested on the stored pair intersection.

```nim
  for first in 0 ..< speciesCount:
    for second in first + 1 ..< speciesCount:
      if ((pairGood[first] shr second) and 1) == 0:
        badPair[(1 shl first) or (1 shl second)] = true
      else:
        let pairIntersection = pairPolygon[first * speciesCount + second]
        for third in second + 1 ..< speciesCount:
          if not hasPositiveArea(clipPolygon(pairIntersection, polygons[third])):
            badTriple[(1 shl first) or (1 shl second) or (1 shl third)] = true
```

Reusing the pair intersection saves one clip for every triple.

**Propagation.** A superset of a failing mask also fails, one bit at a time.

```nim
proc propagateSupersets(forbidden: var seq[bool], size: int) =
  var bit = 1
  while bit < size:
    var base = 0
    while base < size:
      for offset in 0 ..< bit:
        if forbidden[base + offset]:
          forbidden[base + offset + bit] = true
      base += bit shl 1
    bit = bit shl 1
```

This is a superset zeta pass, costing O(S * 2^S) boolean steps.

**Search.** Branch on the species with the fewest servable groups, prune with a packing bound, and memoize the best depth per mask.

```nim
proc search(remaining, depth: int) =
  if remaining == 0:
    if depth < bestAnswer:
      bestAnswer = depth
    return
  if depth + lowerBound(remaining) >= bestAnswer:
    return
  if depth >= int(seenDepth[remaining]):
    return
  seenDepth[remaining] = int16(depth)
  var chosenElement = -1
  var fewestOptions = high(int)
  for element in 0 ..< speciesCount:
    if ((remaining shr element) and 1) == 1 and maximalSets[element].len < fewestOptions:
      fewestOptions = maximalSets[element].len
      chosenElement = element
  for candidate in maximalSets[chosenElement]:
    let next = remaining and not candidate
    if next != remaining:
      search(next, depth + 1)
```

The memo entry makes each mask expand once per improving depth.

**Output.** One buffered string, flushed in blocks.

```nim
  outputBuffer.add $solveCase(polygons)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
stdout.write outputBuffer
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse | O(input bytes) | O(input bytes) |
| Pair and triple clips | O(S^3 * V^2) | O(S^2 * V) |
| Superset propagation | O(S * 2^S) | O(2^S) |
| Branch and bound | O(2^S * M) worst case | O(2^S) |

V is at most 40 vertices and M is the number of servable maximal groups.

| Measure | Big O |
|---|---|
| Time | O(S^3 * V^2 + S * 2^S + 2^S * M) |
| Space | O(2^S + S^2 * V) |

With S at most 20, the bitmask tables hold about one million entries. A method that enumerated point placements or all partitions would grow far faster than the triple check.
