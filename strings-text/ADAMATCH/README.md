# ADAMATCH - Ada and Match (SPOJ)

<https://www.spoj.com/problems/ADAMATCH/>

## Problem

Two DNA strings over `A`, `C`, `T`, `G`: a long string `s` and a pattern `r`, with
`0 < |r| <= |s| <= 5*10^5`. For every substring of `s` of length `|r|`, count the
positions where it differs from `r` (Hamming distance), and print the minimum over
all substrings.

| item | bound |
|---|---|
| `\|s\|` | up to 500000 |
| `\|r\|` | 1 to `\|s\|` |
| alphabet | `A`, `C`, `T`, `G` |
| source limit | 50000 bytes |

Sample:

```
ACTGACTGACTG
ACCG
```

Output:

```
1
```

## Idea

The distance for an alignment is `|r|` minus the number of matching positions, so it
is enough to compute, for every alignment, how many positions carry the same
nucleobase. Each base contributes a correlation between its 0/1 indicator in `s`
and its reversed indicator in `r`; a correlation is a convolution, so one FFT per
indicator pair solves the whole string in `O(L log L)`.

Four real convolutions are folded into two complex ones with the identity
`conv(x1, y1) + conv(x2, y2) = Re(conv(x1 + i*x2, y1 - i*y2))`: pair `A` with `C`
and `G` with `T`. After the inverse transform, the real part at index `p + |r| - 1`
is the number of equal positions for the alignment starting at `p`.

## Why It Works

1. For an alignment `p`, `Hamming(p) = |r| - sum_c [s[p+j] == r[j] == c]` over the
   four bases `c`.
2. `sum_j [s[p+j] == c] * [r[j] == c]` is exactly the convolution coefficient at
   `p + |r| - 1` of the `c` indicator of `s` with the reversed `c` indicator of `r`.
3. Complex packing: `(x1 + i*x2) * (y1 - i*y2) = x1*y1 + x2*y2 + i*(x2*y1 - x1*y2)`,
   so the real part of the packed convolution is the sum of the two real ones.
4. Rounding the real part to the nearest integer recovers the exact count: the
   coefficients are below `|r| <= 5*10^5` and double precision error is far below
   `0.5` at FFT size `2^20`.
5. The minimum over all `|s| - |r| + 1` alignments is the requested distance.

| term | meaning |
|---|---|
| `outer` | length of `s` |
| `inner` | length of `r` |
| `alignments` | `outer - inner + 1` |

## Code

```cpp
    for (int index = 0; index < inner; index++) {
      char symbol = second[inner - 1 - index];
      if (symbol == realSymbol) right[index] += Complex(1.0, 0.0);
      if (symbol == imagSymbol) right[index] -= Complex(0.0, 1.0);
    }
```

```cpp
        Complex even = values[start + offset];
        Complex odd = values[start + offset + length / 2] * root;
        values[start + offset] = even + odd;
        values[start + offset + length / 2] = even - odd;
```

```cpp
  int best = inner;
  for (int start = 0; start < alignments; start++) {
    int matched = static_cast<int>(std::lround(matches[start].real()));
    best = std::min(best, inner - matched);
  }
  return best;
```

## Complexity

| phase | time | space |
|---|---|---|
| FFT size `L`, `L < 2*(|s|+|r|)` | O(L log L) | O(L) |
| per input pair | O(L log L) | O(L) |

| measure | Big O |
|---|---|
| time | `O((\|s\| + \|r\|) log(\|s\| + \|r\|))` |
| space | `O(\|s\| + \|r\|)` |
