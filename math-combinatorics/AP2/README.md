# AP2 — AP - Complete The Series (Easy) (SPOJ)

<https://www.spoj.com/problems/AP2/>

## Problem

An arithmetic progression of positive integers has at least 7 terms. Given its 3rd term, its 3rd last term and its sum, print the number of terms and then the whole series.

| item | bound |
|---|---|
| test cases | at most 100 |
| values | fit in 64 bits |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
3 8 55
```

Output:

```
10
1 2 3 4 5 6 7 8 9 10
```

## Idea

Let the series be `a, a+d, ...` with n terms. Then `third = a + 2d`, `thirdLast = a + (n-3)d` and `sum = n(2a + (n-1)d)/2 = n(third + thirdLast)/2`, because the average of the first and last term equals the average of the 3rd and 3rd last. So `n = 2*sum / (third + thirdLast)`, then `d = (thirdLast - third) / (n - 5)` and `a = third - 2d`.

## Why It Works

1. The 3rd and 3rd last terms are symmetric around the middle, so their sum equals first plus last.
2. The sum of an arithmetic progression is n times the average term, giving n directly.
3. Consecutive given terms differ by `(n-5)` steps of d, giving the difference.
4. Shifting back two steps gives the first term, and the whole series follows.
5. The test data describes a real series, so the divisions are exact; the length uses a 128-bit product to avoid overflow.

| term | meaning |
|---|---|
| `third`, `thirdLast` | the two given terms |
| `sum` | total of the series |
| `length` | n, computed as `2*sum/(third+thirdLast)` |
| `difference` | common difference d |
| `first` | first term |

## Code

**Recovering the parameters.** Length first, then the difference and the first term.

```cpp
    const long long length = static_cast<long long>(
        static_cast<__int128>(2) * sum / (third + thirdLast));
    const long long difference = (thirdLast - third) / (length - 5);
    const long long first = third - 2 * difference;
```

**Printing the series.** One line, single spaces, no trailing space.

```cpp
    for (long long index = 0; index < length; index++) {
      std::printf(index ? " %lld" : "%lld", first + index * difference);
    }
    std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) to print | O(1) |
| all cases | O(total printed terms) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the output size |
| space | O(1) |
