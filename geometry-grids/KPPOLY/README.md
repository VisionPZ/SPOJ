# KPPOLY — Projections Of A Polygon (SPOJ)

<https://www.spoj.com/problems/KPPOLY/>

## Problem

A convex polygon is given with integer vertices. It can be rotated by any angle. For each rotation the polygon casts a projection on the X axis and one on the Y axis; the sum of the two projection lengths is what we score. Find the minimum and the maximum of that sum over all rotations.

Input is one polygon: N, then N vertex lines with Xi and Yi. Coordinates are integers with absolute value at most 10000, 3 ≤ N ≤ 100, and no three consecutive vertices are collinear. Print the minimum and the maximum, separated by a space; the judge accepts an error of 1e-6.

| item | bound |
|---|---|
| vertices N | 3 to 100 |
| coordinate | −10000 to 10000 |
| judge limit | 0.134 s, 1536 MB, 50000 B source |

Sample:

```
4
0 0
0 1
1 1
1 0
```

Output:

```
2 2.828427124
```

A unit square has sum 2 when its sides are axis aligned and 2√2 when turned 45 degrees.

## Idea

Think of turning a picture frame around a shape: the shadow on the floor and the shadow on the wall add up, and that total rises and falls as the frame turns. The width of a convex polygon in a direction is the gap between its two support lines there, and each support line touches one vertex.

A vertex stays the supporting one until the direction passes an edge direction, so the whole turn splits into a few arcs. On one arc both support vertices are fixed, and the sum becomes a plain wave `A cos θ + B sin θ` whose best and worst values are read off directly. Evaluating every arc boundary plus every wave peak gives the exact answer.

Sampling thousands of angles would only approximate it, and a rotation search over a fine grid would need millions of evaluations to reach 1e-6.

## Why It Works

1. The projection of the polygon on a direction `d` is the interval between `min p·d` and `max p·d`, so its length is `max − min`.
2. The maximum of a linear function over a polygon is reached at a vertex, and that vertex changes only when `d` is perpendicular to an edge.
3. The sum `W(θ) + W(θ + π/2)` has period π/2, so only angles in `[0, π/2)` matter.
4. Inside an arc with fixed supports `u` (for `d`) and `v` (for `d⊥`), the sum equals `(u.x + v.y) cos θ + (u.y − v.x) sin θ`.
5. A wave `A cos θ + B sin θ` has extremes `±√(A² + B²)` at `θ = atan2(B, A)` and that angle plus π.
6. Checking every arc endpoint and every wave extreme inside its arc covers all candidates, so the reported minimum and maximum are exact.

| term | meaning |
|---|---|
| `supportVector` | difference between the farthest and nearest vertex in a direction |
| `extentSum` | X width plus Y width at one angle |
| `critical` | edge angles folded into `[0, π/2)` |
| `coefficientA`, `coefficientB` | the wave of one arc |

A worked trace for the square:

| angle | X width | Y width | sum |
|---|---|---|---|
| 0 | 1 | 1 | 2 |
| π/8 | 1.3066 | 1.3066 | 2.6131 |
| π/4 | 1.4142 | 1.4142 | 2.8284 |

The endpoints give the minimum 2 and the peak of the wave gives 2√2.

## Code

**Integer scanner.** Reads the polygon from one buffered input.

```cpp
static int nextInt() {
  while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')
         && inputData[scanPos] != '-') {
    scanPos++;
  }
  int sign = 1;
  if (scanPos < inputData.size() && inputData[scanPos] == '-') {
    sign = -1;
    scanPos++;
  }
  int value = 0;
  while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    scanPos++;
  }
  return sign * value;
}
```

The scanner skips any whitespace and keeps the sign, so CRLF and tabs need no special path.

**Support vector.** The two extreme vertices in a direction give the width vector.

```cpp
static std::pair<double, double> supportVector(double angle) {
  const double dx = std::cos(angle);
  const double dy = std::sin(angle);
  double highest = -1e300, lowest = 1e300;
  double highX = 0, highY = 0, lowX = 0, lowY = 0;
  for (const Point &p : points) {
    const double projection = p.x * dx + p.y * dy;
    if (projection > highest) {
      highest = projection;
      highX = p.x;
      highY = p.y;
    }
    if (projection < lowest) {
      lowest = projection;
      lowX = p.x;
      lowY = p.y;
    }
  }
  return {highX - lowX, highY - lowY};
}
```

The width in that direction is the length of this vector, and the offset of the interval does not matter.

**Critical angles.** Every edge angle is folded into `[0, π/2)`, and the list is closed by the first angle plus π/2.

```cpp
  std::vector<double> critical;
  for (int i = 0; i < vertexCount; i++) {
    const int nxt = (i + 1) % vertexCount;
    const double dx = points[nxt].x - points[i].x;
    const double dy = points[nxt].y - points[i].y;
    double angle = std::atan2(dy, dx);
    angle = angle - std::floor(angle / halfPi) * halfPi;
    critical.push_back(angle);
  }
  std::sort(critical.begin(), critical.end());
  critical.push_back(critical[0] + halfPi);
```

Folding with `floor` keeps the angle in range even for negative directions, and sorting puts the arcs in order.

**Arc evaluation.** Each arc is checked at both ends and at the peak of its wave.

```cpp
  for (size_t index = 0; index + 1 < critical.size(); index++) {
    const double low = critical[index];
    const double high = critical[index + 1];
    consider(low);
    consider(high);
    const double middle = 0.5 * (low + high);
    const auto first = supportVector(middle);
    const auto second = supportVector(middle + halfPi);
    const double coefficientA = first.first + second.second;
    const double coefficientB = first.second - second.first;
    for (int turn = 0; turn <= 1; turn++) {
      double angle = std::atan2(coefficientB, coefficientA) + double(turn) * M_PI;
      while (angle < low) angle += M_PI;
      while (angle > high) angle -= M_PI;
      if (angle >= low && angle <= high) {
        const double value = coefficientA * std::cos(angle) + coefficientB * std::sin(angle);
        if (value < minimumValue) minimumValue = value;
        if (value > maximumValue) maximumValue = value;
      }
    }
  }
```

The supports are read at the arc midpoint, where no tie can occur, and the peak is pulled into the arc before it is used.

## Complexity

| phase | time | space |
|---|---|---|
| input | O(N) | O(N) points |
| critical angles | O(N log N) for the sort | O(N) |
| arc evaluation | O(N) arcs, O(N) per support scan | O(1) |
| output | O(1) | one buffer |

| measure | Big O |
|---|---|
| time | O(N²) |
| space | O(N) |

With N ≤ 100 the whole run is a few tens of thousands of operations. A fine-grid rotation search would need millions of samples to reach the same precision.
