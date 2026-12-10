# ABSYS — Anti-Blot System (SPOJ)

<https://www.spoj.com/problems/ABSYS/>

## Problem

Each line is an addition `number + number = number` where one number has some of its digits replaced by the string `machula`, possibly only part of it (for example `5machula2` hides `502`). Recover the full equation.

Input is T cases, each preceded by a blank line. Output the completed equation.

| item | bound |
|---|---|
| cases | several |
| values | fit in a 32-bit integer |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3

23 + 47 = machula

3247 + 5machula2 = 3749

machula13 + 75425 = 77038
```

Output:

```
23 + 47 = 70
3247 + 502 = 3749
1613 + 75425 = 77038
```

## Idea

Split each line into five tokens. Exactly one of the three numbers contains `machula`; read the other two, then derive the missing one from the equation: result = first + second, first = result - second, or second = result - first.

The damaged number keeps some digits, but the equation fixes its value uniquely, so the surviving digits are not needed.

## Why It Works

1. Addition over the integers has exactly one unknown: once two of the three numbers are known, the third is forced.
2. A `machula` embedded in a number hides a contiguous digit range, so the number is unknown as a whole while the other two are fully readable.
3. The statement guarantees exactly one way to fill the missing digits, so the derived value matches the surviving digits.

| term | meaning |
|---|---|
| `first`, `second`, `result` | the three tokens |
| `isMissing` | substring search for `machula` |
| `valueOf` | decimal parse of a complete number |

## Code

**Blank lines.** After the count is read, the rest of its line and the blank separators are skipped by checking for all-whitespace lines.

```cpp
    while (true) {
      if (!std::fgets(line, sizeof(line), stdin)) return 0;
      bool blank = true;
      for (int position = 0; line[position]; position++) {
        const char current = line[position];
        if (current != ' ' && current != '\t' && current != '\n' && current != '\r') {
          blank = false;
          break;
        }
      }
      if (!blank) break;
    }
```

**Filling the equation.** The missing number is computed from the other two.

```cpp
    const bool missingFirst = isMissing(first);
    const bool missingSecond = isMissing(second);
    const bool missingResult = isMissing(result);
    long long firstValue = missingFirst ? 0 : valueOf(first);
    long long secondValue = missingSecond ? 0 : valueOf(second);
    long long resultValue = missingResult ? 0 : valueOf(result);
    if (missingResult) {
      resultValue = firstValue + secondValue;
    } else if (missingFirst) {
      firstValue = resultValue - secondValue;
    } else {
      secondValue = resultValue - firstValue;
    }
    std::printf("%lld + %lld = %lld\n", firstValue, secondValue, resultValue);
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(line length) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
