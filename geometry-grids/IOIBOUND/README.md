# IOIBOUND — Boundary 2003 (SPOJ)

<https://www.spoj.com/problems/IOIBOUND/>

## Problem

A farmer stands inside a square field whose boundary carries one fence post at every whole meter, 4N posts in total. Convex rocks inside the field block his view. Count the posts he can see.

The input starts with the field side N and the rock count R, then the farmer's integer position, then R rocks. Each rock gives its vertex count p followed by p vertices in counterclockwise order. The output is one integer.

| Item | Bound |
|---|---|
| Field side N | 2 to 500000 |
| Rocks R | 1 to 30000 |
| Vertices per rock p | 3 to 20 |
| Coordinates | integers strictly inside the fence |
| Judge limit | 0.1 s, 1536 MB, 50000 B source |

The sample input:

```
100 1
60 50
5
70 40
75 40
80 40
80 50
70 60
```

The sample output:

```
319
```

## Idea

Think of the farmer holding a lamp: each rock casts a shadow on the fence, and a post is hidden when it stands in any shadow.

A convex rock seen from outside spans less than half a turn, so its shadow is one continuous arc bounded by two tangent vertices. The program finds those tangent directions with exact cross products, binary searches the posts to turn each arc into a range of post numbers, merges all ranges, and subtracts the covered count from 4N. Each rock costs O(p + log N) and the sort costs O(R log R). Testing every post against every rock would cost O(N·R), which is hopeless at these sizes.

The takeaway: a rock is a wedge of directions, and the fence is a circle of posts.

## Why It Works

1. The farmer is inside a convex square, so every direction from him meets the fence once, and walking the fence visits directions in angular order.
2. A convex rock that does not contain the farmer covers an angle below 180 degrees, so its directions form one closed cone with no gap.
3. A direction inside the cone hits the rock, and a direction on its edge touches a vertex. The statement counts a touching post as hidden, so the cone is closed.
4. The cone ends are vertices, and cross products order directions exactly, so no rounding enters.
5. Binary search maps a cone to the consecutive post numbers between its two ends, and a merged union counts each hidden post once.
6. The visible posts are the 4N posts minus the hidden ones.

| Term | Meaning |
|---|---|
| direction | `(vx - fx, vy - fy)` from the farmer to a vertex |
| cross | `d1x * d2y - d1y * d2x`, positive when the second direction is counterclockwise within half a turn |
| start, end | tangent directions of one rock |
| lo, hi | first post at or after start, first post strictly after end |
| length | `(hi - lo) mod 4N`, the hidden post count of one rock |
| covered | size of the merged union of all ranges |
| answer | `4N - covered` |

For the sample, the vertex directions from the farmer are (10,-10), (15,-10), (20,-10), (20,0) and (10,10). The cone runs from (10,-10) to (10,10). Those rays cut the fence at perimeter positions 110 and 190, so the shadow covers posts 110 through 190, which is 81 posts. The field has 400 posts, so 319 remain visible.

## Code

**Bulk input.** The whole stream lands in one string through fixed chunks.

```nim
var inputData = ""
var chunkBuffer: string
chunkBuffer.setLen(1 shl 20)
while true:
  let got = readBuffer(stdin, addr chunkBuffer[0], chunkBuffer.len)
  if got <= 0:
    break
  inputData.add chunkBuffer[0 ..< got]
```

One allocation holds the stream, and each chunk is copied once, so reading costs O(input bytes).

**Integer scanner.** A hand scanner walks the buffer by index.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Skipping non-digits accepts spaces, tabs, CRLF, blank lines and leading zeros. Each byte is visited once.

**Post coordinates.** A post index maps to its point on the perimeter.

```nim
proc postDeltaX(postIndex: int): int =
  if postIndex <= fenceSize:
    postIndex - farmerX
  elif postIndex <= 2 * fenceSize:
    fenceSize - farmerX
  elif postIndex <= 3 * fenceSize:
    3 * fenceSize - postIndex - farmerX
  else:
    -farmerX
```

The four branches are the bottom, right, top and left sides. The same split appears in `postDeltaY`, so a post is located in O(1).

**Direction order.** The comparator puts the half turn first, then uses a cross product.

```nim
proc comparePost(rank, directionX, directionY, directionHalf: int): int =
  var postIndex = startIndex + rank
  if postIndex >= postCount:
    postIndex -= postCount
  let deltaX = postDeltaX(postIndex)
  let deltaY = postDeltaY(postIndex)
  let postHalf = halfOf(deltaX, deltaY)
  if postHalf != directionHalf:
    return (if postHalf < directionHalf: -1 else: 1)
  let cross = deltaX * directionY - deltaY * directionX
  if cross > 0: -1
  elif cross < 0: 1
  else: 0
```

The rank starts at the post on the positive x ray, so ranks follow angle order. Products stay below 2^63 because coordinates are at most 500000.

**Binary searches.** Two searches bracket the posts of a cone.

```nim
proc lowerBound(directionX, directionY, directionHalf: int): int =
  var lo = 0
  var hi = postCount
  while lo < hi:
    let mid = (lo + hi) shr 1
    if comparePost(mid, directionX, directionY, directionHalf) < 0:
      lo = mid + 1
    else:
      hi = mid
  lo
```

`lowerBound` finds the first post at or after a direction, and `upperBound` finds the first post strictly after it. Each costs O(log N) comparisons.

**Cone ends.** Two running extremes bound the rock.

```nim
  var coneStartX = vertexX[0]
  var coneStartY = vertexY[0]
  var coneEndX = vertexX[0]
  var coneEndY = vertexY[0]
  for vertex in 1..<vertexCount:
    if coneStartX * vertexY[vertex] - coneStartY * vertexX[vertex] < 0:
      coneStartX = vertexX[vertex]
      coneStartY = vertexY[vertex]
    if vertexX[vertex] * coneEndY - vertexY[vertex] * coneEndX < 0:
      coneEndX = vertexX[vertex]
      coneEndY = vertexY[vertex]
```

A negative cross product means the candidate lies before the current start, or after the current end. One pass over the vertices is enough.

**Range split.** A range that crosses index zero becomes two linear ranges.

```nim
    if intervalStart + length <= postCount:
      intervals.add (intervalStart, intervalStart + length)
    else:
      intervals.add (intervalStart, postCount)
      intervals.add (0, intervalStart + length - postCount)
```

Splitting keeps the merge simple, and the union size is unchanged.

**Merge and answer.** Sorted ranges collapse into one covered count.

```nim
for interval in intervals:
  if currentStart < 0:
    currentStart = interval[0]
    currentEnd = interval[1]
  elif interval[0] <= currentEnd:
    if interval[1] > currentEnd:
      currentEnd = interval[1]
  else:
    coveredCount += currentEnd - currentStart
    currentStart = interval[0]
    currentEnd = interval[1]
```

An overlapping range extends the current one, and a disjoint range closes it.

```nim
stdout.write($(postCount - coveredCount))
stdout.write('\n')
```

One line leaves the program, so output buffering is not a concern.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Cone per rock | O(p) | O(1) |
| Binary searches | O(R log N) | O(1) |
| Sort ranges | O(R log R) | O(R) |
| Merge ranges | O(R) | O(R) |

With p at most 20, the total is O(input bytes + R log N + R log R) time and O(input bytes + R) space, written as O(R log N) for the geometry. The naive form tests 4N posts against R rocks, which is O(N·R) and far too slow.
