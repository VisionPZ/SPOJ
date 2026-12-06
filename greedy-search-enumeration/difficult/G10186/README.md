# G10186 — Cumpleaños Grado 10 (SPOJ)

<https://www.spoj.com/problems/G10186/>

## Problem

A family holds a raffle with fewer than ten participants standing in a line. Each participant picks a number from `0` to `100`, and one winning target number is chosen.

A participant whose own number is prime adds the next neighbor's number, while a non-prime subtracts it. The last participant uses the previous neighbor instead (or `0` when alone). The absolute value of that sum or difference is the participant's result. A result below the target does not qualify; among the qualifying results, the smallest one wins. If no result reaches the target, the largest result wins. Print the winner's name and original number.

Constraints and limits for the task:

| item | bound |
|---|---|
| participants | `< 10` |
| numbers and target | `0` to `100` |
| judge languages | C++ 4.3.2, C, C#, Python 3 (no Nim) |
| judge limit | 1000 ms, 1536 MB |

Scanning the four token groups cleanly in one pass finds the winner directly.

Sample input and output:

```
3
Juan Pedro Maria
58 31 76
88
```

```
Pedro 31
```

Pedro (`31`, prime) computes `|31 + 76| = 107`. Juan gives `27` and Maria gives `45`, both below the target `88`, so Pedro wins.

## Idea

Treat the target as a high-jump bar: a result must clear the bar, and the lowest clearance wins. Compute one result per participant, keep only results at least as large as the target, and take the smallest of them. If nobody clears the bar, take the largest result instead. A scan of nine small integers is enough, so the whole case costs a constant amount of work.

The program reads every token once and never allocates per participant. Parsing across the whole input buffer also handles blank lines, tabs and Windows line endings.

## Why It Works

1. `isPrimeValue` checks divisors up to `sqrt(value)`, so each value in `0 .. 100` gets the right label.
2. Neighbor lookup uses `enteredValues[idx + 1]`, except for the last participant, who uses `enteredValues[idx - 1]` or `0`.
3. `raw < 0 ? -raw : raw` turns the signed sum or difference into the non-negative result.
4. A result below `targetValue` fails the `resultValue >= targetValue` test and cannot win.
5. Among qualifying results, a strict `<` comparison keeps the smallest and preserves the earliest participant on ties.
6. When no result qualifies, the second loop keeps the largest result, which is the closest one from below.

The sample produces these values:

| participant | value | neighbor | computed | result | qualifies for 88 |
|---|---|---|---|---|---|
| Juan | 58 | 31 | 58 - 31 | 27 | no |
| Pedro | 31 | 76 | 31 + 76 | 107 | yes |
| Maria | 76 | 31 | 76 - 31 | 45 | no |

Only Pedro clears the bar, so he wins with his original number `31`.

## Code

**Participant result.** One helper applies the prime rule, the neighbor rule and the absolute value.

```cpp
static int participantResult(const std::vector<int> &enteredValues, int idx) {
  int participantCount = static_cast<int>(enteredValues.size());
  int currentValue = enteredValues[idx];
  int neighborValue = 0;
  if (participantCount == 1) {
    neighborValue = 0;
  } else if (idx == participantCount - 1) {
    neighborValue = enteredValues[idx - 1];
  } else {
    neighborValue = enteredValues[idx + 1];
  }
  int raw = isPrimeValue(currentValue)
      ? (currentValue + neighborValue)
      : (currentValue - neighborValue);
  return raw < 0 ? -raw : raw;
}
```

**Winner selection.** The first loop keeps the smallest result at or above the target; the second handles the no-qualifier case.

```cpp
    int bestResult = -1;
    int bestIndex = 0;
    for (int idx = 0; idx < participantCount; idx++) {
      int resultValue = participantResult(enteredValues, idx);
      if (resultValue >= targetValue &&
          (bestResult < 0 || resultValue < bestResult)) {
        bestResult = resultValue;
        bestIndex = idx;
      }
    }
    if (bestResult < 0) {
      for (int idx = 0; idx < participantCount; idx++) {
        int resultValue = participantResult(enteredValues, idx);
        if (resultValue > bestResult) {
          bestResult = resultValue;
          bestIndex = idx;
        }
      }
    }
```

## Complexity

| metric | cost |
|---|---|
| time | O(P * sqrt(M)) |
| space | O(P) |

For `P < 10` participants and values bounded by `M = 100`, both runtime and memory are tiny constants.
