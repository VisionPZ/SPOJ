# PERFUME — Perfume (SPOJ)

<https://www.spoj.com/problems/PERFUME/>

## Problem

Each perfume is a point in the plane: its percentages of component A and component B. The shop owns N mixtures, and for Q candidate mixtures it asks whether each one can be produced by mixing the existing ones. Mixing is averaging with non-negative weights that sum to one. The reachable percentages are exactly the convex hull of the existing points. Each query asks whether its point lies inside that hull.

Input starts with T test cases, separated by blank lines. Each case has N mixture lines, then Q query lines. Print `Yes` or `No` per query, with a blank line between test cases.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Existing mixtures N | 1 to 200 |
| Queries Q | 1 to 5151 |
| Percentages A, B | 0 to 100, with A + B ≤ 100 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The query count drives the design: after one hull build, every query must be answered in logarithmic time.

The sample input:

```
2
2
10.0000 35.0000
16.0000 20.0000
2
12.0000 30.0000
13.0000 22.0000

3
10 35
16 20
7 15
1
13 22
```

The sample output:

```
Yes
No

Yes
```

## Idea

Mixing perfumes is averaging, and averaging fills the rubber-band shape around the existing points. Plot every existing mixture as a pearl, snap a rubber band around the outermost pearls, and the reachable blends are exactly the area inside the band. That shape is the convex hull, and a query is possible exactly when its point lies inside it.

The program builds the hull with monotone chain, then answers each query with an angular binary search. From the lowest-left corner, the other corners fan out by increasing angle, so the query's direction selects one wedge in O(log H) cross products, and one final edge test decides inside or outside. Scanning every hull edge per query is O(H) per query, and H can reach N = 200, which is a million edge tests for one full case.

Takeaway: mixing is averaging, averaging fills the hull, so the problem is one hull build plus fast point-in-polygon queries.

## Why It Works

1. A blend uses non-negative amounts, so its weights are non-negative and sum to one: it is a convex combination.
2. The set of all convex combinations of a point set is its convex hull, by definition.
3. Carathéodory's theorem says every hull point is a blend of at most three existing mixtures, so every hull point is reachable.
4. Monotone chain returns the hull corners counterclockwise, and dropping collinear points keeps the same covered region.
5. The corners fan out from the lowest-left one by increasing angle, so the query direction picks exactly one wedge by binary search.
6. Inside that wedge, one cross-product test against the far edge decides inside or outside.
7. A one-point or two-point hull is a point or a segment, handled by equality and a bounding box.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `crossProduct` | signed area: positive when the third point lies left of the directed edge |
| `hull` | hull corners, counterclockwise, starting at the lowest-left point |
| `lowIndex`, `highIndex` | wedge bounds during the angular binary search |
| scaled value | each percentage read as an integer times a fixed power of ten |

One positive sign for every edge means inside, because a convex polygon is the intersection of its left half-planes.

A script-traced worked example:

```
mixtures: (10,35) (16,20) (7,15)
hull counterclockwise: (7,15) -> (16,20) -> (10,35)
query (12,30): Yes, equals (2*(10,35) + 1*(16,20)) / 3
query (13,22): Yes, equals 0.2*(10,35) + 0.6*(16,20) + 0.2*(7,15)
query (5,5): No, outside the hull
query (40,40): No, outside the hull
program output: Yes Yes No No
```

The two Yes queries are a blend on the hull edge and one inside; the two No queries are outside the band.

## Code

**Scaled integer parsing.** Every percentage becomes an exact integer, so no comparison rounds.

```nim
  var value = (wholePart * pow10[fractionDigits] + fractionPart) * pow10[decimalScale - fractionDigits]
  if negative:
    value = -value
  value
```

The token's fraction is padded or trimmed to the input's widest decimal count. Products stay below 2^63 because coordinates are at most 100 times 10^7.

**Cross product.** The sign is the only thing the geometry reads.

```nim
proc crossProduct(origin, first, second: PlanePoint): int64 =
  (first.pointX - origin.pointX) * (second.pointY - origin.pointY) -
    (first.pointY - origin.pointY) * (second.pointX - origin.pointX)
```

A positive result means the turn from the first point to the second is counterclockwise. One multiply-subtract pair costs O(1).

**Hull building.** The lower chain keeps only true corners.

```nim
  var lowerChain = newSeq[PlanePoint]()
  for point in uniquePoints:
    while lowerChain.len >= 2 and
        crossProduct(lowerChain[lowerChain.len - 2], lowerChain[lowerChain.len - 1], point) <= 0:
      lowerChain.setLen lowerChain.len - 1
    lowerChain.add point
```

Popping on a non-positive turn removes collinear and clockwise points. Each point enters and leaves once, so the chain is O(N) after sorting.

**Membership.** Binary search on the wedge, then one edge test.

```nim
  var lowIndex = 1
  var highIndex = hullCount - 1
  while highIndex - lowIndex > 1:
    let middleIndex = (lowIndex + highIndex) div 2
    if crossProduct(hull[0], hull[middleIndex], query) >= 0:
      lowIndex = middleIndex
    else:
      highIndex = middleIndex
  crossProduct(hull[lowIndex], hull[highIndex], query) >= 0
```

The wedge shrinks by half per step, so a query costs O(log H). The final test accepts the boundary too, since zero counts as inside.

**Main loop.** Each query is read, tested and buffered.

```nim
  let queryCount = nextInteger()
  for queryIndex in 0 ..< queryCount:
    var queryPoint = PlanePoint()
    queryPoint.pointX = nextScaled()
    queryPoint.pointY = nextScaled()
    appendAnswer(hullContains(hull, queryPoint))
```

The hull is rebuilt once per test case, never per query. The output buffer flushes every 128 KiB.

## Complexity

One hull build per test case, then a logarithmic test per query.

| Phase | Time | Space |
|---|---|---|
| Read and scan | O(input bytes) | O(input bytes) |
| Sort mixtures | O(N²) worst, insertion sort | O(N) |
| Build hull | O(N) after sorting | O(N) |
| One query | O(log H) | O(1) |
| Output | O(Q) answers, block buffered | O(flush block) |

The sort is the only superlinear step, and N ≤ 200 keeps it cheap.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(input + T·(N² + Q·log N)) |
| Space | O(input bytes) |

Testing every hull edge per query is O(N) per query, so the angular binary search is what makes Q = 5151 safe.
