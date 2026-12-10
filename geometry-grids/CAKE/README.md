# CAKE — Birthday Cake (SPOJ)

<https://www.spoj.com/problems/CAKE/>

## Problem

A cake is a tower of M cylinders with integer heights and radii, strictly decreasing from bottom to top in both, and total volume N times pi. Minimize the exposed surface area, excluding the underside of the lowest cylinder. Print the minimum area divided by pi.

Input is T cases, each N then M. Output one integer per case.

| item | bound |
|---|---|
| volume N | up to 10000 |
| layers M | up to 10 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
100
2
```

Output:

```
68
```

## Idea

Depth-first search over layers from bottom to top, choosing each radius and height smaller than the one below. The exposed area is the bottom radius squared (the top rings telescope to one disk) plus twice `r*h` per layer. Three lower bounds prune the tree: the minimum volume and side area of the remaining layers, and the fact that the remaining side area is at least twice the remaining volume divided by the largest allowed radius.

## Why It Works

1. The horizontal exposed faces telescope: annuli between consecutive cylinders sum to the bottom disk, so the area is `r1^2 + 2 sum r_i h_i`.
2. The volume is `sum r_i^2 h_i`, so a partial cake can only finish if the remaining volume is between the minimum and what the remaining layers can hold.
3. With radii strictly below `maxRadius`, each layer's side area `2 r h` is at least `2 r^2 h / maxRadius`, so the remaining side area is at least `2 * remainingVolume / maxRadius`.
4. The smallest possible remaining layers have radii and heights 1..k, giving the precomputed `minimumVolume` and `minimumSide` bounds.
5. Every valid cake is enumerated, so the smallest complete area found is the optimum.

| term | meaning |
|---|---|
| `remaining` | layers still to place |
| `volumeLeft` | volume not yet used |
| `area` | exposed area so far |
| `maxRadius`, `maxHeight` | upper limits from the layer below |
| `minimumVolume[k]`, `minimumSide[k]` | sums of `j^3` and `2 j^2` for j up to k |

## Code

**Precomputed lower bounds.** The k smallest stacked layers have radii and heights 1 to k.

```cpp
  for (int count = 1; count <= 10; count++) {
    minimumVolume[count] = minimumVolume[count - 1] + count * count * count;
    minimumSide[count] = minimumSide[count - 1] + 2 * count * count;
  }
```

**Branch and bound.** Three bounds cut a branch before it is expanded.

```cpp
  if (volumeLeft < minimumVolume[remaining]) return;
  if (area + minimumSide[remaining] >= best) return;
  if (2 * volumeLeft / maxRadius + area >= best) return;
  const int radiusLimit = std::min(
      maxRadius - 1, static_cast<int>(std::sqrt(static_cast<double>(volumeLeft))));
  for (int radius = radiusLimit; radius >= remaining; radius--) {
    const int baseArea = (remaining == layerCount) ? radius * radius : 0;
    const int heightLimit = std::min(maxHeight - 1, volumeLeft / (radius * radius));
    for (int height = heightLimit; height >= remaining; height--) {
      search(remaining - 1, volumeLeft - radius * radius * height,
             area + baseArea + 2 * radius * height, radius, height);
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| search | exponential in M, pruned | O(M) |

| measure | Big O |
|---|---|
| time | O(search tree), cut by the three bounds |
| space | O(M) recursion |

M is at most 10 and the bounds keep the tree small even at N = 10000.
