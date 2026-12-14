# STC02 - Antisymmetry (SPOJ)

<https://www.spoj.com/problems/STC02/>

## Problem

A binary string S is antisymmetric when S = complement(reverse(S)), i.e. the i-th character from the front differs from the i-th character from the back for every position i. Given a binary string of length N, count its contiguous nonempty antisymmetric fragments, counting equal substrings at different positions separately.

| item | bound |
|---|---|
| N | 1 to 500000 |
| time | 1s |
| memory | 1536MB |

Sample input:

```
8
11001011
```

Sample output:

```
7
```

## Idea

An odd-length fragment can never be antisymmetric: at its centre a character would have to differ from itself. Only even lengths matter.

Define `t[i] = s[i] xor (i mod 2)`. For an even-length fragment `s[l..r]` the endpoints satisfy that `l+r` is odd, so `l+j` and `r-j` always have opposite parity. Therefore `s[l+j] != s[r-j]` is equivalent to `t[l+j] == t[r-j]`. An even fragment of `s` is antisymmetric exactly when the same fragment of `t` is a palindrome.

The answer is thus the number of even-length palindromic fragments of `t`, which Manacher's even-radius array `d2` gives directly: `d2[i]` is the number of even palindromes centred between `i-1` and `i`, and their total is `sum(d2[i])`.

## Why It Works

1. In an odd-length fragment the centre character pairs with itself, and `s[c] != s[c]` is impossible, so no odd fragment qualifies.
2. In an even-length fragment `l+j` and `r-j` have opposite parity, and xoring two characters with opposite parity bits turns "different in `s`" into "equal in `t`" exactly.
3. `t[l..r]` is a palindrome precisely when `t[l+j] == t[r-j]` for every j, which is the antisymmetry condition on `s[l..r]`.
4. Manacher's `d2[i]` counts each even palindrome centred at `i` once per radius, so summing over all centres counts every even fragment of `t` exactly once.
5. The maximum answer, `62500000000` for an alternating string of length 500000, exceeds 32 bits, so the total is accumulated in `long long`.

## Code

The parity flip that maps antisymmetry to palindromicity:

```cpp
  std::vector<unsigned char> flipped(static_cast<std::size_t>(n), 0);
  for (int i = 0; i < n; ++i) {
    unsigned char digit =
        static_cast<unsigned char>(text[static_cast<std::size_t>(i)] - '0');
    flipped[static_cast<std::size_t>(i)] =
        static_cast<unsigned char>(digit ^ (i & 1));
  }
```

The even-radius Manacher scan that accumulates the answer:

```cpp
  for (int center = 0; center < n; ++center) {
    int reach = 0;
    if (center <= right) {
      reach = std::min(radius[static_cast<std::size_t>(left + right - center + 1)],
                       right - center + 1);
    }
    while (center + reach < n && center - reach - 1 >= 0 &&
           flipped[static_cast<std::size_t>(center + reach)] ==
               flipped[static_cast<std::size_t>(center - reach - 1)]) {
      ++reach;
    }
    radius[static_cast<std::size_t>(center)] = reach;
    answer += reach;
    if (center + reach - 1 > right) {
      left = center - reach;
      right = center + reach - 1;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| read input | O(N) | O(N) |
| parity transform | O(N) | O(N) |
| Manacher scan | O(N) | O(N) |
| total | O(N) | O(N) |

With N up to 500000 the whole program does a constant number of passes over the string.
