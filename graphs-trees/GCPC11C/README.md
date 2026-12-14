# GCPC11C (SPOJ)

<https://www.spoj.com/problems/GCPC11C/>

## Problem

For each test case there are n switches/levers numbered 1 to n and h hints `a b` meaning lever a must be pulled before lever b. Print the unique pull order, `missing hints` when more than one order satisfies the hints, or `recheck hints` when no order does.

| item | bound |
|---|---|
| test cases C | at most 30 |
| levers n | at most 10000 |
| hints h | at most 100000 |
| judge limit | 1.666 s, 1536 MB, 50000 B source |

Sample:

```
3
3 2
1 2
3 1
3 1
1 2
3 2
1 2
2 1
```

Output:

```
3 1 2
missing hints
recheck hints
```

## Idea

Kahn's algorithm with a plain stack of ready levers: count the indegree of every lever, push all levers with indegree zero, then repeatedly emit one ready lever and decrement the indegree of its successors. A second ready lever at any moment means the order is not unique; emitted levers fewer than n mean a cycle.

## Why It Works

1. A lever is ready exactly when every hint pointing at it has had its source pulled, so any order of ready levers respects all hints.
2. When two levers are ready at once they do not depend on each other, so both orders are valid, which makes the sequence non-unique; if at most one is ever ready every step is forced and the order is unique.
3. Levers left with positive indegree after the process lie on or behind a cycle, so no valid order exists, and the statement gives `recheck hints` priority over `missing hints`.
4. Each hint is relaxed exactly once, and every lever is pushed and popped once.

| term | meaning |
|---|---|
| `indegree` | hints not yet satisfied for a lever |
| `dependents` | levers that must come after |
| `available` | ready levers |
| `multiple` | two or more ready levers seen |

## Code

```cpp
    while (!available.empty()) {
      if (available.size() > 1) multiple = true;
      const int node = available.back();
      available.pop_back();
      order.push_back(node);
      for (const int next : dependents[node]) {
        if (--indegree[next] == 0) available.push_back(next);
      }
    }
```

```cpp
    if (static_cast<int>(order.size()) < switchCount) {
      output += "recheck hints\n";
    } else if (multiple) {
      output += "missing hints\n";
    } else {
      for (int index = 0; index < switchCount; index++) {
        if (index > 0) output += ' ';
        output += std::to_string(order[index]);
      }
      output += '\n';
    }
```

## Complexity

| measure | Big O |
|---|---|
| time | O(n + h) per test case |
| space | O(n + h) |
