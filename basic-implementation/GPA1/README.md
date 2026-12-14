# GPA1 - Grade Point Average (SPOJ)

<https://www.spoj.com/problems/GPA1/>

## Problem

Six subjects per student, each with three internal assessments (out of 20), one final exam (out of 100) and an attendance percentage. The best two assessments count as 45 marks, the final exam as 50, and attendance contributes up to 5. Each subject earns 0-10 points from the total mark, a student with any 0-point subject is FAILED, and the GPA is the credit-weighted mean of the points, printed to two decimals.

| item | bound |
|---|---|
| students n | no stated bound |
| credits | integers per subject |
| assessment marks | 0-20 or `ab` |
| final exam | 0-100 |
| attendance | percentage, 0-100 |

Sample:

```
1
1 1 1 2 2 3
19 18 20 70 70
17.33 15 16.66 66 70.66
ab ab ab 0 100
ab ab 10 78 78
17 18.33 19.5 64 87
14 8 ab 60 45
```

Output:

```
FAILED, 6.30
```

## Idea

For each subject, keep the five tokens, map `ab` to 0, and drop the smallest of the three assessments: the remaining two sum to at most 40 and are rescaled to 45 by `sum * 45 / 40`. Add `final / 2` and the attendance mark, then walk the points ladder. Accumulate `credit * points` and the credit sum per student; divide at the end and print `%.2f`.

| term | meaning |
|---|---|
| `best2` | sum of the two largest assessment marks |
| `total` | best2 * 45/40 + final/2 + attendance mark |
| `points` | 0-10 from the total ladder |
| `weighted` | sum of credit * points |
| `creditSum` | sum of all six credits |

## Why It Works

1. All assessment marks are non-negative, so the best two of three are the total minus the minimum; an absent `ab` is a zero and is dropped first.
2. The two best marks are out of 40 and the statement maps them onto 45, which is exactly the factor `45/40`; the final exam of 100 maps onto 50 with the factor `50/100`.
3. Attendance marks are constant per subject and only shift the total, so the ladder is applied once after the three parts are added.
4. The ladder is monotone, so the first matching threshold is the correct bracket; the exact 50 case is isolated with a small epsilon because decimal marks are not exactly representable.
5. Any 0-point subject sets FAILED; the GPA is a ratio of exact integer sums, so dividing the two doubles matches the statement's rounding to two decimals.

## Code

```cpp
            double best2 = marks[0] + marks[1] + marks[2]
                           - std::min({marks[0], marks[1], marks[2]});
            double total = best2 * 45.0 / 40.0 + marks[3] * 50.0 / 100.0;
```

```cpp
                double value = strtod(token, &end);
                if (end == token) value = 0.0;
```

```cpp
            if (total >= 91.0 - eps) points = 10;
            else if (total >= 81.0 - eps) points = 9;
            else if (total >= 71.0 - eps) points = 8;
            else if (total >= 61.0 - eps) points = 7;
            else if (total > 50.0 + eps) points = 6;
            else if (total > 50.0 - eps) points = 5;
            else points = 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one student | O(6 * 5) | O(1) |
| all students | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of tokens |
| space | O(1) |
