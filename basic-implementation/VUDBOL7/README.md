# VUDBOL7 - Planning Poker (SPOJ)

<https://www.spoj.com/problems/VUDBOL7/>

## Problem

Each task has a complexity between 1 and 10000000. It must be replaced by the nearest value of the Planning Poker deck 0, 1, 2, 3, 5, 8, 13, ...; when two cards are equally close, the larger card is taken. For every test case the new complexities are printed in ascending order, and a line with a single 0 ends the input.

| item | bound |
|---|---|
| N per case | up to 100000 |
| task value | 1 to 10000000 |
| terminator | a line with one 0 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
5
1 2 3 4 5
5
7 8 9 11 10
0
```

Output:

```
1 2 3 5 5
8 8 8 8 13
```

## Idea

The deck is the Fibonacci sequence starting at 0. A binary search over the precomputed cards finds the two neighbours of a value; the nearer card wins and the larger card wins a tie. The mapped values of a case are sorted and printed.

## Why It Works

1. The deck is strictly increasing after its start, so the nearest card to a value is one of the two cards surrounding it.
2. `lower_bound` returns the first card not below the value, so comparing it with its predecessor covers every candidate.
3. The strict `<` comparison keeps the upper card unless the lower card is strictly closer, which is exactly the "equal distance takes the higher" rule.
4. Sorting the mapped values afterwards produces the required ascending order regardless of the input order.

| term | meaning |
|---|---|
| `fib` | the precomputed deck |
| `values` | one test case, mapped in place |

## Code

```cpp
      long long best = *position;
      if (position != fib.begin()) {
        long long lower = *(position - 1);
        if (value - lower < best - value) best = lower;
      }
      value = best;
```

```cpp
    std::sort(values.begin(), values.end());
    for (int index = 0; index < count; index++) {
      if (index != 0) std::putchar(' ');
      std::printf("%lld", values[index]);
    }
    std::putchar('\n');
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |
| one lookup | O(log 47) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) for one case |
