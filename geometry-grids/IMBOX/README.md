# IMBOX - Iron Man and Boxes (SPOJ)

<https://www.spoj.com/problems/IMBOX/>

## Problem

N axis-aligned rectangular boxes are given by two opposite corners. No two boxes share edges, and boxes may be nested inside other boxes, but no two boxes partially overlap. A magnetic pulse aimed at one box has power equal to that box's area and destroys everything inside it. Find the minimum total power needed to destroy every box.

| item | bound |
|---|---|
| N | up to 100000 |
| each coordinate | -100000000 to 100000000 |

Sample:

```
3
0 0 2 2
-1 -1 4 4
5 5 8 8
```

Output:

```
34
```

## Idea

A box that is not inside any other box must be destroyed by a pulse aimed at itself, and one pulse at every such maximal box destroys all the nested boxes too. The answer is therefore the sum of the areas of the boxes that are contained in no other box. A left-to-right sweep over x decides containment: when a box opens, an already active box with `y1' <= y1` and `y2' >= y2` contains it, which a prefix maximum over compressed `y1` answers.

## Why It Works

1. Every pulse must be aimed at some box, and only a box containing a maximal box can destroy it, so each maximal box costs its own area at least once.
2. Every non-maximal box lies inside some maximal box, so pulsing all maximal boxes destroys all boxes.
3. Maximal boxes are pairwise disjoint, so their total area stays below the area of the coordinate square and fits in a signed 64-bit integer.
4. During the sweep a box is active exactly while its x-range covers the current event. If an active box has a y-range containing the opening box, the two overlap, and the no-partial-overlap guarantee forces one to contain the other; the active one cannot be inside the opening one, so it contains it.
5. The prefix maximum over active `y1 <= y1` returns the largest `y2`; a value at least `y2` is exactly the containment witness, and no witness can be missed.

| term | meaning |
|---|---|
| `total` | sum of the areas of maximal boxes |
| `best` | largest active `y2` among boxes with `y1 <= rectangle.y1` |

## Code

```cpp
  std::sort(events.begin(), events.end(), [](const Event &a, const Event &b) {
    if (a.x != b.x) return a.x < b.x;
    return a.kind < b.kind;
  });
```

```cpp
      if (best < rectangle.y2) {
        total += (rectangle.x2 - rectangle.x1) * (rectangle.y2 - rectangle.y1);
      }
```

```cpp
      while (left < right) {
        if (left & 1) {
          best = std::max(best, tree[static_cast<size_t>(left)]);
          left++;
        }
        if (right & 1) {
          right--;
          best = std::max(best, tree[static_cast<size_t>(right)]);
        }
        left >>= 1;
        right >>= 1;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting | O(N log N) | O(N) |
| sweep with segment tree | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
