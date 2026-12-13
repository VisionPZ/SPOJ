# MAXMATCH - Maximum Self-Matching (SPOJ)

<https://www.spoj.com/problems/MAXMATCH/>

## Problem

One string s over the letters a, b, c. For every shift i from 1 to n, ms(i) counts the positions where s agrees with its own i-shift. Report the largest ms(i) and every shift reaching it.

| item | bound |
|---|---|
| length n | 2 to 100000 |
| alphabet | a, b, c |
| time limit | 2 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```
caccacaa
```

Sample output:

```
4
3
```

At shift 3 the overlap pairs are c-c, a-a, c-c, c-a, a-a: four matches.

## Idea

Slide one copy of the string over another and count equal letters in the overlap, like laying two transparencies on top of each other and counting matching symbols. Comparing every shift directly is O(n^2). Instead, view the string as three 0/1 signals, one per letter, and compute each signal's self-correlation with an FFT: one forward transform, square the magnitudes, one inverse transform. The match count at shift i is the sum of the three correlations at index i, so four transforms of size O(n) produce the full answer.

## Why It Works

1. For letter c let a_c[j] = 1 when s[j] = c and 0 otherwise. The c-matches at shift i are sum_j a_c[j] * a_c[j+i].
2. Correlation at shift i is convolution with the reversed signal, read at index n-1+i.
3. For a real signal DFT(reverse(a))[k] = conj(DFT(a)[k]), so the convolution is IDFT(|DFT(a)|^2): square the magnitudes, transform back.
4. Zero padding to a power of two at least 2n-1 removes wraparound, and the circular correlation at index i equals the linear one for 0 <= i <= n-1.
5. Summing the three letters gives ms(i) for 1 <= i <= n-1; shift n has no overlap, so ms(n) = 0.
6. Every coefficient is an integer at most n = 100000 and double precision error stays far below 0.5, so rounding recovers it exactly.

| term | meaning |
|---|---|
| a_c | indicator of letter c |
| (a_c * reverse(a_c))[n-1+i] | c-matches at shift i |
| sum over c | ms(i) |
| llround | exact integer recovery |

## Code

Butterflies of the in-place transform:

```cpp
    for (int length = 2; length <= size; length <<= 1) {
        const double angle = 2.0 * pi / length * (inverse ? -1.0 : 1.0);
        const Complex step(std::cos(angle), std::sin(angle));
```

Per letter: forward transform, squared magnitude, inverse transform:

```cpp
        transform(values, false);
        for (int i = 0; i < size; ++i) {
            values[i] *= std::conj(values[i]);
        }
        transform(values, true);
```

Shift n contributes zero, every other shift is rounded:

```cpp
        int matches = 0;
        if (i < n) {
            matches = static_cast<int>(std::llround(sum[i].real()));
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| build the three signals | O(n) | O(n) |
| one forward and one inverse FFT per letter | O(n log n) | O(n) |
| scan all shifts | O(n) | O(n) |

Time O(n log n), space O(n). The naive comparison of every shift is O(n^2).
