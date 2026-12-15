# PSWITCH - Switching lamps (SPOJ)

<https://www.spoj.com/problems/PSWITCH/>

## Problem

There are N lamps, numbered 1 to N, all ON at the start, and a controller
with four buttons: one toggles every lamp, one toggles the odd-numbered
lamps, one toggles the even-numbered lamps, and one toggles the lamps whose
number is 3K+1. Exactly C button presses happen. Given the final list of ON
lamps and the final list of OFF lamps (each terminated by -1), print every
possible final configuration as a string of N characters (1 = ON, 0 = OFF),
without repetition and in lexicographic order, or `Impossible`.

| item | bound |
|---|---|
| N | 10 to 100 |
| C | 1 to 1000 |

Sample:

```
10
1
-1
7 -1
```

Output:

```
0000000000
0101010101
0110110110
```

## Idea

Pressing a button twice has no effect, so only the parity of the press count
per button matters: 16 parity masks. A mask with `presses` set bits is
reachable with exactly C presses when `presses <= C` and `C - presses` is
even (the leftover presses are done in cancelling pairs). Simulate each
reachable mask, keep the configurations that satisfy the required ON and
OFF lists, then sort and deduplicate.

## Why It Works

1. Every button toggles lamps, so the final state is the initial all-ON state
   XOR the toggle patterns of the buttons pressed an odd number of times.
2. A parity mask needing `presses` presses is realizable with exactly C
   presses iff `presses <= C` and `C - presses` is even, because two extra
   presses of any button cancel out.
3. All 16 parity masks cover every reachable configuration, and each one is
   checked against both the ON and the OFF list.
4. Different masks can produce the same string (toggling all = toggling odd
   plus even), so sorting and deduplicating leaves each configuration once,
   in lexicographic order.

| term | meaning |
|---|---|
| `mask` | parity of presses for the four buttons |
| `presses` | number of buttons pressed an odd number of times |

## Code

```cpp
    int presses = __builtin_popcount(static_cast<unsigned>(mask));
    if (presses > counter || ((counter - presses) & 1) != 0) continue;
```

```cpp
      int on = 1;
      if (mask & 1) on ^= 1;
      if ((mask & 2) && (index & 1)) on ^= 1;
      if ((mask & 4) && !(index & 1)) on ^= 1;
      if ((mask & 8) && (index - 1) % 3 == 0) on ^= 1;
```

```cpp
  std::sort(answers.begin(), answers.end());
  answers.erase(std::unique(answers.begin(), answers.end()), answers.end());
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(16 * N) = O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in N |
| space | O(N) |
