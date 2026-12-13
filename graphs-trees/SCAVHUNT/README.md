# SCAVHUNT - Scavenger Hunt (SPOJ)

<https://www.spoj.com/problems/SCAVHUNT/>

## Problem

Bill's route was split into S − 1 shuffled sheets, each holding two consecutive
steps. For every scenario, rebuild the S-step route from the sheets and print it
after a `Scenario #i:` header, terminated by a blank line.

| item | bound |
|---|---|
| scenarios T | no bound in the statement |
| steps S | 3 to 333 |
| step name | a single string of letters |
| judge time | 1.356 s |
| judge source | 50000 B |

Sample input:

```
2
4
SwimmingPool OldTree
BirdsNest Garage
Garage SwimmingPool
3
Toilet Hospital
VideoGame Toilet
```

Sample output:

```
Scenario #1:
BirdsNest
Garage
SwimmingPool
OldTree

Scenario #2:
VideoGame
Toilet
Hospital

```

## Idea

Each sheet is an edge `first → second`, so the route is one path through all
S steps. The route's first step is the only step never named second; storing
the edges and the in-degree per step, then walking the successors from that
step, prints the route in order.

## Why It Works

1. In a route of S distinct steps, every step but the last is the first of
   exactly one sheet, and every step but the first is the second of exactly one.
2. Therefore exactly one step has in-degree zero, and it is the route's start.
3. Each step has at most one successor, so following the edges from the start
   visits all S steps in route order and stops at the last one.
4. Both maps are local to a scenario, so repeated scenarios cannot leak state.

| term | meaning |
|---|---|
| `following` | first → second edge of a sheet |
| `incoming` | how many sheets name a step second |

## Code

```cpp
    std::string current;
    for (const auto& entry : following) {
      if (incoming.find(entry.first) == incoming.end()) {
        current = entry.first;
        break;
      }
    }
```

```cpp
      const auto found = following.find(current);
      if (found != following.end()) current = found->second;
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(S) expected | O(S) |
| all scenarios | O(sum of S) expected | O(max S) |

| measure | Big O |
|---|---|
| time | linear in the sheets of a scenario |
| space | linear in the steps of one scenario |
