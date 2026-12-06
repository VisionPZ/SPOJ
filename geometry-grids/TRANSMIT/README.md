# TRANSMIT — Transmitters (SPOJ)

https://www.spoj.com/problems/TRANSMIT

## Problem

A shielded transmitter broadcasts in a semicircle of radius r. Given the transmitter's location and a set of points, find the largest number of points that can be covered by rotating the semicircle. Points on the boundary of the semicircle count as covered.

**Input:** one or more test cases. Each case begins with `tx ty r` (transmitter coordinates and radius). A negative radius signals the end. The next line gives the number of points N, followed by N lines of `x y`. Coordinates are integers 0–1000. Radius is a positive real. N is 1–150, all points unique and distinct from the transmitter.

**Output:** one integer per test case: the maximum number of points a semicircle can cover.

| Constraint | Value |
|---|---|
| Points per case | 1–150 |
| Coordinate range | 0–1000 |
| Time limit | 1 s |
| Memory limit | 1536 MB |

### Sample

Input:
```
25 25 3.5
7
25 28
23 27
27 27
24 23
26 23
24 29
26 29
350 200 2.0
5
350 202
350 199
350 198
348 200
352 200
995 995 10.0
4
1000 1000
999 998
990 992
1000 999
100 100 -2.5
```

Output:
```
3
4
4
```

## Idea

Rotate the semicircle like a flashlight beam. Only the angular position matters, and the beam covers exactly 180 degrees. The optimum is always achieved when one point sits on the semicircle's straight boundary edge, since rotating the beam past a point changes the count only when the boundary sweeps across that point.

Sort the points by their angle from the transmitter. Duplicate the list shifted by 2π to handle the circular wrap-around. Slide a window of width π across the sorted angles and track the longest window. The window counts how many points fit into one semicircle. Each point defines the starting edge of the window, and the window advances monotonically, so the total cost is O(N log N) per transmitter after the O(N) filter for points within the radius.

## Why It Works

1. A semicircle centered at T is the set of points with distance ≤ r from T and angle within a half-turn of some direction θ. Sweeping θ past a point P changes P's membership only when the boundary (a line through T) crosses P.
2. Therefore the optimal boundary line passes through at least one point. Only N distinct angular positions need checking — one for each point's angle.
3. Sorting and doubling the sorted angles turns the circular sweep into a linear sliding window. The window `[angles[left], angles[left] + π]` represents one semicircle candidate. The maximum window length equals the answer.

### Worked example (sample, first case)

Transmitter at (25,25), r = 3.5. Points within radius: 5 points.

| Point | Vector from T | Angle (rad) |
|---|---|---|
| (26,23) | (1,-2) | -1.107 |
| (24,23) | (-1,-2) | -2.034 |
| (23,27) | (-2,2) | 2.356 |
| (27,27) | (2,2) | 0.785 |
| (25,28) | (0,3) | 1.571 |

Sorted angles (rad): −2.034, −1.107, 0.785, 1.571, 2.356.

Doubled: same plus each + 2π = 4.249, 5.176, 7.068, 7.854, 8.639.

Window test (left = sorted index, right = first angle exceeding left + π):

| Left | left angle | right stops at | count | semicircle covers |
|---|---|---|---|---|
| 0 | −2.034 | 0.785 | 3 | (24,23), (26,23), (27,27) |
| 1 | −1.107 | 1.571 + ε | 3 | (26,23), (27,27), (25,28) |
| 2 | 0.785 | 4.249 | 3 | (27,27), (25,28), (23,27) |
| 3 | 1.571 | 5.176 | 2 | (25,28), (23,27) |
| 4 | 2.356 | 5.176 | 2 | (23,27), (24,23) |

Maximum window length = 3. Output: 3. Matching the sample.

## Code

```cpp
#include <cstdio>
#include <cmath>
#include <string>
#include <vector>
#include <algorithm>

struct Point {
  int xCoord, yCoord;
};
```

Point pair. Coordinates are read as integers directly from the input.

```cpp
static double squareDistance(int tx, int ty, const Point &pt) {
  double dx = static_cast<double>(tx - pt.xCoord);
  double dy = static_cast<double>(ty - pt.yCoord);
  return dx * dx + dy * dy;
}
```

Squared Euclidean distance. Compared against `r²` with a small epsilon for boundary points.

```cpp
int main() {
  int tx, ty;
  double radius;
  char line[256];
  std::string outputBuffer;

  while (true) {
    if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
    if (std::sscanf(line, "%d %d %lf", &tx, &ty, &radius) < 3) break;
    if (radius < 0) break;
```

Read one test case at a time with fgets + sscanf. The loop ends when a negative radius appears.

```cpp
    if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
    int pointCount;
    std::sscanf(line, "%d", &pointCount);

    std::vector<Point> points;
    points.reserve(pointCount);
    double radiusSq = radius * radius;

    for (int i = 0; i < pointCount; ++i) {
      if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
      int px, py;
      std::sscanf(line, "%d %d", &px, &py);
      Point pt = {px, py};
      if (squareDistance(tx, ty, pt) <= radiusSq + 1e-9) {
        points.push_back(pt);
      }
    }
```

Read all points, keep only those within the circle. Points outside the radius can never be covered.

```cpp
    int withinCount = static_cast<int>(points.size());
    if (withinCount == 0) {
      outputBuffer.push_back('0');
      outputBuffer.push_back('\n');
      if (outputBuffer.size() >= 131072) {
        std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
      }
      continue;
    }
```

Edge case: no points within range. Answer is 0, output immediately.

```cpp
    std::vector<double> angles;
    angles.reserve(withinCount * 2);
    for (int i = 0; i < withinCount; ++i) {
      double angle = std::atan2(
        static_cast<double>(points[i].yCoord - ty),
        static_cast<double>(points[i].xCoord - tx));
      angles.push_back(angle);
      angles.push_back(angle + 2.0 * M_PI);
    }

    std::sort(angles.begin(), angles.end());
```

Compute angle of each point relative to the transmitter. Duplicate with a 2π offset so the sliding window can cross the 360° wrap-around. Sort all 2N angles.

```cpp
    int maxPoints = 0;
    int rightIndex = 0;
    for (int leftIndex = 0; leftIndex < withinCount; ++leftIndex) {
      while (rightIndex < static_cast<int>(angles.size()) &&
             angles[rightIndex] - angles[leftIndex] <= M_PI + 1e-9) {
        ++rightIndex;
      }
      int currentCount = rightIndex - leftIndex;
      if (currentCount > maxPoints) {
        maxPoints = currentCount;
      }
    }
```

Sliding window over the doubled angle list. `rightIndex` advances monotonically, so the `while` loop runs at most 2N steps total. The condition `angles[right] - angles[left] ≤ π` checks whether the point at `right` fits in the semicircle starting at `left`. Epsilon handles floating point for points 180° apart.

```cpp
    char numBuf[16];
    int numLen = std::sprintf(numBuf, "%d\n", maxPoints);
    outputBuffer.append(numBuf, numLen);

    if (outputBuffer.size() >= 131072) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }

  return 0;
}
```

Buffer each output integer into a string. Flush in 128 KiB blocks to keep write overhead low. A final flush writes remaining bytes.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(N) | O(N) |
| Filter by radius | O(N) | O(N) |
| Compute and sort angles | O(N log N) | O(N) |
| Sliding window | O(N) | O(N) |
| Write output | O(1) per integer | O(1) |

**Total:** O(N log N) per transmitter, O(N) memory for the angle list. For N ≤ 150, the sort is the dominant cost at roughly 150 log 150 ≈ 1100 comparisons per case. A naive O(N²) check that tests every possible diameter line through a point would also fit N ≤ 150, but the sliding window scales effortlessly to thousands of transmitters in a single run.