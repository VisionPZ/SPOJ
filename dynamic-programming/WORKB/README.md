# WORKB - Working in Beijing (SPOJ)

<https://www.spoj.com/problems/WORKB/>

## Problem

Mr. M works in Beijing and must attend important one-day events in Shanghai. A one-way flight between the cities costs `a`, and every day spent away from Beijing costs `b` in lost salary. He starts and ends in Beijing, and between two events he may either fly back and forth or stay in Shanghai and wait. For each test case, print the minimum total cost as `Case #k: cost`.

| item | bound |
|---|---|
| n per case | 1 to 100000 |
| a | 1 to 10^9 |
| b | 1 to 100 |
| dates t_i | 0 to 10^7, strictly increasing |
| cases T | given by the first integer |

Sample:

```
2
1 10 10
5
5 10 2
5 10 15 65 70
```

Output:

```
Case #1: 30
Case #2: 74
```

## Idea

A trip to Shanghai covers a contiguous block of events. For a block from day `s` to day `e` it costs one round trip plus the lost salary of every day in Shanghai, event days included: `2a + b*(e - s + 1)`. Splitting a block at a gap of `g` days replaces `b*g` of stay cost by a new round trip and one more event day, `2a + b`. The choice is independent per gap, so the answer is

`a + b + sum over gaps min(b*g, 2a + b) + a`.

## Why It Works

1. Any schedule is a partition of the events into trips, each a contiguous block, because flying home in the middle of a block would only add cost.
2. A block from `s` to `e` costs `2a + b*(e - s + 1)`, which equals `2a + b + b*sum of its inner gaps`.
3. The formula `a + b + sum min(b*g, 2a + b) + a` charges `2a + b` for every split gap and `b*g` for every merged gap, which is the same total for every partition.
4. Since each gap contributes independently, choosing the cheaper of the two options per gap is globally optimal; ties cost the same either way.
5. All values fit in 64 bits: at most `100000 * (2*10^9 + 100)`, about `2*10^14`.

| term | meaning |
|---|---|
| `g` | days between two consecutive events |
| `roundTrip` | `2a + b`, the cost of splitting at a gap |
| `stayCost` | `b*g`, the cost of staying through a gap |

## Code

```cpp
    std::int64_t totalCost = flightCost + daySalary;
    const std::int64_t roundTrip = 2 * flightCost + daySalary;
```

```cpp
      const std::int64_t stayCost = daySalary * (currentDate - previousDate);
      totalCost += stayCost < roundTrip ? stayCost : roundTrip;
```

```cpp
    totalCost += flightCost;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of events |
| space | O(1) beyond the fixed input buffer |
