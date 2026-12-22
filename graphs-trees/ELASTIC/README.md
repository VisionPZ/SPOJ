# ELASTIC — Elastic Bands (SPOJ)

<https://www.spoj.com/problems/ELASTIC/>

## Problem

We are given N circles on a plane, and no two of them overlap or touch. A band around two circles costs the perimeter of the smallest convex shape that contains both. Connect all N circles with the cheapest total band length.

Each case starts with N, then N lines `X Y R`. The file ends with a line holding `-1`. Print one line per case with the minimum total, rounded to three decimals.

| Item | Bound |
|---|---|
| Circles per case | 2 to 3000 |
| Coordinates and radius | 1 to 1000000 |
| Cases | until the `-1` terminator |
| Judge limit | 85.17 s, 1536 MB, 50000 B source |

The sample input:

```
3
2 2 2
1 6 1
6 1 1
2
1 1 1
1 4 1
-1
```

The sample output:

```
35.829
12.283
```

## Idea

Treat each circle as a node and each possible band as an edge. The cheapest way to connect everything is a minimum spanning tree, like wiring houses with the shortest total cable that keeps every house on the grid.

The aha moment is the edge cost. A tight band around two circles is two straight tangents plus one arc on each circle, so the cost follows from the centers and radii alone.

Prim's algorithm then grows one tree and keeps the cheapest edge from it to every outside circle. Each pair is compared once, so a case costs O(N²) time and O(N) extra memory. Sorting all N(N-1)/2 edges instead costs O(N² log N) and a heap per step adds overhead; the dense scan wins because the graph is complete.

Takeaway: a complete graph with a closed-form edge weight wants a dense Prim, not a heap.

## Why It Works

1. Any connected set of bands contains a spanning tree, and dropping an edge of a cycle keeps the circles connected and shortens the total. So some optimum is a tree.
2. A shortest tree is a minimum spanning tree, and the cheapest connection is exactly that tree.
3. Prim's algorithm is correct by the cut property: the cheapest edge leaving the grown tree is safe to add.
4. The band around two circles is their convex hull, and its boundary is two tangents plus two arcs.
5. Each pair is measured once, when the first of its two circles joins the tree.
6. The final sum uses compensated addition, so up to 3000 terms do not drift in the last digit.

Let `d` be the center distance, and let θ = asin((r1 - r2) / d) and L = sqrt(d² - (r1 - r2)²). The hull boundary splits into these pieces:

| Term | Meaning |
|---|---|
| `d` | distance between the two centers |
| `r1 - r2` | radius gap, negative when the second circle is bigger |
| `L` | length of each straight tangent |
| `θ` | half-angle tied to the radius gap |
| `π + 2θ` | arc swept on the first circle |
| `π - 2θ` | arc swept on the second circle |
| `2L + π(r1 + r2) + 2θ(r1 - r2)` | total perimeter |

The two arc angles sum to 2π, so the arcs give π(r1 + r2) plus the correction 2θ(r1 - r2).

A script trace of the first sample case:

```
circles A=(2,2,2) B=(1,6,1) C=(6,1,1)
A-B 17.914735
A-C 17.914735
B-C 20.425321
tree: A-B + A-C = 35.829471
rounded: 35.829
```

The printer computes thousandths = floor(value * 1000 + 0.5). A tie at .0005 rounds up, as the statement asks, and three digits always print.

## Code

The whole input is read into one buffer, then scanned by index.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
```

- `readLine` appends each line plus a newline, so the scanner sees a single string.
- `scanPos` is the only cursor; no token list is allocated.

The scanner turns the buffer into integers and keeps the minus sign for the terminator.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return sign * value
```

- Whitespace of any kind is skipped, so blank lines, tabs and CRLF all parse.
- The `-` branch is what lets `-1` end the file.

The band length is the perimeter of the hull of two circles.

```nim
proc bandLength(firstX, firstY, firstRadius: float64,
                secondX, secondY, secondRadius: float64): float64 =
  let offsetX = firstX - secondX
  let offsetY = firstY - secondY
  let distance = sqrt(offsetX * offsetX + offsetY * offsetY)
  let radiusGap = firstRadius - secondRadius
  let tangent = sqrt(distance * distance - radiusGap * radiusGap)
  let wrapped = arcsin(radiusGap / distance)
  return 2.0 * tangent + Pi * (firstRadius + secondRadius) + 2.0 * wrapped * radiusGap
```

- `tangent` is one straight side of the band.
- `Pi * (firstRadius + secondRadius)` is the two arcs.
- `2.0 * wrapped * radiusGap` is the arc correction.

Prim keeps the cheapest edge to every outside circle in `cheapestEdge`.

```nim
  cheapestEdge.setLen circleCount
  connected.setLen circleCount
  for i in 0..<circleCount:
    cheapestEdge[i] = 1e300
    connected[i] = false
  cheapestEdge[0] = 0.0
  var total = 0.0
  var compensation = 0.0
  for step in 0..<circleCount:
    var picked = -1
    for i in 0..<circleCount:
      if not connected[i] and (picked < 0 or cheapestEdge[i] < cheapestEdge[picked]):
        picked = i
    connected[picked] = true
    let term = cheapestEdge[picked] - compensation
    let adjusted = total + term
    compensation = (adjusted - total) - term
    total = adjusted
    for i in 0..<circleCount:
      if not connected[i]:
        let weight = bandLength(centerX[picked], centerY[picked], radius[picked],
                                centerX[i], centerY[i], radius[i])
        if weight < cheapestEdge[i]:
          cheapestEdge[i] = weight
  appendOutput(formatThousandths(int(floor(total * 1000.0 + 0.5))))
  outputBuffer.add '\n'
```

- The first loop picks the cheapest circle outside the tree in O(N).
- The second loop relaxes every remaining circle, so each pair is measured once.
- The `term`/`adjusted` lines are compensated (Kahan) addition.

Output is buffered and flushed in blocks.

```nim
proc formatThousandths(thousandths: int): string =
  let whole = thousandths div 1000
  let fraction = thousandths mod 1000
  var fractionText = $fraction
  while fractionText.len < 3:
    fractionText = "0" & fractionText
  return $whole & "." & fractionText
```

- `floor(total * 1000.0 + 0.5)` is the round-half-up step done by the caller.
- The pad loop keeps a trailing zero such as `12.280`.

## Complexity

| Phase | Cost |
|---|---|
| Read input | O(input bytes) |
| Fill the arrays | O(N) per case |
| Prim | O(N²) per case |
| Print | O(1) per case |

The total is O(sum of N²) time and O(max N) space beyond the input buffer, so the Big O per case is O(N²) time and O(N) space.

A version that sorts every edge costs O(N² log N) time and O(N²) memory, which is worse on both counts.
