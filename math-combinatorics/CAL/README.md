# CAL — Strange Calendar (SPOJ)

<https://www.spoj.com/problems/CAL/>

## Problem

On a planet with a T1-second year, a T3-second day and a full moon every T2 seconds, a month starts at every new year and at every day that contains a full moon. Months are numbered from 0 inside each year. For each query, print how many days the M-th month of the Y-th year has.

Input starts with the number of test cases T. Each case gives T1 T2 T3, then Q queries, each with a year Y and a month M. Blank lines between cases are ignored. Output is one line per query, holding the month length or 0 when that month does not exist.

| Item | Bound |
|---|---|
| Test cases T | 1 to 20 |
| Day length T3 | 1 to 10000 seconds |
| Days per year T1/T3 | 5 to 1000 |
| Moon period T2 | T3 < T2 < T1 |
| Year length | divisible by T3 |
| Queries per case Q | 1 to 100 |
| Year Y | 1 to 5000 |
| Month M | 0 to 5000 |
| Judge limit | 0.1 s to 1 s, 1536 MB, 50000 B source |

The sample input:

```
1
3650 295 10
4
1 1
1 2
2 0
2 13
```

The sample output:

```
29
30
18
0
```

## Idea

Picture one long timeline with two kinds of painted marks: every new year, and every day that holds a full moon. Months are the pieces of rope between consecutive marks. So the length of a month is the distance between two neighboring marks, with the year end acting as the last mark.

The algorithm works on days. Let `D = T1 / T3` be the days per year. Year `Y` covers days `[S, E)` with `S = (Y - 1) * D` and `E = Y * D`. Full moon number `j` happens at second `j * T2`, which sits in day `j * T2 / T3` (integer division). The first moon of the year has index `j0 = ceil(S * T3 / T2)`. Month 0 runs from `S` to that moon day, and month `M >= 1` runs from moon day `j0 + M - 1` to moon day `j0 + M`. Any end beyond `E` is clamped to `E`, and a month whose start is at or past `E` prints 0.

Each query costs a few 64-bit multiplications and divisions, so it is constant time. Stepping through every day up to year Y would cost `O(Y * D)` per query, which is far slower for the largest year.

The takeaway: find the first mark with a division, then index the rest by counting.

## Why It Works

1. Day `d` is the half-open interval `[d * T3, (d + 1) * T3)`, so a full moon at second `f` belongs to day `f / T3`.
2. `T2 > T3`, so two full moons never share a day and the moon days strictly increase.
3. Inside a year the month starts are the year start plus the moon days, in order, so the `k`-th month starts at the `k`-th of them.
4. Month 0 starts at the year start. If a moon falls on that same day, month 0 is empty and month 1 starts there, which the formula reproduces.
5. `j0 = ceil(S * T3 / T2)` is the smallest `j` with `j * T2 / T3 >= S`, so it names the first moon inside the year.
6. Clamping the end to `E` gives the last month of the year its correct remainder.
7. A start day at or past `E` means the requested month index is beyond the months of that year, so the answer is 0.

| Term | Meaning |
|---|---|
| `D` | days in one year, `T1 / T3` |
| `S` | first day of year Y, `(Y - 1) * D` |
| `E` | first day of year Y + 1, `Y * D` |
| `j0` | index of the first full moon in the year, `ceil(S * T3 / T2)` |
| moon day of `j` | `j * T2 / T3` |
| start of month 0 | `S` |
| start of month M | moon day of `j0 + M - 1` for `M >= 1` |
| end of a month | next start, clamped to `E` |

A script trace for the sample `T1=3650, T2=295, T3=10`, where `D=365`:

```
year 1: days [0,365)  first moon index j0=0  its day=0
  month 0: start day 0, days 0, end day 0
  month 1: start day 0, days 29, end day 29
  month 2: start day 29, days 30, end day 59
  month 3: start day 59, days 29, end day 88
  month 4: start day 88, days 30, end day 118
year 2: days [365,730)  first moon index j0=13  its day=383
  month 0: start day 365, days 18, end day 383
  month 1: start day 383, days 30, end day 413
  month 2: start day 413, days 29, end day 442
  month 3: start day 442, days 30, end day 472
  month 4: start day 472, days 29, end day 501
```

Year 1 starts on a full moon, so month 0 has zero days and month 1 gets 29. Year 2 starts between moons, so month 0 gets the 18 days up to the next one.

## Code

**Bulk input.** The whole stream is read once into one buffer.

```cpp
  char chunk[1 << 16];
  size_t got;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.insert(inputData.end(), chunk, chunk + got);
  }
```

One buffer holds the input, and the scanner walks it by index.

**Integer scanner.** Digits are parsed by hand, with no token allocation.

```cpp
static long long nextInteger() {
  while (scanPos < inputData.size() &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    scanPos++;
  }
  long long value = 0;
  while (scanPos < inputData.size() &&
         inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    scanPos++;
  }
  return value;
}
```

It skips any separator, so spaces, tabs, CRLF and blank lines all work.

**Month length.** The first moon of the year is found by a ceiling division, then months are indexed from it.

```cpp
static long long monthDays(long long year, long long month, long long yearLength,
                           long long moonPeriod, long long dayLength) {
  const long long daysPerYear = yearLength / dayLength;
  const long long startDay = (year - 1) * daysPerYear;
  const long long endDay = year * daysPerYear;
  const long long firstMoonIndex =
      (startDay * dayLength + moonPeriod - 1) / moonPeriod;
  const long long startMoonDay = firstMoonIndex * moonPeriod / dayLength;
  if (month == 0) {
    return startMoonDay < endDay ? startMoonDay - startDay : endDay - startDay;
  }
  const long long beginDay =
      (firstMoonIndex + month - 1) * moonPeriod / dayLength;
  if (beginDay >= endDay) {
    return 0;
  }
  const long long nextDay = (firstMoonIndex + month) * moonPeriod / dayLength;
  return nextDay < endDay ? nextDay - beginDay : endDay - beginDay;
}
```

All values fit in 64 bits: the largest product is below `5 * 10^13`.

**Block output.** Answers collect in one string that flushes at 64 KiB.

```cpp
      outputBuffer += std::to_string(answer);
      outputBuffer += '\n';
      if (outputBuffer.size() >= (1u << 16)) {
        fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
      }
```

The buffer is reused with `clear`, so no block allocates again.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | `O(input bytes)` | `O(input bytes)` |
| One query | `O(1)` | `O(1)` |
| Output | `O(answers)` | `O(64 KiB)` |

| Measure | Big O |
|---|---|
| Time | `O(input bytes + queries)` |
| Space | `O(input bytes)` |

Every query is constant time. Simulating day by day per query would be `O(Y * D)`, up to five million steps for the largest year.
