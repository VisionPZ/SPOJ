# NINJA1 - DNA Sequences (SPOJ)

<https://www.spoj.com/problems/NINJA1/>

## Problem

Two DNA sequences A and B of equal length are related when one can pick, at each position, either A's value or B's value and end up with a non-decreasing sequence. Given the two sequences, decide YES or NO for each test case.

Input: T, then per case N, then N integers for A, then N integers for B. Output: YES or NO per case.

| item | bound |
|---|---|
| cases T | up to 5 |
| N | up to 100000 |
| values | 0 to 10^10 |

Sample:

```
3
3
1 2 3
4 4 4
3
3 2 1
6 5 4
2
1 0
10 2
```

Output:

```
YES
NO
YES
```

## Idea

Walk left to right keeping the smallest value the sequence can end with so far. At each position take the smaller of A's and B's values if it is at least that running value; otherwise take the larger one; if neither fits, the answer is NO. Always keeping the ending as small as possible is like holding a low card in your hand: a lower last value can only make the next position easier, never harder. The cost is one comparison per element, O(N) per case, while trying every combination would be 2^N.

## Why It Works

1. After processing position i, the greedy ending g is the smallest value any valid prefix can end with.
2. Induction: g starts at -1. Any valid choice at position i+1 is at least the previous ending of any valid prefix, which is at least g, so if a valid sequence exists its next value is a candidate.
3. The greedy takes the smallest candidate, so g never exceeds the next value of any valid sequence.
4. If greedy fails, no candidate reaches g, and every valid prefix ends at or above g, so no valid sequence exists.

| term | meaning |
|---|---|
| `lower` | smaller of A's and B's value at this position |
| `upper` | larger of the two |
| `highestChosen` | smallest possible ending of the prefix built so far |

Worked example with the sample: for A = 3 2 1, B = 6 5 4 the greedy takes 3, then 5 (2 is too small), then neither 1 nor 4 reaches 5, so NO. For A = 1 0, B = 10 2 it takes 1 then 2, so YES.

## Code

Reading A into an array, then streaming B against it:

```cpp
    std::vector<long long> speciesA(length);
    for (int index = 0; index < length; index++) {
      if (std::scanf("%lld", &speciesA[index]) != 1) return 0;
    }
```

The greedy choice: prefer the smaller feasible value, fall back to the larger, else fail:

```cpp
      if (lower >= highestChosen) {
        highestChosen = lower;
      } else if (upper >= highestChosen) {
        highestChosen = upper;
      } else {
        possible = false;
      }
```

The verdict:

```cpp
    std::printf("%s\n", possible ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) for A |
| all cases | O(sum of N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |

The naive form enumerates all 2^N choices and is exponential.
