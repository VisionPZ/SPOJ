# ADV04D — UFO (SPOJ)

<https://www.spoj.com/problems/ADV04D/>

## Problem

A round UFO of radius r flies its center from A to B while a radar at C with range R watches. The radar sees the UFO when any part of the disc is within R of C, so the center must keep more than R + r away from C. Print the shortest possible path length.

Input starts with T, then T lines of eight integers `xA yA xB yB xC yC r R`. Output is one real number per case, the shortest path, with two decimals.

| Item | Bound |
|---|---|
| Cases T | 1 to 1000 |
| Coordinates | -1000 to 1000 |
| Radii r, R | -1000 to 1000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The radii enter only as the sum r + R, so every case fits comfortably in 64-bit arithmetic.

The sample input:

```
1
0 0 8 0 4 0 1 1
```

The sample output:

```
9.02
```

## Idea

The radar and the UFO's own size merge into one bigger circle. Shrink the UFO to a point and grow the radar to radius r + R. The task becomes the shortest taut string from A to B around that one forbidden disc.

Picture a rubber band stretched between two pegs with a round post in the way. The band runs straight, hugs the post along an arc, and runs straight again. Nothing else can be shorter.

If the segment AB misses the disc, the answer is simply the distance AB. Otherwise the band leaves A along a tangent, follows the circle, and leaves along a tangent to B. Each tangent has length sqrt(d^2 - rho^2) for center distance d and disc radius rho. The arc angle is the angle ACB minus the two tangent angles.

A naive solver samples many points on the circle and runs Dijkstra per case. That costs O(grid^2) per case and is still approximate. The tangent formula costs O(1) per case and is exact.

Takeaway: around a circle, the shortest path is two tangents plus one arc.

## Why It Works

1. The radar detects the disc when the center is within R + r of C, so the center avoids one circle of radius rho = R + r.
2. A shortest path around a convex obstacle is straight away from it and taut along it: tangent, arc, tangent.
3. The tangent length from a point P is sqrt(|PC|^2 - rho^2), from the right triangle at the tangent point.
4. The angle between CP and its tangent is acos(rho / |PC|), so the arc is the angle ACB minus both tangent angles.
5. When AB misses the disc, the straight segment is legal and is the global minimum.
6. The arc angle is at most pi, since angle ACB is at most pi and both tangent angles are positive.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `dangerRadius` | r + R, the combined forbidden radius |
| `distA` | distance from C to A |
| `angleAtC` | angle between CA and CB, via arctan2 |
| `alphaA` | acos(dangerRadius / distA), the tangent angle at A |
| `tangentA` | sqrt(distA^2 - dangerRadius^2) |
| `nearArc` | angleAtC - alphaA - alphaB |

The table names each quantity used by the detour formula.

A script trace for the sample:

```
A=(0,0) B=(8,0) C=(4,0) r=1 R=1
dangerRadius = r + R = 2
straight |AB| = 8.0000
closest approach of AB to C = 0.0000 <= 2: detour needed
distA = 4.0000  distB = 4.0000
angleAtC = 180.00 deg
alphaA = 60.00 deg  alphaB = 60.00 deg
tangentA = 3.4641  tangentB = 3.4641
arc = 60.0000 deg = 1.0472 rad
path = 3.4641 + 3.4641 + 2 * 1.0472 = 9.0226
printed: 9.02
```

The trace shows the arc of one sixth of a turn, and the rounded total is the sample answer.

## Code

**Bulk input.** The program reads the whole stream once.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '
```

One buffer holds the input, and every line is joined with a space. Any whitespace then separates tokens.

**Integer scanner.** A hand scanner walks the buffer by index.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

The scanner handles negative coordinates, skips any separator, and allocates nothing per token.

**Closest approach.** The segment AB is tested against the forbidden disc.

```nim
    let segmentLengthSq = vx * vx + vy * vy
    var closestParam = 0.0
    if segmentLengthSq > 0.0:
      closestParam = (-(ax) * vx + (-(ay)) * vy) / segmentLengthSq
      if closestParam < 0.0: closestParam = 0.0
      elif closestParam > 1.0: closestParam = 1.0
    let closestX = ax + closestParam * vx
    let closestY = ay + closestParam * vy
    let closestDistance = sqrt(closestX * closestX + closestY * closestY)
    if closestDistance <= dangerRadius:
```

The clamped parameter keeps the foot on the segment. A distance above the disc radius means the straight line is safe.

**Tangents and arc.** The detour length is two tangents plus one arc.

```nim
      var crossValue = ax * by - ay * bx
      if crossValue < 0.0:
        crossValue = -crossValue
      if crossValue == 0.0:
        crossValue = 0.0
      let angleAtC = arctan2(crossValue, ax * bx + ay * by)
      let alphaA = arccos(min(1.0, dangerRadius / distA))
      let alphaB = arccos(min(1.0, dangerRadius / distB))
      let tangentA = sqrt(max(0.0, distA * distA - dangerRadius * dangerRadius))
      let tangentB = sqrt(max(0.0, distB * distB - dangerRadius * dangerRadius))
      var nearArc = angleAtC - alphaA - alphaB
      if nearArc < 0.0: nearArc = 0.0
      var farArc = 2.0 * PI - angleAtC - alphaA - alphaB
      if farArc < 0.0: farArc = 0.0
      shortestPath = tangentA + tangentB + dangerRadius * min(nearArc, farArc)
```

The zero normalization matters on Nim 0.19.4: the absolute value of negative zero stays negative zero, so `arctan2` would return minus pi instead of pi. The arc is clamped at zero for the tangent case.

**Output.** One decimal line per case, written once.

```nim
  outputBuffer.add formatFloat(shortestPath, ffDecimal, 2)
  outputBuffer.add '\n'
stdout.write outputBuffer
```

`formatFloat` with `ffDecimal` gives exactly two decimals. The single final write flushes the whole buffer.

## Complexity

Every phase is linear in the bytes read or written.

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Each case | O(1) | O(1) |
| Output | O(T) | O(T) buffered |

The per-case work is a fixed number of square roots and trigonometric calls.

| Measure | Big O |
|---|---|
| Time | O(total input) |
| Space | O(total input) |

A grid sampler with Dijkstra per case is O(grid^2) and approximate, while the closed form is exact and constant time per case.
