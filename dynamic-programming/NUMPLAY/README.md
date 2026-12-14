# NUMPLAY - Fun with numbers (SPOJ)

<https://www.spoj.com/problems/NUMPLAY/>

## Problem

Build numbers from the digits {1, 3, 5, 7} where each digit constrains its successor: 1 may be followed only by 3, 3 only by 1 or 5, 5 only by 7, 7 only by 5 or 3. Count the valid numbers of length n for t test cases.

| item | bound |
|---|---|
| cases t | 0 to 40 |
| length n | 0 to 10000 |
| answer size | up to 1733 digits for n = 10000 |

Sample:

```
3
2
1
4
```

Output:

```
6
4
13
```

The judge expects `0` for n = 0.

## Idea

Track how many valid numbers end in each digit. With `a`, `b`, `c`, `d` the counts ending in 1, 3, 5, 7, one appended digit transforms them as `(a, b, c, d) -> (b, a + d, b + d, c)`, and the answer is `a + b + c + d`. Precompute this up to the largest queried n and store only the lengths that were asked for.

The counts outgrow 64-bit integers, so each count is a base-10^9 big integer with vector-based addition.

## Why It Works

1. Every valid number of length n is a valid number of length n-1 plus one allowed successor of its last digit.
2. The four counters are exactly the number of such prefixes per last digit, so the transition counts every extension once.
3. Summing the four counters counts every valid number of that length.
4. The empty input has no digits, and the statement's convention makes its count 0.

## Code

```cpp
  for (int length = 2; length <= maximum; length++) {
    Big next1 = ending3;
    Big next3 = add(ending1, ending7);
    Big next5 = add(ending3, ending7);
    Big next7 = ending5;
```

```cpp
    result.limbs[index] = static_cast<std::uint32_t>(sum % kBase);
    carry = static_cast<std::uint32_t>(sum / kBase);
```

```cpp
      answers[static_cast<std::size_t>(length)] =
          toText(add(add(ending1, ending3), add(ending5, ending7)));
```

## Complexity

| term | meaning |
|---|---|
| N | largest queried length |
| D | digits of the answer, about 0.18 N |

| phase | time | space |
|---|---|---|
| one DP step (4 big additions) | O(D) | O(D) |
| all steps up to N | O(N * D) = O(N^2) | O(D) plus stored answers |
| output | O(total digits) | O(1) per line |
