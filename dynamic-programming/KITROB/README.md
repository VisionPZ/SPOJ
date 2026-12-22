# KITROB — Kitchen Robot (SPOJ)

<https://www.spoj.com/problems/KITROB/>

## Problem

A rectangular table holds a robot and some bottles. For each bottle the robot must walk to it, pick it up and carry it to the table edge before it can take the next one. Find the shortest total route length.

The input contract: the first line is T, the number of test cases. Each test case gives the table size `w l`, the bottle count n, n lines with bottle coordinates `xi yi`, and a final line `xr yr` for the robot start. The output is one line per test case with the shortest route length, accurate to an absolute error of `1e-6`.

| Item | Bound |
|---|---|
| Table size w, l | 2 to 1000 |
| Bottles n | 1 to 18 |
| Bottle and robot positions | strictly inside the table |
| Robot start | never on a bottle |
| Judge limit | 22.93 s, 1536 MB, 50000 B source |
| Answer accuracy | absolute error at most `1e-6` |

The sample input:

```
1
3 4
2
1 1
2 3
2 1
```

The sample output:

```
5.60555127546399
```

The judge accepts any number format within `1e-6`, so this program prints nine decimals.

## Idea

Think of a delivery rider who must carry every parcel to the street before returning for the next one. The rider's position is part of the state, so the right model is a shortest-path search over "which bottles are done" plus "which bottle is in hand".

This program uses the Held–Karp bitmask DP. A mask records the bottles already delivered, and one more index records the bottle currently held. Each transition costs one addition, so a case with n bottles costs `O(2^n * n^2)`.

The naive way tries every order of bottles, which is `n!` routes, and 18 bottles already means over six quadrillion orders.

The takeaway: when the state is a set plus a position, store the set as a bitmask and the position as an index.

## Why It Works

1. The robot holds at most one bottle, so between two picks it must reach the table edge and drop the held one.
2. The shortest path from bottle i to bottle j that touches the edge equals the shortest straight path from i to a mirrored copy of j across one of the four sides.
3. Each side gives a closed formula, so `betweenDist[i][j]` is a minimum of four square roots.
4. `routeCost[mask][last]` is the cheapest way to deliver exactly the bottles in `mask` and end at bottle `last`, holding it.
5. Extending a state with a new bottle adds `betweenDist[last][next]`, because the held bottle is dropped on the way.
6. The final answer adds `borderDist[last]`, the last drop to the nearest edge.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `startDist[i]` | straight distance from the robot start to bottle i |
| `borderDist[i]` | shortest distance from bottle i to any table edge |
| `betweenDist[i][j]` | shortest route from i to j that touches the edge |
| `viaLeft` | `sqrt((xi + xj)^2 + (yi - yj)^2)`, mirrored across x = 0 |
| `viaRight` | `sqrt((2w - xi - xj)^2 + (yi - yj)^2)`, mirrored across x = w |
| `viaBottom` | `sqrt((xi - xj)^2 + (yi + yj)^2)`, mirrored across y = 0 |
| `viaTop` | `sqrt((xi - xj)^2 + (2l - yi - yj)^2)`, mirrored across y = l |

A script trace for the statement sample:

```
table 3 x 4, bottles b0=(1,1), b1=(2,3), robot=(2,1)
start distances: b0=1.000000000 b1=2.000000000
border distances: b0=1.000000000 b1=1.000000000
between b0->b1 = 3.605551275
between b1->b0 = 3.605551275
route 0 then 1: 5.605551275
route 1 then 0: 6.605551275
```

The order b0 then b1 wins with 5.605551275, which matches the statement's 5.60555127546399.

## Code

**Input.** One bulk read, then a hand scanner.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

Every line becomes one buffer with a space separator. The read happens once, not per number.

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

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It allocates nothing.

**Distances.** Start and border distances come from the robot and table size.

```nim
  for i in 0..<bottleCount:
    let offsetX = bottleX[i] - robotX
    let offsetY = bottleY[i] - robotY
    startDist[i] = sqrt(offsetX * offsetX + offsetY * offsetY)
    borderDist[i] = min(min(bottleX[i], width - bottleX[i]),
                        min(bottleY[i], length - bottleY[i]))
```

`borderDist` is the distance to the nearest of the four walls, which is the cheapest final drop.

**Between bottles.** Each pair is measured through a mirrored copy across each side.

```nim
        let gapX = bottleX[i] - bottleX[j]
        let gapY = bottleY[i] - bottleY[j]
        let viaLeft = sqrt((bottleX[i] + bottleX[j]) * (bottleX[i] + bottleX[j]) + gapY * gapY)
        let viaRight = sqrt((2.0 * width - bottleX[i] - bottleX[j]) * (2.0 * width - bottleX[i] - bottleX[j]) + gapY * gapY)
        let viaBottom = sqrt(gapX * gapX + (bottleY[i] + bottleY[j]) * (bottleY[i] + bottleY[j]))
        let viaTop = sqrt(gapX * gapX + (2.0 * length - bottleY[i] - bottleY[j]) * (2.0 * length - bottleY[i] - bottleY[j]))
        betweenDist[i][j] = min(min(viaLeft, viaRight), min(viaBottom, viaTop))
```

The smallest of the four mirrored paths is the shortest route that touches the edge. A path that touches a corner is covered by two sides, so the minimum stays correct.

**DP setup.** The table has one slot per mask and held bottle.

```nim
  let fullMask = (1 shl bottleCount) - 1
  var routeCost = newSeq[float64]((1 shl bottleCount) * bottleCount)
  for position in 0..<routeCost.len:
    routeCost[position] = infinity
  for i in 0..<bottleCount:
    routeCost[(1 shl i) * bottleCount + i] = startDist[i]
```

A single-bottle mask starts at the robot distance. All other entries start at infinity.

**DP transitions.** Each state extends with one unvisited bottle.

```nim
  for mask in 1..fullMask:
    for i in 0..<bottleCount:
      if ((mask shr i) and 1) == 1:
        let currentCost = routeCost[mask * bottleCount + i]
        if currentCost < infinity:
          for j in 0..<bottleCount:
            if ((mask shr j) and 1) == 0:
              let nextMask = mask or (1 shl j)
              let candidate = currentCost + betweenDist[i][j]
              let position = nextMask * bottleCount + j
              if candidate < routeCost[position]:
                routeCost[position] = candidate
```

The inner pair runs only for a held bottle inside the mask and a target outside it. That is `n(n-1)2^(n-2)` relaxations in total.

**Answer and output.** Close every full mask with a final drop.

```nim
  var answer = infinity
  for i in 0..<bottleCount:
    let candidate = routeCost[fullMask * bottleCount + i] + borderDist[i]
    if candidate < answer:
      answer = candidate
  outputBuffer.add formatFloat(answer, ffDecimal, decimals)
  outputBuffer.add '\n'
```

One buffer collects all lines and a single write flushes it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Distances | `O(n^2)` | `O(n^2)` |
| DP | `O(2^n * n^2)` | `O(2^n * n)` |
| Output | `O(cases)` | `O(cases)` |

| Measure | Big O |
|---|---|
| Time per case | `O(2^n * n^2)` |
| Space per case | `O(2^n * n)` doubles, about 37 MB at n = 18 |
| Total time | `O(sum over cases of 2^n * n^2)` |

The DP table dominates memory, and the `n!` route enumeration is the slow alternative it replaces.
