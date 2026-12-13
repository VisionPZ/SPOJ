# SAMER08E - Electricity (SPOJ)

<https://www.spoj.com/problems/SAMER08E/>

## Problem

An electricity meter shows the total consumption since arrival. Readings are written at the beginning of some days as `D M Y C`, sorted by date with strictly increasing `C`, and many days are missing. For each test case print the number of days whose consumption is exactly determined and the sum of those consumptions. A day is determined exactly when two consecutive readings fall on consecutive calendar days; its consumption is the difference of the two readings. Input ends with a line containing only `0`.

| item | bound |
|---|---|
| readings N per case | 2 to 1000 |
| day/month/year | valid date, 1900 to 2100 |
| consumption C | 0 to 1000000 |

Sample input:

```
5
9 9 1979 440
29 10 1979 458
30 10 1979 470
1 11 1979 480
2 11 1979 483
3
5 5 2000 6780
6 5 2001 7795
7 5 2002 8201
8
28 2 1978 112
1 3 1978 113
28 2 1980 220
1 3 1980 221
5 11 1980 500
14 11 2008 600
15 11 2008 790
16 12 2008 810
0
```

Sample output:

```
2 15
0 0
2 191
```

## Idea

Map every date to a day serial: days elapsed since 1900-01-01. A year contributes 365 or 366 days, a month contributes its length, with February gaining one day in leap years. Two readings determine one day precisely when their serials differ by exactly one, and that day's consumption is the difference of the two meter values.

## Why It Works

1. The meter is cumulative, so the consumption between two readings is exactly `C[next] - C[previous]`.
2. That amount belongs to one single day only when the two readings are one calendar day apart; a larger gap hides the split over several days.
3. The day serial is a strictly increasing function of the date, so a difference of one is both necessary and sufficient for consecutive days, including month and year boundaries and leap days.
4. Summing the differences over disjoint consecutive pairs gives the requested total, and each pair contributes at most one determined day.

| term | meaning |
|---|---|
| `daySerial` | days since 1900-01-01 |
| `determined` | number of consecutive-day pairs |
| `total` | sum of their consumption differences |

## Code

```cpp
static long long daySerial(int day, int month, int year) {
  long long serial = gYearStart[year - 1900] + day - 1;
  for (int current = 1; current < month; current++) {
    serial += kMonthDays[current - 1];
    if (current == 2 && isLeap(year)) serial++;
  }
  return serial;
}
```

```cpp
      if (index > 0 &&
          daySerial(day, month, year) -
                  daySerial(previousDay, previousMonth, previousYear) ==
              1) {
        determined++;
        total += consumption - previousConsumption;
      }
```

```cpp
  while (std::scanf("%d", &measureCount) == 1 && measureCount != 0) {
```

## Complexity

| phase | time | space |
|---|---|---|
| calendar setup | O(201) | O(201) |
| one test case | O(N) | O(1) |
| whole input | O(total readings) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of readings |
| space | constant |
