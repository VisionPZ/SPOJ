# OPTSUB — Optimal Connected Subset (SPOJ)

<https://www.spoj.com/problems/OPTSUB/>

## Problem

Given a singular set V of N integer grid points (any two points are joined by exactly one pathway, so V is a tree under 4-neighbour adjacency), each with an integer score, find a connected subset B of V with the maximum total score.

Input is T cases, each N followed by N lines `x y score`. Output the best total per case.

| item | bound |
|---|---|
| points N | up to 1000 |
| coordinates | -10^6 to 10^6 |
| score | -100 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5
0 0 -2
0 1 1
1 0 1
0 -1 1
-1 0 1
```

Output:

```
2
```

## Idea

Because V is a tree, root it anywhere and compute for each node the best connected subset inside its subtree that contains the node: its own score plus every child contribution that is positive. The answer is the maximum over all nodes.

## Why It Works

1. Any connected subset has a unique highest node in the rooted tree, and it contains that node.
2. Inside that node's subtree, the subset splits into independent child branches, each either absent or a connected subset containing the child.
3. Keeping a child branch only when its best value is positive is optimal, since branches do not interact.
4. The recurrence `value[v] = score[v] + sum(max(0, value[child]))` therefore gives the best subset for each top node, and the maximum over top nodes covers all connected subsets.

| term | meaning |
|---|---|
| `order` | breadth-first order from each component root |
| `parent` | tree parent in that order |
| `best[v]` | best connected subset inside v's subtree containing v |
| `answer` | maximum of `best` over all nodes |

## Code

**Building the grid adjacency.** An injective integer key maps each point to its index.

```cpp
    for (int index = 0; index < pointCount; index++) {
      for (int direction = 0; direction < 4; direction++) {
        const long long key = static_cast<long long>(points[index].x + dx[direction]) * 4000003 +
                              (points[index].y + dy[direction]);
        const auto found = indexOf.find(key);
        if (found != indexOf.end()) neighbors[index].push_back(found->second);
      }
    }
```

**The tree DP.** Children are processed before parents by walking the order backwards.

```cpp
    std::vector<int> best(pointCount);
    int answer = -1000000000;
    for (int position = static_cast<int>(order.size()) - 1; position >= 0; position--) {
      const int node = order[position];
      int value = points[node].score;
      for (const int next : neighbors[node]) {
        if (parent[next] == node && best[next] > 0) value += best[next];
      }
      best[node] = value;
      answer = std::max(answer, value);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| adjacency | O(N) expected with the hash map | O(N) |
| tree DP | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) expected per case |
| space | O(N) |

Each point is touched once for its four neighbours and once in the DP.
