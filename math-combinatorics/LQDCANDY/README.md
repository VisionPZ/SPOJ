# LQDCANDY - CANDY (SPOJ)

<https://www.spoj.com/problems/LQDCANDY/>

## Problem

A chocolate bar is a power of two long and can only be snapped into two equal halves. For each wanted length N, find the shortest bar that can supply pieces totaling N, and the fewest snaps needed.

Input: `T`, then one line with `N` for each case. Output: for each case, one line with the bar length and the number of snaps.

| item | bound |
|---|---|
| cases T | no bound in the statement |
| N | 1 to 10^18 |
| time limit | 0.5 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
3
8
5
7
```

Output:

```
8 0
8 3
8 3
```

## Idea

Write N in binary. Every piece is a power of two, so the friend's N is exactly a sum of distinct bit weights. Think of cutting a cake by halving: at each level, either the remaining wish fits in one half (cut and keep the wish), or it does not (hand over one half and subtract it). The shortest bar is `2^k` with `k = ceil(log2 N)`. The walk runs from the top bit down to the lowest set bit, one snap per level, so the answer is `k - ctz(N)`: the exponent of the bar minus the number of trailing zeros of N. A naive search over all ways to split the bar explores exponentially many piece sets; the binary walk is linear in the bit length.

## Why It Works

1. Every piece is a power of two, so the pieces handed over are binary weights; they must cover exactly the bits of N.
2. The bar must be at least N, so the smallest power of two `2^k >= N` is the shortest legal bar.
3. N has bit t set at its lowest set bit, so some handed-over piece must have size exactly `2^t`; such a piece sits `k - t` snaps below the root, so at least `k - t` snaps are needed.
4. The halving walk produces that piece in exactly `k - t` snaps: it splits down to level t, giving away every half that is too big for the remainder.
5. When N is a power of two, `k = t` and the count is 0: the bar is already the wanted piece.

| term | meaning |
|---|---|
| `k` | exponent of the shortest bar, `ceil(log2 N)` |
| `t` | trailing zeros of N, the exponent of its lowest set bit |
| `k - t` | snaps, the bit length of N after removing trailing zeros minus one |

Worked example: N = 13.

```
16 > 13: give 8, wish 5   snap 1
 8 >  5: give 4, wish 1   snap 2
 4 >  1: cut to 2         snap 3
 2 >  1: cut to 1         snap 4
 1 =  1: give 1           stop
pieces 8 + 4 + 1 = 13, answer 16 4
```

## Code

Bar length: double until the bar reaches N.

```cpp
    unsigned long long bar = 1;
    int topExponent = 0;
    while (bar < value) {
      bar <<= 1;
      topExponent++;
    }
```

Trailing zeros: halve the value while it is even, then print both numbers.

```cpp
    int trailingZeros = 0;
    unsigned long long rest = value;
    while (rest > 1 && rest % 2 == 0) {
      rest >>= 1;
      trailingZeros++;
    }
    std::printf("%llu %d\n", bar, topExponent - trailingZeros);
```

Big buffers: one read and one write per block instead of per number.

```cpp
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  std::setvbuf(stdout, outputBuffer, _IOFBF, sizeof outputBuffer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N), at most 60 bit steps | O(1) |
| all cases | O(T log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log N) |
| space | O(1) |

The naive split search is exponential in the bar's exponent; the binary walk touches each level once.
