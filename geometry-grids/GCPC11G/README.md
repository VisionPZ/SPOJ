# GCPC11G — Security Zone (SPOJ)

https://www.spoj.com/problems/GCPC11G/

## Problem

Each site contains `N` circles centered at integer coordinates `(x_i, y_i)` with integer radii `r_i`. Circles of different objects never overlap or touch. Find the shortest closed fence enclosing every circle inside one connected region.

Input begins with `C`, the number of test cases. Each case starts with `N`, followed by `N` lines holding `x_i`, `y_i`, and `r_i`. Output prints one line per case with the minimum fence length. An absolute or relative error up to `10^-7` passes.

The table lists the problem bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `C` | `0 <= C <= 100` |
| Circles per case `N` | `0 < N <= 25` |
| Coordinates `x_i`, `y_i` | `|x_i|, |y_i| <= 100` |
| Radius `r_i` | `0 < r_i <= 100` |
| Error tolerance | `<= 10^-7` absolute or relative |
| Time limit | `1802 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The sample input and output below follow the judge format verbatim.

```text
3
3
2 2 1
8 2 1
5 6 1
2
6 4 2
2 4 1
4
2 2 2
6 1 1
5 5 2
1 6 1
```

```text
22.2831853072
17.6761051635
25.4247779608
```

A single circle returns its circumference `2 * pi * r`. Multiple circles need the perimeter of their convex hull (the smallest convex shape covering all of them).

## Idea

Imagine spinning a straight ruler around the outside of coins lying flat on a table. At every compass angle, one coin stops the ruler farthest from the origin. The total perimeter equals the integral of that farthest distance over a full turn, a fact known as Cauchy's perimeter formula.

We drop any circle hidden inside another circle first. Next, we collect the compass angles where two circles tie for farthest. We sort those angles and add the exact integral of the winning circle on each gap, costing `O(N^3)` time per case.

Chaining tangent segments around a hull breaks easily on collinear triples or circles visited twice. Integrating the support function avoids chaining altogether and stays accurate even across zero-width ties.

## Why It Works

1. Any connected fence enclosing all circles has perimeter at least the perimeter of their convex hull.
2. In direction `theta`, circle `i` reaches distance `h_i(theta) = x_i cos(theta) + y_i sin(theta) + r_i` from the origin.
3. The convex hull's support function (farthest reach at angle `theta`) is `h(theta) = max_i h_i(theta)`.
4. Two distinct non-nested circles tie at most twice, where `(x_j - x_i) cos(theta) + (y_j - y_i) sin(theta) = r_i - r_j`.
5. Between consecutive tie angles `a` and `b`, the winning circle never changes, so the integral evaluates in closed form.
6. Rewriting `sin(b) - sin(a)` and `cos(a) - cos(b)` with `chordFactor = 2 * sin((b - a) / 2)` prevents rounding loss on narrow gaps.
7. Checking containment with integers (`diffX^2 + diffY^2 <= radDiff^2`) avoids floating-point drift before trigonometry starts.

The table maps each formula term to its geometric role.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `centerDist` | `sqrt(deltaX^2 + deltaY^2)` | Distance between two circle centers |
| `baseAngle` | `arctan2(deltaY, deltaX)` | Direction from the first center to the second |
| `spreadAngle` | `arccos((r_i - r_j) / centerDist)` | Half-angle between the two outer tie normals |
| `supportValue` | `x * cos(mid) + y * sin(mid) + r` | Farthest reach along the midpoint normal |
| `chordFactor` | `2 * sin(0.5 * span)` | Exact sine-difference factor for narrow intervals |
| Interval sum | `x * chordFactor * cos(mid) + y * chordFactor * sin(mid) + r * span` | Contribution of one winning circle on `[a, b]` |

Each gap contributes both its curved arc and its share of the straight tangent length automatically.

On sample case 2, the circles are `(6, 4, 2)` and `(2, 4, 1)`. We have `centerDist = 4`, `radiusDiff = 1`, `baseAngle = 3.1415926536`, and `spreadAngle = arccos(0.25) = 1.3181160717`. That gives two sorted tie angles: `1.8234765819` and `4.4597087252`.

The table traces both circular intervals for sample case 2.

| Interval | Winning circle | `span` | `midAngle` | `chordFactor` | Contribution |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `[1.8234765819, 4.4597087252]` | `(2, 4, 1)` | `2.6362321433` | `3.1415926536` | `1.9364916731` | `-1.2367512029` |
| `[4.4597087252, 8.1066618891]` | `(6, 4, 2)` | `3.6469531639` | `6.2831853072` | `1.9364916731` | `18.9128563664` |

Summing both rows gives `17.6761051635`, matching the sample to ten decimal places.

We clamp `cosRatio` to `[-1.0, 1.0]` before calling `arccos`. We also skip intervals with `span <= 1e-15` so duplicate tangents cost nothing.

## Code

Role: Read buffered integers quickly, including negative coordinates and arbitrary whitespace.

```nim
proc skipWhitespace(inputData: string, scanPos: var int) {.inline.} =
  while scanPos < inputData.len and ord(inputData[scanPos]) <= 32:
    inc scanPos

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  skipWhitespace(inputData, scanPos)
  var isNegative = false
  if scanPos < inputData.len:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0
  while scanPos < inputData.len:
    let digitValue = ord(inputData[scanPos]) - zeroDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10 + digitValue
    inc scanPos
  if isNegative:
    return -value
  return value
```

`skipWhitespace` advances past spaces, tabs, blank lines, and carriage returns. `nextInt` handles leading signs so negative coordinates stay intact. Each character is scanned once in `O(input bytes)`.

Role: Remove nested or duplicate circles using exact integer distances.

```nim
  var keptCount = 0
  for circleIndex in 0 ..< circleCount:
    var isContained = false
    for otherIndex in 0 ..< circleCount:
      if circleIndex == otherIndex:
        continue
      if radius[otherIndex] >= radius[circleIndex]:
        let diffX = centerX[circleIndex] - centerX[otherIndex]
        let diffY = centerY[circleIndex] - centerY[otherIndex]
        let radDiff = radius[otherIndex] - radius[circleIndex]
        if diffX * diffX + diffY * diffY <= radDiff * radDiff:
          if radius[otherIndex] > radius[circleIndex] or otherIndex < circleIndex:
            isContained = true
            break
    if not isContained:
      keptX[keptCount] = centerX[circleIndex]
      keptY[keptCount] = centerY[circleIndex]
      keptRadius[keptCount] = radius[circleIndex]
      inc keptCount
```

The nested check tests squared distances up to `80000`, so integers avoid rounding error. Tie-breaking by `otherIndex < circleIndex` keeps one copy of any identical circle. This phase takes `O(N^2)` time.

Role: Generate all pairwise tie angles where two outer circles share a supporting line.

```nim
  tangentAngles.setLen(0)
  for firstIndex in 0 ..< keptCount:
    for secondIndex in firstIndex + 1 ..< keptCount:
      let deltaX = float(keptX[secondIndex] - keptX[firstIndex])
      let deltaY = float(keptY[secondIndex] - keptY[firstIndex])
      let centerDist = sqrt(deltaX * deltaX + deltaY * deltaY)
      let radiusDiff = float(keptRadius[firstIndex] - keptRadius[secondIndex])
      if centerDist > abs(radiusDiff):
        let baseAngle = arctan2(deltaY, deltaX)
        var cosRatio = radiusDiff / centerDist
        if cosRatio > 1.0:
          cosRatio = 1.0
        elif cosRatio < -1.0:
          cosRatio = -1.0
        let spreadAngle = arccos(cosRatio)
        tangentAngles.add(wrapAngle(baseAngle - spreadAngle))
        tangentAngles.add(wrapAngle(baseAngle + spreadAngle))
```

Each unordered pair emits both intersection roots in `[0, 2 * pi)`. Clamping `cosRatio` guards `arccos` against tiny rounding overshoot near `+-1`. At most `N * (N - 1)` angles are stored in `O(N^2)` time.

Role: Sort tie angles and integrate the winning circle across every cyclic interval.

```nim
  tangentAngles.sort(system.cmp[float])
  var perimeter = 0.0
  let angleCount = tangentAngles.len
  for angleIndex in 0 ..< angleCount:
    let startAngle = tangentAngles[angleIndex]
    var endAngle = tangentAngles[0] + twoPi
    if angleIndex + 1 < angleCount:
      endAngle = tangentAngles[angleIndex + 1]
    let span = endAngle - startAngle
    if span <= minAngleSpan:
      continue
    let midAngle = startAngle + 0.5 * span
    let cosMid = cos(midAngle)
    let sinMid = sin(midAngle)
    var bestSupport = -1e300
    var bestIndex = 0
    for circleIndex in 0 ..< keptCount:
      let supportValue = float(keptX[circleIndex]) * cosMid + float(keptY[circleIndex]) * sinMid + float(keptRadius[circleIndex])
      if supportValue > bestSupport:
        bestSupport = supportValue
        bestIndex = circleIndex
    let chordFactor = 2.0 * sin(0.5 * span)
    perimeter += float(keptX[bestIndex]) * (chordFactor * cosMid) + float(keptY[bestIndex]) * (chordFactor * sinMid) + float(keptRadius[bestIndex]) * span
  return perimeter
```

The last interval wraps around to `tangentAngles[0] + twoPi` to close the full circle. Using `midAngle` evaluates the winning circle safely inside the open interval. Scanning `keptCount` circles across `O(N^2)` intervals gives `O(N^3)` worst-case time here.

Role: Read stdin in bulk, reuse fixed arrays across cases, and flush output in large blocks.

```nim
  var inputData = newStringOfCap(1 shl 16)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')
  var scanPos = 0
  skipWhitespace(inputData, scanPos)
  if scanPos >= inputData.len:
    return
  let caseCount = nextInt(inputData, scanPos)
  var centerX: array[maxCircles, int]
  var centerY: array[maxCircles, int]
  var radius: array[maxCircles, int]
  var keptX: array[maxCircles, int]
  var keptY: array[maxCircles, int]
  var keptRadius: array[maxCircles, int]
  var tangentAngles = newSeqOfCap[float](maxCircles * (maxCircles - 1))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    let circleCount = nextInt(inputData, scanPos)
    for circleIndex in 0 ..< circleCount:
      centerX[circleIndex] = nextInt(inputData, scanPos)
      centerY[circleIndex] = nextInt(inputData, scanPos)
      radius[circleIndex] = nextInt(inputData, scanPos)
    let perimeter = solveCase(
      circleCount,
      centerX,
      centerY,
      radius,
      keptX,
      keptY,
      keptRadius,
      tangentAngles
    )
    outputBuffer.add(formatFloat(perimeter, ffDecimal, 10))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

One buffer holds the input and another holds output up to `256 KiB` before flushing. Reusing `centerX`, `centerY`, `radius`, and `tangentAngles` eliminates per-case heap allocations. An empty input exits cleanly before reading `caseCount`.

## Complexity

The table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Containment filter | `O(N^2)` per case | `O(N)` |
| Tie angle generation | `O(N^2)` per case | `O(N^2)` |
| Sort tie angles | `O(N^2 log N)` per case | `O(N^2)` |
| Interval integration | `O(N^3)` per case | `O(1)` extra |
| Buffered output | `O(C)` | `O(1)` capped at `256 KiB` |
| Total | `O(C * N^3 + input bytes)` | `O(N^2 + input bytes)` |

At the bounds, `C * N^3` is at most `1,562,500` simple arithmetic steps. Sampling thousands of polygon points per circle loses both speed and precision compared to exact angular integration.

The whole solution runs well under one percent of the time limit with tiny memory use.
