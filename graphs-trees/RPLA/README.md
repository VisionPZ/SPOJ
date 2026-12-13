# RPLA - Employee ranks (SPOJ)

<https://www.spoj.com/problems/RPLA/>

## Problem

Employees are numbered `0` to `N-1` and linked by `R` relations `R1 R2` meaning employee `R1` ranks lower than employee `R2`. Rank `1` is the boss, who is not bullied by anybody, and every other rank is one more than the highest rank directly above it. Output each scenario as `Scenario #i:` followed by `rank employee` lines, ordered by rank and then by employee number.

| item | bound |
|---|---|
| cases T | unbounded, read until the count is exhausted |
| N | 1 to 1000 |
| R | 1 to 10000 |
| time | 1 s |
| source | 50000 B |

Sample:

```
2

5 6
2 0
2 4
1 4
1 2
3 2
4 0

5 4
1 0
2 0
3 2
4 2
```

Output:

```
Scenario #1:
1 0
2 4
3 2
4 1
4 3
Scenario #2:
1 0
2 1
2 2
3 3
3 4
```

## Idea

Direct every relation from the higher-ranked employee to the lower-ranked one. A rank is the length of the longest chain ending at an employee, so the answer is a longest-path layering of a DAG: sources get rank `1`, and every other employee gets one more than the maximum rank of its superiors. Kahn's topological order computes this in one pass, because a node is released only after all of its superiors are final. Employees are then bucketed by rank and printed in increasing number order.

## Why It Works

1. An employee with no superior is a boss and has rank `1`.
2. When a superior `u` is processed, every successor `v` gets `rank[v] = max(rank[v], rank[u] + 1)`.
3. A successor enters the queue only when its last superior has been processed, so every rank is final before it is emitted.
4. Every employee of a DAG is emitted, so all ranks are assigned.
5. Buckets are filled in increasing employee order, which gives the required ordering inside each rank.

| term | meaning |
|---|---|
| `below[u]` | employees ranking lower than `u` |
| `waiting[v]` | number of superiors of `v` not processed yet |
| `rank[v]` | longest superior chain ending at `v`, plus one |

## Code

```cpp
      for (int next : below[current]) {
        rank[next] = std::max(rank[next], rank[current] + 1);
        waiting[next]--;
        if (waiting[next] == 0) ready.push(next);
      }
```

```cpp
    std::vector<std::vector<int>> byRank(employeeCount + 1);
    for (int employee = 0; employee < employeeCount; employee++) {
      byRank[rank[employee]].push_back(employee);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(N + R) | O(N + R) |
| all scenarios | O(sum(N + R)) | O(max(N + R)) |

| measure | Big O |
|---|---|
| time | linear in employees plus relations |
| space | adjacency list of `R` entries and `N` counters |
