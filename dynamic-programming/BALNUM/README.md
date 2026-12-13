# BALNUM - Balanced Numbers (SPOJ)

<https://www.spoj.com/problems/BALNUM/>

## Problem

A positive integer is balanced when every even digit appears an odd number of times and every odd digit appears an even number of times. Digits that never appear do not violate the rule, so 77, 211, 6222 and 112334445555677 are balanced while 351, 21 and 662 are not.

| item | bound |
|---|---|
| cases T | no stated limit |
| A, B | 1 ≤ A ≤ B ≤ 10^19 |

For each test case print the amount of balanced numbers in [A, B].

Sample:

```
2
1 1000
1 9
```

Output:

```
147
4
```

## Idea

Digit DP with a ternary state per digit: 0 = never seen, 1 = odd count, 2 = even count. Ten digits give 3^10 = 59049 states.

`ways[k][mask]` is the number of k-digit suffixes (leading zeros allowed) that finish balanced from `mask`. A leading zero keeps the state at 0, so it never marks digit 0 as seen. A final state is balanced when every even digit is 0 or 1 and every odd digit is 0 or 2.

The answer of a test case is `countUpTo(B) - countUpTo(A - 1)`.

## Why It Works

1. One occurrence moves a digit 0→1→2→1, which is exactly the odd/even count cycle, so the state records every count parity.
2. `ways[k][mask]` enumerates all suffixes of length k, so it counts every completion once.
3. `countUpTo(X)` walks the digits of X, adds all completions for digits below the current one, then continues with the tight prefix; every number in [0, X] is counted once.
4. The all-zero number ends in state 0, which is rejected, so only positive numbers count.
5. Both counts are at most 10^19, which fits in unsigned 64-bit.

| term | meaning |
|---|---|
| `mask` | base-3 encoding of the ten digit states |
| `ways[k][mask]` | balanced suffixes of length k from mask |

## Code

```cpp
static int advance(int mask, int digit) {
  int place = power3[digit];
  int state = (mask / place) % 3;
  int next = state == 1 ? 2 : 1;
  return mask + (next - state) * place;
}
```

```cpp
static bool balanced(int mask) {
  if (mask == 0) return false;
  for (int digit = 0; digit < 10; digit++) {
    int state = (mask / power3[digit]) % 3;
    if (state == 0) continue;
    if (digit % 2 == 0) {
      if (state != 1) return false;
    } else if (state != 2) {
      return false;
    }
  }
  return true;
}
```

```cpp
    for (int digit = 0; digit < current; digit++) {
      int next = (mask == 0 && digit == 0) ? 0 : transition[mask][digit];
      total += ways[remaining][next];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(3^10 · 10 · 20) | O(3^10 · 20) |
| one test case | O(20 · 10) | O(1) |

| measure | Big O |
|---|---|
| time | constant after a fixed precompute |
| space | 59049 · 21 states |
