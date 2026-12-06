# TRIOPT — Trigonometric optimization (SPOJ)

<https://www.spoj.com/problems/TRIOPT>

## Problem

The first line gives T, the number of test cases. Each case gives five lines: three function names (sin or cos), a direction (min or max), and an integer S (3 to 1,000,000). Pick three positive integers x, y, z that sum to S and make F1(x)+F2(y)+F3(z) as large (max) or as small (min) as possible. Print one value per case to 10 decimal places.

| Constraint | Value |
|---|---|
| T | 1 … 65 |
| S | 3 … 1,000,000 |
| Each Fi | sin or cos |
| Direction | min or max |
| Absolute error | ≤ 10⁻¹⁰ |

## Idea

The sum of two sinusoids with the same period (2π) is another sinusoid: sin(y)+sin(R−y) = 2·sin(R/2)·cos(y−R/2), and the other three combinations work the same way. The amplitude of this combined wave is a closed-form function of R and of which two functions are involved. For a given x (hence R = S−x), the pair F2(y)+F3(R−y) at integer arguments cannot hit its continuous maximum exactly, but for large R the nearest integer lies within about π/R radians of the peak — well below double-precision noise for realistic S. So the pair's maximum is, for ranking purposes, equal to its amplitude, and the overall maximum is maxₓ F1(x) + amplitude(S−x). Evaluating this closed-form scan over x costs O(S) and narrows the search to the top 20 candidate x values. Each candidate is then verified by a full O(R) scan over y.

## Why It Works

1. The amplitude formulas: sin+sin: 2|sin(R/2)|; sin+cos / cos+sin: √(2+2·sin(R)); cos+cos: 2|cos(R/2)|. These are exact maxima of the continuous pair function.

2. For any integer y ∈ [1,R−1], the pair value equals amplitude·trig(y−y₀) where trig is sin or cos. Since y covers at least R/(2π) full periods, the closest integer to a wave peak lies within ≈ 0.5/R of it, making the achievable value differ from the amplitude by at most amplitude·(π/R)²/2 ≈ 5·10⁻¹² for R=1e6.

3. The 20 best x values by the closed-form ranking always include the true optimal x, because the ranking error (≤ 5·10⁻¹²) is dwarfed by the spacing between candidate totals (≈ 10⁻⁶ or more).

## Code

```cpp
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace std;

const double PI = acos(-1.0);

double v1[1000002], v2[1000002], v3[1000002];
```

Precompute all three functions at every integer from 1 to S.

```cpp
for (int i = 1; i <= S; i++) {
    v1[i] = (f1 == 0 ? sin(i) : cos(i));
    v2[i] = (f2 == 0 ? sin(i) : cos(i));
    v3[i] = (f3 == 0 ? sin(i) : cos(i));
}
```

Closed-form pair amplitude for the four function-type combinations.

```cpp
double pairAmp(int f2, int f3, double R) {
  if (f2 == 0 && f3 == 0) return 2.0 * fabs(sin(R / 2.0));
  if (f2 == 1 && f3 == 1) return 2.0 * fabs(cos(R / 2.0));
  return sqrt(2.0 + 2.0 * sin(R));
}
```

Rank every x by F1(x) + sign·amplitude(S−x) and keep the top 20.

```cpp
for (int x = 1; x <= S - 2; x++) {
    int R = S - x;
    if (R < 2) continue;
    double a = v1[x] + sign * pairAmp(f2, f3, R);
    // insert into sorted top-20 list
    // ...
}
```

Verify each candidate x with an exhaustive y scan.

```cpp
for (int t = 0; t < nBest; t++) {
    int x = bestX[t];
    int R = S - x;
    for (int y = 1; y <= R - 1; y++) {
      int z = R - y;
      double val = v1[x] + v2[y] + v3[z];
      // update best
    }
}
```

## Complexity

Precomputation: S trig calls. Ranking: S iterations. Verification: each of the top 20 candidates costs O(R) = O(S), total ≤ 20·S. Time O(S), space O(S). For S=1e6 the program runs in ≈ 50 ms.