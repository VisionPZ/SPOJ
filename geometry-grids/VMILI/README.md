# VMILI - Military Story (SPOJ)

<https://www.spoj.com/problems/VMILI/>

## Problem

N poles are given in the plane. Fences are closed non-self-crossing polygons whose vertices are poles, they are nested one inside another, and no two fences share a point. Maximize the number of fences.

| item | bound |
|---|---|
| N | 3 to 4000 |
| x, y | 0 to 10000 |
| distinct poles | no two share a position |

Sample:

```
4
100 100
200 100
100 200
300 300
```

Output:

```
1
```

## Idea

Repeatedly peel the convex hull of the remaining poles, where a peeled hull keeps only the true extreme vertices: a pole lying in the middle of a hull edge is left for the next layer. Every peeled hull with at least three vertices is one fence, and a hull with fewer than three extreme vertices means everything left is collinear, so peeling stops. The number of peeled non-degenerate hulls is the answer.

## Why It Works

1. Take any family of k nested fences and its outermost fence F. A convex-hull vertex h of the whole set cannot lie strictly inside F: F is contained in the hull of the other poles, and h is not.
2. So h is either a vertex of F or outside it, and no vertex of an inner fence is extreme. Removing the hull vertices leaves the k-1 inner fences untouched.
3. By induction the peeled layers number at least k; conversely the peeled hulls themselves are nested convex polygons, so the count is exactly the maximum.
4. A layer with fewer than three extreme vertices is a segment, and all remaining poles are collinear, so no fence with non-zero area can be built from them.

| term | meaning |
|---|---|
| `hull` | extreme vertices of the current convex hull |
| `fences` | non-degenerate layers peeled so far |

## Code

```cpp
    for (int index : order) {
      while (hull.size() >= 2 &&
             cross(poles[hull[hull.size() - 2]], poles[hull.back()], poles[index]) <= 0) {
        hull.pop_back();
      }
      hull.push_back(index);
    }
```

```cpp
    if (hull.size() < 3) break;
    fences++;
    for (int index : hull) alive[index] = 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one peeling pass | O(N) over the sorted order | O(N) |
| all passes | O(N^2) worst case | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in N |
| space | linear in N |
