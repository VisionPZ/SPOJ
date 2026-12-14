# STC10 - Towns (SPOJ)

<https://www.spoj.com/problems/STC10/>

## Problem

A connected undirected graph has N towns and M roads. For every town i, output how many of the N*(N-1) ordered citizen visits become impossible when town i is blocked.

| item | bound |
|---|---|
| N | 1 to 100000 |
| M | 1 to 500000 |
| time | 1s |
| memory | 1536MB |

Sample input:

```
5 5
1 2
2 3
1 3
3 4
4 5
```

Sample output:

```
8
8
16
14
8
```

## Idea

Blocking town v splits the graph into connected components. A visit fails exactly when its two endpoints land in different components, or when one endpoint is v itself. A component of size k still allows k*(k-1) ordered visits, so:

```
answer(v) = N*(N-1) - sum over components of G-v of k*(k-1)
```

A DFS low-link pass yields those components for every v at once. Each DFS child c with `low[c] >= disc[v]` roots a subtree of size `size[c]` that becomes its own component when v is removed; all remaining vertices stay together in one component of size `N-1-sum(size[c])`. For the root every child passes the test, so the remaining part is empty. The DFS is iterative, so a 100000-vertex path cannot overflow the stack.

## Why It Works

1. `low[c] >= disc[v]` means the subtree of c has no back edge to a vertex above v, so removing v disconnects that whole subtree.
2. Subtrees of different qualifying children share no vertex, and every non-qualifying child keeps a back edge to an ancestor of v, so it joins the single remaining component.
3. Sizes are accumulated on the DFS stack as subtrees finish, giving every component size in one O(N+M) pass.
4. Visits that remain possible are exactly the ordered pairs inside each component, so subtracting them from N*(N-1) counts the visits that could not take place.
5. Answers reach 9999900000, so all arithmetic is done in 64-bit integers.

## Code

The subtree separation test at the moment a DFS child finishes:

```cpp
          if (low[v] >= disc[p]) {
            separatedSize[p] += size[v];
            separatedPairs[p] += static_cast<long long>(size[v]) * (size[v] - 1);
          }
```

The final per-vertex answer:

```cpp
  long long total = static_cast<long long>(n) * (n - 1);
  for (int v = 1; v <= n; ++v) {
    long long rest = n - 1 - separatedSize[v];
    long long answer = total - separatedPairs[v] - rest * (rest - 1);
    std::printf("%lld\n", answer);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| read input | O(M) | O(M) |
| iterative DFS | O(N + M) | O(N + M) |
| output | O(N) | O(1) |
| total | O(N + M) | O(N + M) |
