# VHELSING - Van Helsing (SPOJ)

<https://www.spoj.com/problems/VHELSING/>

## Problem

Three infinitely long cylinders of radius R cross at right angles, one along each coordinate axis. Compute the volume shared by all three, the gunpowder magazine.

Input: one integer T, then T lines each holding an integer radius R. Output: one line per case with the shared volume printed to 4 decimals.

| item | bound |
|---|---|
| cases T | 1 to 100 |
| radius R | 0 to 100 |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
2
0
1
```

Output:

```
0.0000
4.6863
```

## Idea

The shared solid is a tricylinder, and symmetry makes its volume a fixed constant times R³. A point lies inside only when all three pairwise cylinders contain it, so the answer is V = 8(2−√2)R³ ≈ 4.6862915 R³. The program evaluates that closed form per case; numeric integration per case would cost many evaluations and still risk a wrong last digit.

## Why It Works

1. The three cylinders are x²+y²≤R², y²+z²≤R² and z²+x²≤R², and a point must satisfy all three.
2. At a fixed (x, y), the allowed height is |z| ≤ √(R² − max(x², y²)), so the vertical extent is 2√(R² − max(x², y²)).
3. Eight octants are symmetric. In one octant with x ≥ y, the height is √(R² − x²), and y runs from 0 to x while x ≤ R/√2, then from 0 to √(R² − x²).
4. Integrating gives V = 16 [ ∫₀^(R/√2) x√(R²−x²) dx + ∫_(R/√2)^R (R²−x²) dx ] = 16 R³ (1 − 1/√2) = 8(2−√2) R³.

| term | meaning |
|---|---|
| `8(2−√2)` | the tricylinder constant, about 4.6862915 |
| `R³` | cube of the radius |
| `8(2−√2)R³` | the shared volume |

Worked example, computed with the closed form:

| radius | volume |
|---|---|
| 1 | 4.6863 |
| 2 | 37.4903 |
| 3 | 126.5299 |

Doubling the radius multiplies the volume by eight, which matches the R³ term.

## Code

```cpp
  const double volumeFactor = 8.0 * (2.0 - std::sqrt(2.0));
```

The constant is computed once, before the case loop.

```cpp
    const double volume = volumeFactor * radius * radius * radius;
    std::printf("%.4f\n", volume);
```

Each case costs one cube and one formatted print.

```cpp
    if (std::scanf("%d", &radius) != 1) return 0;
```

A failed read ends the program cleanly instead of using a stale radius.

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |

A numeric integration per case would need many evaluations for the same 4 decimals, while the closed form needs one multiplication chain.
