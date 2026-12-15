# YOSEQ - Digit Subsequence (SPOJ)

<https://www.spoj.com/problems/YOSEQ/>

## Problem

Given a string S of digits, find the smallest non-negative integer whose decimal representation is not a contiguous substring of S.

| item | bound |
|---|---|
| length of S | 100000 |
| alphabet | '0' to '9' |

Sample:

```
0123456789
```

Output:

```
10
```

## Idea

Build a suffix automaton of S, which recognizes exactly the substrings of S in O(|S|) time with ten transitions per state. Then enumerate `0, 1, 2, ...` and walk each decimal representation through the automaton; the first number that cannot be walked is the answer. The enumeration is short: a string of length n has at most n - L + 1 distinct substrings of length L, so not all 900000 six-digit numbers can occur and the answer is below 200000.

## Why It Works

1. Every walk from the initial state of the suffix automaton spells a substring of S, and every substring labels such a walk, so the automaton decides substring membership exactly.
2. Candidates are tested in increasing order, so the first rejected candidate is the smallest missing number.
3. At most n - L + 1 distinct substrings have length L; for L = 6 that is under 100000 of the 900000 six-digit numbers, so the answer never exceeds 199995.
4. Each membership test uses at most six transitions, and the automaton has at most 2n states, so the whole program stays linear in |S|.

## Code

```cpp
static bool occurs(long long value) {
    std::string digits = std::to_string(value);
    int state = 0;
    for (char ch : digits) {
        int d = ch - '0';
        state = next_[state * 10 + d];
        if (state == 0) {
            return false;
        }
    }
    return true;
}
```

```cpp
    long long answer = 0;
    while (occurs(answer)) {
        ++answer;
    }
    std::printf("%lld\n", answer);
```

```cpp
        int clone = size_++;
        len_[clone] = len_[p] + 1;
        link_[clone] = link_[q];
        for (int d = 0; d < 10; ++d) {
            next_[clone * 10 + d] = next_[q * 10 + d];
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(\|S\|) | O(\|S\|) |
| search | O(answer) | O(1) |

| measure | Big O |
|---|---|
| time | O(\|S\|) |
| space | O(\|S\|) |

The answer is below 200000, so the search adds only a constant-bounded number of transitions.
