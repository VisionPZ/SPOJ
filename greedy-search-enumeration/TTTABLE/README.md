# TTTABLE - Train Timetable (SPOJ)

<https://www.spoj.com/problems/TTTABLE/>

## Problem

Trains run between stations A and B. The timetable lists trips in both directions; after a train arrives it needs `T` minutes of turnaround before it can leave again. Count how many trains must start the day at A and how many at B.

| item | bound |
|---|---|
| cases N | up to 100 |
| turnaround T | 0 to 60 minutes |
| trips per direction | up to 100 |
| clock | 00:00 to 23:59, same day |

Sample:

```
2
5
3 2
09:00 12:00
10:00 13:00
11:00 12:30
12:02 15:00
09:00 10:30
2
2 0
09:00 09:01
12:00 12:02
```

Output:

```
Case #1: 2 2
Case #2: 2 0
```

## Idea

For each direction, the departures of that direction must be served by trains that arrived from the other direction at least `T` minutes earlier. A train that arrives at A at `r` is ready at `r + T`.

The trains are interchangeable, so per direction the problem is a maximum matching between departures and ready times where `ready <= departure`. Sort both lists and sweep departures in increasing order, consuming the earliest ready train whenever it fits; every departure without a fitting train needs a fresh train at that station.

## Why It Works

1. A train is only ever useful at a station at or after its ready time, so `ready <= departure` is the exact feasibility condition.
2. In a sorted sweep, if the earliest unconsumed ready time exceeds the current departure, no remaining ready time fits it either, so starting a new train is unavoidable.
3. If the earliest ready time fits, matching it is safe: it is usable by every later departure as well, and exchanging it for any other matched train keeps the matching feasible.
4. Hence the sweep produces a maximum matching, and `departures - matches` is the minimum number of trains that must start at that station.

| term | meaning |
|---|---|
| `readyAtA` | arrival at A from B plus turnaround |
| `available` | index of the earliest unconsumed ready time |

## Code

```cpp
      readyAtB.push_back(arrival + turnaround);
```

```cpp
  for (int departure : sortedDepartures) {
    if (available < sortedReady.size() && sortedReady[available] <= departure) {
      ++available;
    } else {
      ++fresh;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one direction | O(k log k) | O(k) |
| one case | O((NA + NB) log(NA + NB)) | O(NA + NB) |

| measure | Big O |
|---|---|
| time | sorting dominates, linear scan after |
| space | one vector per direction |
