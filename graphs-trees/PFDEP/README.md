# PFDEP - Project File Dependencies (SPOJ)

<https://www.spoj.com/problems/PFDEP/>

## Problem

N tasks (at most 100) and M rules `T0 k T1 ... Tk` meaning T0 depends on the listed tasks. Print an order where every dependency comes first, breaking ties between independent tasks by smaller number.

| item | bound |
|---|---|
| tasks N | at most 100 |
| rules M | at most 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5 4
3 2 1 5
2 2 5 3
4 1 3
5 1 1
```

Output:

```
1 5 3 2 4
```

## Idea

Kahn's algorithm with a min-priority queue: repeatedly take the smallest task whose dependencies are all done, then release its dependents.

## Why It Works

1. A task can run exactly when its indegree (unfinished dependencies) is zero.
2. Taking the smallest ready task is the required tie-break between mutually independent tasks.
3. Acyclic input means every task eventually becomes ready, so the order is a full permutation.
4. The priority queue always exposes the smallest ready task in O(log N).

| term | meaning |
|---|---|
| `indegree` | unfinished dependencies |
| `dependents` | reverse edges |
| `available` | min-heap of ready tasks |

## Code

```cpp
  while (!available.empty()) {
    const int task = available.top();
    available.pop();
    if (!first) std::printf(" ");
    first = false;
    std::printf("%d", task);
    for (const int next : dependents[task]) {
      if (--indegree[next] == 0) available.push(next);
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((N + M) log N) | O(N + M) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N + M) |
