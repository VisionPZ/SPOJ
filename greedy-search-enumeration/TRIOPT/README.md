# TRIOPT — Trigonometric optimization (SPOJ)

<https://www.spoj.com/problems/TRIOPT>

## Problem

Three sinusoids share one integer budget. Each case names three functions (`sin` or `cos`), a direction (`min` or `max`) and a total `S`. Choose positive integers `x + y + z = S` so that `F1(x) + F2(y) + F3(z)` is as large or as small as possible, then print that value with 10 decimals.

Input: the number of cases, then five lines per case (three function names, the direction, and `S`).

Output: one value per case, printed to 10 decimal places.

| Quantity | Bound |
|---|---|
| Cases | at most 65 |
| `S` | 3 … 1,000,000 |
| Each function | `sin` or `cos` |
| Direction | `min` or `max` |
| Accepted error | 10⁻¹⁰ absolute |

## Idea

Adding two sinusoids of the same period gives one sinusoid, like two ripples on a pond merging into a single wave. So for a fixed `x`, the remaining pair `F2(y) + F3(R−y)` with `R = S−x` is a single wave in `y`, and its best integer `y` is the integer closest to one of its peaks.

The peaks repeat every `2π`. Whether an integer lands near a peak depends on the fractional part of `2πk`, so the exact search is a nearest-neighbor query over those fractions. The program keeps them in a sorted set that grows as `R` grows, then looks up the closest peak for every `R`. That makes each pair table exact, and the final scan over `x` then reads the exact answer. The older shortcut ranked `x` by the wave's amplitude; it misses the winning `x` by up to 10⁻⁶.

## Why It Works

1. `sin y + sin(R−y) = 2 sin(R/2) cos(y − R/2)`, and `cos y + cos(R−y) = 2 cos(R/2) cos(y − R/2)`.
2. `sin y + cos(R−y) = A sin(y + δ)` and `cos y + sin(R−y) = A cos(y + δ)`, with `A = √(2 + 2 sin R)` and `δ = atan2(cos R, 1 + sin R)`.
3. Every case therefore has the shape `A · trig(y − p)`, with `trig` equal to `sin` or `cos`.
4. The best integer `y` is the integer nearest a peak `p + t + 2πk`, where `t` is `0` or `π/2` for a maximum and one half-turn more for a minimum.
5. Nearest peak means smallest circular distance between `{2πk}` and `1 − {p + t}`, which the sorted set answers exactly.
6. The set holds every peak that can fall inside `1 … R−1`, so the table `H[R]` is exact.
7. The outer answer is `best over x of F1(x) + H[S−x]`, and every legal triple is covered by exactly one `x`.

| Symbol | Meaning |
|---|---|
| `R` | `S − x`, the budget left for the pair |
| `p` | phase of the pair wave |
| `t` | phase of the wanted peak |
| `{2πk}` | fractional part of a peak offset |
| `H[R]` | exact best pair value for the remaining budget |

For `S = 10` with `sin cos sin max`, the pair wave peaks guide the search to the integers that nearly touch it, and the reported value is `2.7787651403`.

## Code

The pair phase comes from the sum formulas above.

```cpp
void pairPhase(int secondFunction, int thirdFunction, int remainder, long double &phase, bool &sineType) {
  long double r = remainder;
  if (secondFunction == 0 && thirdFunction == 0) {
    long double amplitude = 2.0L * sinl(r / 2.0L);
    phase = fmodl(r / 2.0L + (amplitude < 0 ? (long double)PI : 0.0L), TWO_PI);
    sineType = false;
  } else if (secondFunction == 1 && thirdFunction == 1) {
    long double amplitude = 2.0L * cosl(r / 2.0L);
    phase = fmodl(r / 2.0L + (amplitude < 0 ? (long double)PI : 0.0L), TWO_PI);
    sineType = false;
  } else {
    long double delta = atan2l(cosl(r), 1.0L + sinl(r));
    phase = fmodl(-delta, TWO_PI);
    if (phase < 0) phase += TWO_PI;
    sineType = secondFunction == 0 && thirdFunction == 1;
  }
}
```

Each new peak joins the set once, so the set always describes the current `R`.

```cpp
    int peakLimit = (int)((long double)(remainder - 1) / TWO_PI) + 1;
    while (insertedPeak < peakLimit) {
      insertedPeak++;
      activeFractions.insert(make_pair(peakFraction[insertedPeak], insertedPeak));
    }
```

The wanted fractional part is the mirror of the phase.

```cpp
    long double shifted = phase + target;
    long double unit = shifted - floorl(shifted);
    long double wanted = 1.0L - unit;
    if (wanted >= 1.0L) wanted -= 1.0L;
```

Each candidate peak becomes a legal integer split and is measured directly.

```cpp
    for (int index = 0; index < candidateCount; index++) {
      long long second = llroundl(shifted + TWO_PI * (long double)candidates[index].second);
      if (second >= 1 && second <= remainder - 1) {
        double value = secondValue[(int)second] + thirdValue[remainder - (int)second];
        if (direction == 0 ? value > best : value < best) best = value;
      }
    }
```

With the pair table exact, the last loop is a plain scan.

```cpp
    for (int firstArgument = 1; firstArgument <= total - 2; firstArgument++) {
      double value = firstValue[firstArgument] + pairValue[total - firstArgument];
      if (direction == 0 ? value > answer : value < answer) answer = value;
    }
```

## Complexity

Let `S` be the largest total and `K` the number of possible peaks, about `S / 2π`.

| Phase | Time | Space |
|---|---|---|
| Build one pair table | `O(S log K)` | `O(S)` |
| All pair tables (at most 8) | `O(S log K)` each | `O(S)` each |
| Scan one case | `O(S)` | `O(1)` |

Total time is `O(S log S)` per distinct pair of functions and direction, plus `O(S)` per case. Total space is `O(S)` per cached table. The earlier amplitude ranking was faster but only approximate; this search is exact.
