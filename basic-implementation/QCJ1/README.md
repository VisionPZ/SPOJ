# QCJ1 - Robot's task (SPOJ)

<https://www.spoj.com/problems/QCJ1/>

## Problem

A terrain is drawn with `'/'`, `'\'`, `'_'` and spaces. A robot starts at the
bottom-left corner, walks the drawn path and stops at the bottom-right corner,
which is at the same level. For every step it reports the total walk distance
and the runs of ascents, descents and horizontal moves.

| item | bound |
|---|---|
| terrain lines N | 1 to 19 |
| line width | up to 200 |
| path characters | up to 200 |

Sample:

```
3

  /\
 /  \
/    \
```

Output:

```
Total Walk Distance = 6
Up 3 steps
Down 3 steps
```

## Idea

Every terrain character is one unit edge of a single polyline. Turn the picture
into a graph of grid points, find its two degree-1 endpoints, start at the
bottom one (largest row, smallest column) and walk the chain to its other end.
Then merge equal consecutive moves into runs.

## Why It Works

1. `'/'` joins `(r+1,c)` with `(r,c+1)`, `'\'` joins `(r,c)` with `(r+1,c+1)` and `'_'` joins `(r+1,c)` with `(r+1,c+1)`, so each character is exactly one unit edge.
2. The terrain is one chain: interior points have two edges and only the two corners have one, so the walk from a corner visits every edge exactly once.
3. The bottom-left corner is the degree-1 point with the largest row, breaking ties by the smallest column, which is where the robot is guaranteed to start.
4. The number of visited edges is the total walk distance, and each maximal run of `'/'`, `'\'` or `'_'` is exactly one `Up`, `Down` or `Walk` line of the output.

| term | meaning |
|---|---|
| `stride` | row width used to number grid points |
| `steps` | visited edge kinds in walking order |

## Code

```cpp
      if (ch == '/') {
        a = (r + 1) * stride + c;
        b = r * stride + c + 1;
      } else if (ch == '\\') {
        a = r * stride + c;
        b = (r + 1) * stride + c + 1;
      } else if (ch == '_') {
        a = (r + 1) * stride + c;
        b = (r + 1) * stride + c + 1;
      } else {
        continue;
      }
```

```cpp
  for (int i = 0; i < (int)steps.size();) {
    int j = i;
    while (j < (int)steps.size() && steps[j] == steps[i]) j++;
    const char *name = steps[i] == 'U' ? "Up" : steps[i] == 'D' ? "Down" : "Walk";
    std::printf("%s %d steps\n", name, j - i);
    i = j;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| build graph | O(N·W) | O(N·W) |
| walk and group | O(K) | O(K) |

| measure | Big O |
|---|---|
| time | linear in the grid size |
| space | linear in the grid size |

Here N ≤ 19 lines, W ≤ 200 columns and K ≤ 200 path characters.
