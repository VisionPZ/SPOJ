# GONDOR - Gondor (SPOJ)

<https://www.spoj.com/problems/GONDOR/>

## Problem

N sparks lie at integer coordinates. Spark 1 is lit at time 0. Each spark has an archer with S arrows and an instruction list holding all other sparks. When a spark lights, its archer immediately shoots at unlit sparks in instruction order until it runs out of arrows, and an arrow reaches a target after a time equal to the Euclidean distance. Output the time each spark lights, N decimal lines, within 0.01.

| item | bound |
|---|---|
| N | 1 to 100 |
| X, Y | 1 to 1000 |
| S | 1 to 100 |
| instructions | N-1 distinct spark ids |

## Idea

This is an event simulation over arrival times. A min-heap stores `(arrival time, target)` pairs. When an event pops for a spark that is still unlit, that spark lights at the event time and its archer pushes arrival events for the first S unlit sparks of its instruction list.

## Why It Works

1. All arrows from a lit spark leave at the same instant, because shooting time is negligible; only travel time matters.
2. The earliest pending arrival for a spark determines when it lights, since any later arrow finds it already lit.
3. The heap always pops the globally earliest event, so sparks are lit in nondecreasing time order and every launch sees the correct lit set.
4. Each target appears once per instruction list, so at most S arrows per spark are pushed and the simulation terminates after at most N-1 lightings.

## Code

```cpp
    while (!pending.empty()) {
        Event event = pending.top();
        pending.pop();
        int v = event.second;
        if (lit[v]) continue;
        lit[v] = 1;
        when[v] = event.first;
```

```cpp
        for (int j = 0; j < n - 1 && arrows[v] > 0; ++j) {
            int w = order[v][j];
            if (lit[w]) continue;
            double dx = x[v] - x[w];
            double dy = y[v] - y[w];
            pending.push(Event(event.first + std::sqrt(dx * dx + dy * dy), w));
            --arrows[v];
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| simulation | O(N^2 log N) | O(N^2) |
| output | O(N) | O(1) |
