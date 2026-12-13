# MIDO - Basketball (SPOJ)

<https://www.spoj.com/problems/MIDO/>

## Problem

A basketball game lasts exactly 48 minutes. Slavko wrote down every scoring event: the team that scored (1 or 2) and the timestamp `MM:SS`. For each team, report the total time it spent strictly in the lead, formatted as `MM:SS` with leading zeros.

| item | bound |
|---|---|
| events N | 1 to 100 |
| minutes | 00 to 47 |
| seconds | 00 to 59 |
| timestamps | unique |

Sample:

```
3
1 01:10
2 21:10
2 31:30
```

Output:

```
20:00
16:30
```

## Idea

Sort the events by timestamp and replay the game in seconds. Keep the score of both teams and the current leader. Between two consecutive events the score does not change, so the current leader owns the whole gap; when the leader changes, the previous leader's interval is closed and the new one starts. After the last event the leader at that moment owns the remaining time up to 48:00.

## Why It Works

1. Events partition `[0, 48:00]` into gaps and the score is constant inside each gap, so the team ahead during a gap is exactly the leader after the event starting it.
2. At each event only the scoring team's count changes, so recomputing the leader from the two counts is exact and a tie always means nobody leads.
3. Every gap is credited to at most one team and the final gap is credited after the loop, so each team's total is the exact sum of its lead intervals.
4. Timestamps are unique and the events are sorted, so the replay order is the real chronological order regardless of the input order.

| term | meaning |
|---|---|
| `leader` | team currently ahead, 0 when tied |
| `previous` | timestamp of the last processed event |
| `lead[t]` | accumulated seconds team t was ahead |

## Code

```cpp
    std::sort(events, events + n, [](const Event &a, const Event &b) {
        return a.second < b.second;
    });
```

```cpp
    for (int i = 0; i < n; ++i) {
        if (leader != 0) {
            lead[leader] += events[i].second - previous;
        }
        previous = events[i].second;
        ++goals[events[i].team];
        if (goals[1] > goals[2]) {
            leader = 1;
        } else if (goals[2] > goals[1]) {
            leader = 2;
        } else {
            leader = 0;
        }
    }
    if (leader != 0) {
        lead[leader] += 48 * 60 - previous;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N log N) | O(N) |
| replay | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

With N ≤ 100 this runs in microseconds.
