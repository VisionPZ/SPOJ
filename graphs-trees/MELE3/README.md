# MELE3 - Elevators (SPOJ)

<https://www.spoj.com/problems/MELE3/>

## Problem

A solitaire of K floors (K up to 1000) has N elevators (N up to 50000). Elevator i shuttles between floors A_i and B_i, taking 5 seconds per floor, starting at A_i at time 0 and reversing at each endpoint forever. Mirko starts on floor 1 at time 0 and wants the earliest time to reach floor K. He can leave an elevator only at its endpoints, and can change elevators only on a floor shared by both; if the other elevator is there at that moment the change is free, otherwise he waits on the floor.

Sample:

```
10 4
1 5
5 10
5 7
7 10
```

Output:

```
45
```

## Idea

An elevator with span d = B - A has period 10d: it is at A (leaving upward) at times t = 0 (mod 10d) and at B (leaving downward) at t = 5d (mod 10d). Reaching floor f earlier can never be worse than reaching it later, because Mirko may always wait, so Dijkstra over floors with dist[1] = 0 is enough. Relaxing an elevator from floor f to the opposite endpoint g costs the wait until the elevator is at f plus the ride 5d.

| symbol | meaning |
|---|---|
| `span` | B - A |
| `period` | 10 * span |
| `phase` | 0 at A, 5 * span at B |
| `wait` | (phase - when) mod period |

## Why It Works

1. Every elevator position is a function of absolute time only: at A when t is a multiple of 10d, at B when t is 5d above a multiple of 10d.
2. Standing on a floor, Mirko can board any elevator that is at that floor, so the only state that matters is (floor, earliest arrival time).
3. If floor f is reachable at time t, every plan from a later time is still available from t by waiting, so keeping one earliest distance per floor loses nothing.
4. Each elevator edge waits exactly until the next departure at f and then rides to the other endpoint, which is the fastest that elevator can deliver, so Dijkstra on these edges returns the true minimum.

## Code

```cpp
      long long span = upper[elevator] - lower[elevator];
      long long period = 10 * span;
      long long phase = lower[elevator] == floor ? 0 : 5 * span;
      long long wait = ((phase - when) % period + period) % period;
```

```cpp
      long long arrival = when + wait + 5 * span;
      if (arrival < best[target]) {
        best[target] = arrival;
        pending.push({arrival, target});
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| graph build | O(N) | O(N + K) |
| Dijkstra | O((N + K) log K) | O(N + K) |

| measure | Big O |
|---|---|
| time | O(N log K) |
| space | O(N + K) |
