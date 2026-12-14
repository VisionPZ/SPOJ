# ANARC08F - Einbahnstrasse (SPOJ)

<https://www.spoj.com/problems/ANARC08F/>

## Problem

A city of N locations has C broken cars and R one-way or two-way roads. The second line lists the garage followed by the C car locations. The tow truck handles the calls in order: it drives from the garage to the car and tows it back, so every car costs the shortest garage-to-car distance plus the shortest car-to-garage distance. Print `k. V` for each test case; `0 0 0` ends the input.

| item | bound |
|---|---|
| locations N | 0 < N < 100 |
| broken cars C | 0 <= C < 1000 |
| roads R | R < 10000 |
| road length v | 1 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4 2 5
NewTroy Midvale Metrodale
NewTroy   <-20-> Midvale
Midvale   --50-> Bakerline
NewTroy    <-5-- Bakerline
Metrodale <-30-> NewTroy
Metrodale  --5-> Bakerline
0 0 0
```

Output:

```
1. 80
```

## Idea

Each car is towed home on its own, so the answer is the sum over cars of `d(garage, car) + d(car, garage)`. One Dijkstra on the road graph gives the outward distances, one Dijkstra on the reversed graph gives the return distances. The direction of a road is read from the first and last characters of its arrow token and the length from its digits.

## Why It Works

1. Between two calls the truck is back at the garage, so the trips for different cars are independent and their shortest paths add.
2. Towing a car from X to the garage uses the shortest X-to-garage route, which is exactly the shortest garage-to-X distance in the reversed graph.
3. Dijkstra is exact with non-negative lengths, and parallel roads stay separate edges, so the cheapest one is chosen automatically.
4. Locations are interned by name, so repeated names, such as a car parked at the garage or several cars at one place, share a single node.

| term | meaning |
|---|---|
| `forward` | road graph in the written direction |
| `backward` | the same roads reversed |

## Code

```cpp
    for (const std::pair<int, int>& edge : graph[current.second]) {
      long long candidate = current.first + edge.second;
      if (candidate < distance[edge.first]) {
        distance[edge.first] = candidate;
        pending.push(State(candidate, edge.first));
      }
    }
```

```cpp
      bool hasLeft = arrow[0] == '<';
      bool hasRight = arrow[std::strlen(arrow) - 1] == '>';
```

```cpp
      if (fromGarage[place] < INF) {
        total += fromGarage[place];
      }
      if (toGarage[place] < INF) {
        total += toGarage[place];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((N + R) log N) | O(N + R) |

| measure | Big O |
|---|---|
| time | O((N + R) log N) per test case |
| space | O(N + R) |
