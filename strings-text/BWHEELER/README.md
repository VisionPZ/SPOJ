## Problem

Each test case gives `R`, the 1-based row of the original string in the matrix of sorted rotations, and `Col`, the last column of that matrix. Recover the original string; `R = 0` ends the input. `1 <= |Col| <= 1000`, lowercase letters only.

## Idea

The first column of the sorted rotation matrix is just `Col` sorted. For row `i`, the LF mapping

`LF(i) = C[Col[i]] + rank(Col[i], i)`

(where `C[c]` counts characters smaller than `c` and `rank` counts earlier occurrences of `c` in `Col`) points to the row whose rotation starts one position earlier. Beginning at row `R - 1`, the last character of the original string is `Col[R - 1]`; moving to `LF` of that row yields the preceding character, and repeating fills the string from right to left.

## Why It Works

The last column contains each rotation's final character, and sorting it produces the first column of the same rows. The k-th occurrence of a character in `Col` corresponds to the k-th occurrence of that character in the first column, so `LF` is a bijection: row `i` maps to the row of the rotation starting at the position before row `i`'s start. Walking this permutation backwards from the row that holds the original string therefore visits exactly the original string's characters in reverse order.

## Code

```cpp
        std::vector<int> lf(static_cast<size_t>(n));
        for (int i = 0; i < n; ++i) {
            int c = col[i] - 'a';
            lf[static_cast<size_t>(i)] = start[c] + occ[c];
            ++occ[c];
        }
```

```cpp
        int row = r - 1;
        for (int i = n - 1; i >= 0; --i) {
            out[static_cast<size_t>(i)] = col[row];
            row = lf[static_cast<size_t>(row)];
        }
```

## Complexity

`O(n)` time and `O(n)` extra space per test case, where `n = |Col|`, using fixed 26-entry tables for the alphabet.
