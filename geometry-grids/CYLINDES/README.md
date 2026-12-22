# CYLINDES — Shortest Path on a Cylinder (SPOJ)

https://www.spoj.com/problems/CYLINDES/

## Problem

Given a closed cylinder of radius `R` and height `H`, find the shortest path length between two points on its surface.
Each point lies on the bottom disk, the top disk, or the curved side wall.

Input starts with `T`, the number of test cases.
Each test case gives `R` and `H`, followed by two points written as `(h, a, r)`.
Height `h` ranges from `0` to `H`, angle `a` from `0` to `359`, and radius `r` from `0` to `R`.

Output one distance per test case rounded to two decimal places.
The judge accepts absolute error below `0.01` on at least 99 percent of test cases.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | About 1000 |
| Dimensions `R, H` | Integers from 0 to 1000 |
| Point coordinates `h, a, r` | Non-negative integers, `a < 360` |
| Time limit | 20000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Because all inputs are non-negative integers, the hand scanner skips separators and reads digits without a sign branch.

Sample input:

```
2
5 10
10 0 3
5 0 5
90 49
49 312 39
0 52 65
```

Sample output:

```
7.00
171.02
```

## Idea

A shortest path on a closed cylinder unrolls flat wherever it touches a face.
At each rim crossing, the angle between the path and the rim stays equal on both sides, like light bending across a boundary.

Instead of searching over two unknown crossing angles, we parameterize every crossing by one sine value, `clairautSin`.
Each disk chord has two possible branches for a fixed `clairautSin`: a short outward chord and a long chord passing near the center.
We evaluate every legal face pair for the two endpoints and take the minimum length.

## Why It Works

1. Reduce the angle gap to `degDiff` in `[0, 180]` degrees.
   Going around the longer arc never shortens a path.
2. When `cylRadiusInt == 0`, the cylinder collapses to a vertical segment of length `abs(hOne - hTwo)`.
   When `cylHeightInt == 0`, both caps coincide as one flat disk measured by `diskDistance`.
   When a cap point sits at the center (`radiusOne == 0` or `radiusTwo == 0`), it exits at any angle directly toward the other point.
3. Every point belongs to one or more faces: `onBot`, `onTop`, and `onSide`.
   Checking all valid face pairs covers rim points without fragile special cases.
4. For two points on the side wall, the shortest path either stays on the side or cuts a chord across the nearer cap.
   Combining both vertical legs turns the cap detour into `diskToSideDistance`.
   It uses `pointRadius = cylRadius` and height `min(hOne + hTwo, 2 * cylHeightInt - hOne - hTwo)`.
5. Any path from the top disk to the bottom disk crosses the side at most once.
   Triangle inequality rules out bouncing back to the same cap.
   Chord subadditivity rules out detours through the opposite cap between side points.
6. At any interior rim crossing, the perpendicular distance `perpDist = cylRadius * clairautSin` matches on every crossed face.
   Each disk chord contributes either `branchSign = -1` (short chord) or `branchSign = +1` (long chord), while the side contributes `heightRatio * clairautSin / sideCosine(clairautSin)`.
7. The `(-1, -1)` branch grows strictly with `clairautSin`, so a single bisection finds its root.
   Mixed and obtuse branches can decrease on part of the domain.
   Two grids (angle and side arc) bracket their roots before bisection.
8. Two cancellation-free formulas protect precision near zero angle and near the rim.
   `diskDistance` uses `sin(deltaAngle * 0.5)` instead of `cos(deltaAngle)`, and `branchChordLength` multiplies `(cylRadius - pointRadius) * (cylRadius + pointRadius)` for the short chord.

This table defines every key symbol used in the geometry solver.

| Term | Meaning |
| --- | --- |
| `clairautSin` | Cosine of the path angle with the rim tangent, from `0` to `1` |
| `perpDist` | Distance from the cylinder axis to a disk chord line |
| `branchSign` | `-1` for the short outward chord, `+1` for the long chord |
| `targetAngle` | Shorter angular gap between the two endpoints in radians |
| `heightRatio` | Ratio of vertical span to cylinder radius |
| `sideCosine` | Safe `sqrt((1 - clairautSin) * (1 + clairautSin))` factor |

Every interior optimum satisfies the angle-sum residual zero condition for one of the four sign pairs.

In the second sample (`R = 90`, `H = 49`, `r1 = 39`, `r2 = 65`, angle `100`), the top uses the long chord.
The bottom point uses the short chord.
This table compares the candidate paths across the second sample.

| Path candidate | Top angle | Side angle | Bottom angle | Total length |
| --- | --- | --- | --- | --- |
| Top rim first | `0.00` deg | `100.00` deg | `0.00` deg | `240.54` |
| Bottom rim first | `100.00` deg | `0.00` deg | `0.00` deg | `178.12` |
| Best zero-side jump | `90.03` deg | `0.00` deg | `9.97` deg | `175.42` |
| Root on `(+1, -1)` | `74.28` deg | `14.74` deg | `10.98` deg | `171.02` |

At `clairautSin = 0.427295`, the three segments measure `87.86`, `54.20`, and `28.97`, summing to `171.02`.

## Code

Cancellation-free disk distance and single-branch chord length:

```nim
proc diskDistance(radiusOne, radiusTwo, deltaAngle: float64): float64 {.inline.} =
  let halfSin = sin(deltaAngle * 0.5)
  let radialDiff = radiusOne - radiusTwo
  sqrt(radialDiff * radialDiff + 4.0 * radiusOne * radiusTwo * halfSin * halfSin)
```

Single-branch chord length with the cancellation-free short chord formula:

```nim
proc branchChordLength(cylRadius, pointRadius: float64; branchSign: int; clairautSin: float64): float64 {.inline.} =
  let perpDist = cylRadius * clairautSin
  let rimLeg = sqrt(max(0.0, (cylRadius - perpDist) * (cylRadius + perpDist)))
  let pointLeg = sqrt(max(0.0, (pointRadius - perpDist) * (pointRadius + perpDist)))
  if branchSign < 0:
    let legSum = rimLeg + pointLeg
    if legSum <= 0.0:
      return 0.0
    return ((cylRadius - pointRadius) * (cylRadius + pointRadius)) / legSum
  return rimLeg + pointLeg
```

Clairaut angle residual and chord-plus-side length for cap-to-cap crossings:

```nim
proc topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle: float64;
                         signOne, signTwo: int; clairautSin: float64): float64 {.inline.} =
  let angOne = branchAngle(invRadiusOne, signOne, clairautSin)
  let angTwo = branchAngle(invRadiusTwo, signTwo, clairautSin)
  let sideAng = heightRatio * clairautSin / sideCosine(clairautSin)
  angOne + angTwo + sideAng - targetAngle

proc topToBottomLength(cylRadius, cylHeight, radiusOne, radiusTwo: float64;
                       signOne, signTwo: int; clairautSin: float64): float64 {.inline.} =
  branchChordLength(cylRadius, radiusOne, signOne, clairautSin) +
    branchChordLength(cylRadius, radiusTwo, signTwo, clairautSin) +
    cylHeight / sideCosine(clairautSin)
```

Multi-face dispatch including the side-to-side cap detour:

```nim
  if onSideOne and onSideTwo:
    let directSide = hypot(float64(hOne - hTwo), cylRadius * targetAngle)
    if directSide < bestLen:
      bestLen = directSide
    let minCapHeight = float64(min(hOne + hTwo, 2 * cylHeightInt - hOne - hTwo))
    let viaDisk = diskToSideDistance(cylRadius, cylRadius, minCapHeight, targetAngle)
    if viaDisk < bestLen:
      bestLen = viaDisk
  if (onTopOne and onBotTwo) or (onBotOne and onTopTwo):
    let cand = topToBottomDistance(cylRadius, cylHeight, radiusOne, radiusTwo, targetAngle)
    if cand < bestLen:
      bestLen = cand
```

## Complexity

Let `G = BranchGridSteps = 96` and `B = BisectSteps = 60`.
Each test case evaluates a fixed constant number of grids and bisections across the four branch sign pairs.

- Time per test case: `O(G + K * B)` for `K` grid brackets, bounded by a small constant.
- Total time for `T` test cases: `O(T * (G + K * B))` arithmetic work plus linear buffered input and output.
- Extra space: `O(1)` working memory for geometry, plus the input buffer and the `FlushBlockBytes` output buffer.
