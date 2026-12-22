# COLDIAM — Collect Diamonds (SPOJ)

<https://www.spoj.com/problems/COLDIAM/>

## Problem

Misty must encircle every diamond on the floor with one gold chain, and diamonds that lie on the chain count as collected. The task is the shortest possible chain. In other words, given n points in the plane, find the smallest circle that contains all of them. Output its circumference, rounded to two decimals.

Input holds the diamond count on the first line, then one line per diamond with two integers x and y. Output is a single number with two decimals.

| Item | Bound |
|---|---|
| Diamonds | 1 ≤ n ≤ 1000 |
| Coordinates | 0 ≤ x, y ≤ 1000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The point count drives the design: a cubic scan over triples is too slow at 1000.

The sample input:

```
4
1 0
0 1
1 1
0 0
```

The sample output:

```
4.44
```

## Idea

The shortest chain is the smallest circle covering all diamonds. Such a circle is pinned by at most three diamonds on its rim. Picture a hula hoop that shrinks until it grips the outermost diamonds.

The program uses Welzl's randomized incremental algorithm. It shuffles the diamonds, then inserts them one at a time. A diamond inside the current circle costs one distance check. A diamond outside forces a new circle through it. Two inner rebuild loops do the same for a second and a third boundary diamond. Each insertion costs `O(1)` expected work.

The naive alternative tries every pair and triple of diamonds as a candidate circle and checks the rest against it. That is `O(n^3)` or worse, about a billion checks at n = 1000. The random order keeps rebuilds rare, so the full run stays linear in expectation.

The takeaway: shrink a circle around the points and rebuild through the few points that poke out.

## Why It Works

1. The smallest enclosing circle is unique. Two distinct minimal circles would leave a lens that holds a smaller circle covering the same points.
2. At the optimum, either two diamonds sit on a diameter or three sit on the rim. The center minimizes the largest distance to a diamond.
3. If a diamond lies outside the current circle, every smaller circle covering the points seen so far must pass through it. So the rebuild through it is safe.
4. The same argument holds for the second and third boundary diamonds. The exact circle through two points is their midpoint circle, and through three points it is the circumcircle.
5. A random insertion order makes an escaping point rare. The expected number of rebuilds over all insertions is linear.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `encloses` | squared-distance test with a small tolerance |
| `diameterCircle` | circle with the segment between two diamonds as diameter |
| `boundaryCircle` | circumcircle through three diamonds |
| `farthestPairCircle` | fallback for three collinear diamonds |
| `shuffleState` | seed of the fixed pseudo-random order |

The table names the pieces of the search.

A script trace for the diamonds (0,0), (2,0), (1,2):

```
insertion order [(0, 0), (2, 0), (1, 2)]
start: circle at (0, 0), radius 0.000000
insert (2, 0): 2.000000 away > 0.000000 -> rebuild
  circle at (2, 0), radius 0.000000
  boundary (0, 0): diameter circle center (1.000, 0.000) radius 1.000000
insert (1, 2): 2.000000 away > 1.000000 -> rebuild
  circle at (1, 2), radius 0.000000
  boundary (0, 0): diameter circle center (0.500, 1.000) radius 1.118034
  boundary (2, 0): diameter circle center (1.500, 1.000) radius 1.118034
    boundary (0, 0): 1.802776 away > 1.118034 -> rebuild
      circumcircle center (1.000, 0.750) radius 1.250000
answer: radius 1.250000, circumference 7.853982 -> 7.85
```

The last rebuild is the triple case: no circle through the first pair covers the third diamond.

## Code

**Reading the input.** All bytes land in one buffer, then a hand scanner walks it.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The stream is read once, so spaces, tabs, CRLF and blank lines all work. The scanner costs one pass over the bytes.

**Circle test and the two-point circle.** Squared distances avoid a square root in the hot test.

```nim
proc encloses(circle: ChainCircle, diamond: Diamond): bool =
  if circle.radius < 0.0:
    return false
  let deltaX = diamond.x - circle.centerX
  let deltaY = diamond.y - circle.centerY
  deltaX * deltaX + deltaY * deltaY <= circle.radius * circle.radius + 1e-7

proc diameterCircle(first, second: Diamond): ChainCircle =
  result.centerX = (first.x + second.x) / 2.0
  result.centerY = (first.y + second.y) / 2.0
  let deltaX = first.x - second.x
  let deltaY = first.y - second.y
  result.radius = sqrt(deltaX * deltaX + deltaY * deltaY) / 2.0
```

The negative radius marks the empty start. The diameter circle is exact for two boundary diamonds.

**The three-point circle.** A near-zero determinant means the three diamonds are collinear.

```nim
  let determinant = 2.0 * (firstX * (secondY - thirdY) + secondX * (thirdY - firstY) + thirdX * (firstY - secondY))
  if abs(determinant) < 1e-12:
    return farthestPairCircle(first, second, third)
```

The determinant is twice the signed triangle area. For collinear points the farthest pair gives the true circle.

**Random order.** A fixed-seed generator keeps runs reproducible.

```nim
var shuffleState = 123456789'u64
proc nextShuffleValue(): uint64 =
  shuffleState = shuffleState * 6364136223846793005'u64 + 1442695040888963407'u64
  shuffleState

for index in countdown(diamondCount - 1, 1):
  let swapIndex = int(nextShuffleValue() mod uint64(index + 1))
  swap(diamonds[index], diamonds[swapIndex])
```

This is Fisher-Yates. The bound `index + 1` keeps every permutation equally likely. A deterministic seed still gives the expected linear bound.

**The incremental search.** Three nested loops, but a level restarts only when a diamond escapes.

```nim
var chain = ChainCircle(centerX: 0.0, centerY: 0.0, radius: -1.0)
for outerIndex in 0..<diamondCount:
  if not encloses(chain, diamonds[outerIndex]):
    chain = ChainCircle(centerX: diamonds[outerIndex].x, centerY: diamonds[outerIndex].y, radius: 0.0)
    for middleIndex in 0..<outerIndex:
      if not encloses(chain, diamonds[middleIndex]):
        chain = diameterCircle(diamonds[outerIndex], diamonds[middleIndex])
        for innerIndex in 0..<middleIndex:
          if not encloses(chain, diamonds[innerIndex]):
            chain = boundaryCircle(diamonds[outerIndex], diamonds[middleIndex], diamonds[innerIndex])
```

The outer bound is the diamond count. Each escape rebuilds through the escaping diamond.

**Output.** Two decimals and one newline.

```nim
stdout.write formatFloat(chain.radius * 2.0 * PI, ffDecimal, 2)
stdout.write '\n'
```

`formatFloat` rounds the double to the nearest two-decimal text, and one write flushes the line.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Shuffle | `O(n)` | `O(1)` extra |
| Search | `O(n)` expected | `O(n)` |
| Output | `O(1)` | `O(1)` |

Every phase is linear or constant except the rare rebuilds.

| Measure | Big O |
|---|---|
| Time | `O(n)` expected, `O(n^3)` worst case |
| Space | `O(n)` |

The triple loop can touch a cubic number of circles in the worst order. A random order makes that case vanishingly unlikely, while the naive all-triples scan is cubic on every input.
