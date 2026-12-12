# CODEIT03 - Given the date, month and year, find the day (SPOJ)

<https://www.spoj.com/problems/CODEIT03/>

## Problem

For each of up to 100 test cases, print the weekday name of a valid date in words, first letter capitalised.

| item | bound |
|---|---|
| cases t | 1 to 100 |
| earliest date | 11/01/2012 |
| latest date | 31/12/3000 |

Sample:

```
3
11 1 2012
12 1 2012
13 1 2012
```

Output:

```
Wednesday
Thursday
Friday
```

## Idea

Map the date to a weekday index with Sakamoto's formula: shift January and February into the previous year, add the month offset table, and take the sum of `year + year/4 - year/100 + year/400 + offset + day` modulo 7. Index 0 is Sunday, so a name table prints the answer.

## Why It Works

1. The Gregorian calendar repeats every 400 years, and 400 years hold exactly 146097 days, a multiple of 7, so `year + year/4 - year/100 + year/400` counts leap days modulo 7.
2. January and February are treated as months 13 and 14 of the previous year, so the leap day of February belongs to the year it closes.
3. The offset table gives each month's weekday shift from a common origin; adding the day of month moves to the exact date.
4. The sum modulo 7 is the weekday with Sunday at 0, which the name table turns into words.

| term | meaning |
|---|---|
| `MONTH_OFFSETS` | per-month shift, indexed by `month - 1` |
| `DAY_NAMES` | weekday names, Sunday first |

## Code

```cpp
static int dayOfWeek(int year, int month, int day) {
    static const int MONTH_OFFSETS[12] = {0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4};
    if (month < 3) {
        --year;
    }
    return (year + year / 4 - year / 100 + year / 400 + MONTH_OFFSETS[month - 1] + day) % 7;
}
```

```cpp
        std::printf("%s\n", DAY_NAMES[dayOfWeek(year, month, day)]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(t) for t cases |
| space | O(1) |
