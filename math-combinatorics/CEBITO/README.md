# CEBITO — The Secret Recipe (SPOJ)

https://www.spoj.com/problems/CEBITO/

## Problem

A rooted family tree holds `k` witches, and one unknown witch keeps a secret recipe. Each witch takes `x` minutes to talk and then reports whether she holds the recipe, passed it to a named daughter, or never saw it. Output a complete question plan that never queries an eliminated witch and minimizes the worst-case total time.

Input starts with `k` (`k < 10^6`). Line two gives `Name chats x min.` for the oldest witch. Remaining lines give `Name is the daughter of Mother and chats x min.` in mother-before-daughter order.

Every name has one uppercase letter followed by four lowercase letters, and all names are unique.

Output begins with the first witch to visit. After each witch, print each still-possible answer (`NEVER` or a daughter name) followed recursively by the next plan. Stop each branch when the recipe is found or only one witch remains; whitespace, numbers, and punctuation are ignored.

The table lists the problem constraints and judge limits.

| Item | Value |
| :--- | :--- |
| Witches `k` | `1 <= k < 10^6` (about `10^3` or `10^5` in tests) |
| Chat time `x` | `1 <= x <= 10^6` integer |
| Output size cap | `30 MB` |
| Time limit | `10 s` |
| Memory limit | `1536 MB` |
| Score | `max(x) / worst-case time` |

Each test averages `max(x) / T` across data sets, where `T` is the worst-case time.

Sample input:

```text
5
Alice chats 20 min.
Betty is the daughter of Alice and chats 10 min.
Chloe is the daughter of Alice and chats 10 min.
Marie is the daughter of Chloe and chats 30 min.
Suzie is the daughter of Marie and chats 10 min.
```

Sample output:

```text
Chloe Marie Suzie NEVER Marie NEVER Alice Betty Betty
```

This plan finishes in at most `50` minutes, giving a score of `30 / 50 = 0.6`.

## Idea

Think of a question as cutting a mobile in two so each hanging piece shrinks cheaply per minute spent. Every valid plan forms a rooted elimination tree (a second tree whose edges split the family tree into smaller connected pieces).

The program scores candidate splits by cost per bit of progress, `weight / (log2 reduction)^p`, across several exponents `p`. It then runs exact ranking for equal weights, exact dynamic programming on small pieces, rotations, ancestor promotions, and critical-subtree rebuilds.

Each round targets the costliest root-to-leaf path and lowers local subtree costs until no single rotation, promotion, or rebuild improves it. A naive search tries every remaining witch as the root, which grows exponentially with `k`.

Pairing cost-per-bit splits with targeted local search produces far shorter worst-case plans than static centroid rules.

## Why It Works

1. Every reachable set of suspect witches forms a single connected subtree of the family tree. Querying a witch removes her and splits the remaining suspects into connected components.
2. Each component touches the queried witch through one unique edge of the family tree. `directionSlot` finds that neighbor in `O(1)` when moving upward or via binary search on `childEnter` when moving downward.
3. A single-witch component needs no answer because that witch holds the recipe. If that edge goes to the mother, the printed answer is `NEVER`; otherwise, it is the daughter name.
4. Rotating a child `node` above its parent `parentNode` moves only the single sub-component on the path between them. Accepting a rotation only when `newNodeCost < elimCost[parentNode]` strictly decreases the multiset of subtree costs and cannot cycle.
5. When all weights are equal, `buildSchafferRanking` computes an exact minimum-depth vertex ranking in linear time. When the whole tree is a short path (`<= 600` witches), exact interval dynamic programming finds the global minimum.
6. Every witch appears once as a queried node, and each elimination-tree edge emits one answer token. Total output is `2k - 1` five-letter tokens (`12k - 6` bytes), which stays inside the `30 MB` cap.

The table maps each main formula in the program to its role.

| Term | Formula | Role |
| :--- | :--- | :--- |
| `fastLog2Ratio` | `log2(W / maxW)` (Taylor near `1`) | Measures bits of weight progress |
| `candidateScore` | `(w + mixBeta * avgW) / progress^p` | Balances cheap queries against even splits |
| `elimCost[u]` | `weights[u] + max(elimCost[c])` | Exact worst-case time under `u` |
| `newParentCost` | `weights[p] + max(other, moving)` | Recomputed parent cost after a rotation |
| `newNodeCost` | `weights[v] + max(other, newParentCost)` | Recomputed top cost after a rotation |

Checking exact `elimCost` after every move guarantees that every kept change is valid and lowers the worst-case time.

On the sample tree, querying `Chloe` (`10`) splits the remaining witches into `{Marie, Suzie}` and `{Alice, Betty}`:

```text
Chloe (10)
  -> Marie: Suzie (10)
       -> NEVER: Marie (30)      branch time = 10 + 10 + 30 = 50
  -> NEVER: Alice (20)
       -> Betty: Betty (10)      branch time = 10 + 20 + 10 = 40
Worst-case time T = max(50, 40) = 50, score = 30 / 50 = 0.600000
```

Querying `Suzie` or `Betty` does not drop `T` below `50`, so `50` matches the exact minimum.

## Code

Bulk input reads stdin once in `1 MiB` chunks into a single string buffer.

```cpp
static void readAllInput() {
  inputData.reserve(readChunkBytes);
  char chunk[readChunkBytes];
  while (true) {
    size_t bytesRead = fread(chunk, 1, readChunkBytes, stdin);
    if (bytesRead == 0) break;
    inputData.append(chunk, bytesRead);
  }
}
```

Chunked `fread` calls avoid per-line allocations and handle missing trailing newlines in linear time.

The progress function computes `log2(totalWeight / maxPartWeight)` without calling `log2` for small drops.

```cpp
static inline double fastLog2Ratio(double totalWeight, double maxPartWeight) {
  double fraction = (totalWeight - maxPartWeight) / totalWeight;
  if (fraction <= 0.25) {
    return invLn2 * fraction * (1.0 + fraction * (0.5 + fraction * 0.3333333333333333));
  }
  return log2(totalWeight / maxPartWeight);
}
```

The three-term series stays accurate when `fraction <= 0.25` and keeps the inner split scan fast.

Exact unweighted vertex ranking assigns each node the smallest conflict-free rank bottom-up using bitmasks.

```cpp
static int64_t buildSchafferRanking() {
  vector<int32_t> bfsOrder;
  bfsOrder.reserve(witchCount);
  bfsOrder.push_back(0);
  for (int i = 0; i < witchCount; ++i) {
    int32_t current = bfsOrder[i];
    for (int idx = childStart[current]; idx < childEnd[current]; ++idx) {
      bfsOrder.push_back(childNode[idx]);
    }
  }
  vector<uint64_t> visibleMask(witchCount, 0);
  vector<int32_t> nodeRank(witchCount, 0);
  for (int i = witchCount - 1; i >= 0; --i) {
    int32_t current = bfsOrder[i];
    uint64_t unionMask = 0, duplicateMask = 0;
    for (int idx = childStart[current]; idx < childEnd[current]; ++idx) {
      uint64_t childMask = visibleMask[childNode[idx]];
      duplicateMask |= (unionMask & childMask);
      unionMask |= childMask;
    }
    int32_t chosenRank = (duplicateMask == 0)
      ? __builtin_ctzll(~unionMask)
      : (63 - __builtin_clzll(duplicateMask) + 1 +
       __builtin_ctzll((~unionMask) >> (64 - __builtin_clzll(duplicateMask))));
```

Bit operations track up to `64` visible ranks, which easily covers any tree with `k < 10^6`. Equal-weight instances finish immediately with the exact minimum worst-case time.

Local rotation tests lifting `node` above `parentNode` and accepts only strict local cost drops.

```cpp
static inline bool tryRotateUp(int32_t node) {
  int32_t parentNode = elimParent[node];
  if (parentNode == noNode || elimDegree[parentNode] > maxRotateDegree || elimDegree[node] > maxRotateDegree) {
    return false;
  }
  int32_t towardParentSlot = directionSlot(node, parentNode);
  int32_t movingChild = (towardParentSlot == neverSlot) ? parentElimChild[node] : childElimChild[towardParentSlot];
  int64_t parentOther = maxChildCostExcluding(parentNode, node);
  int64_t nodeOther = maxChildCostExcluding(node, movingChild);
  int64_t movingCost = (movingChild != noNode) ? elimCost[movingChild] : 0;
  int64_t newParentCost = weights[parentNode] + max(parentOther, movingCost);
  int64_t newNodeCost = weights[node] + max(nodeOther, newParentCost);
  if (newNodeCost >= elimCost[parentNode]) return false;
  rotateUpRaw(node);
  elimCost[parentNode] = newParentCost;
  elimCost[node] = newNodeCost;
  propagateCostUp(elimParent[node]);
  return true;
}
```

Checking `maxRotateDegree` skips huge-degree hubs such as star centers so each candidate rotation runs in constant or logarithmic time. The `propagateCostUp` loop stops as soon as an ancestor cost stops changing.

Critical-path discovery collects only nodes that lie on a maximum-cost root-to-leaf path.

```cpp
static void collectCriticalNodes(vector<int32_t>& outNodes, int32_t maxCount) {
  outNodes.clear();
  int64_t globalWorst = elimCost[elimRoot];
  vector<pair<int32_t, int64_t>> stack;
  stack.reserve(256);
  stack.push_back({elimRoot, 0});
  while (!stack.empty() && static_cast<int32_t>(outNodes.size()) < maxCount) {
    pair<int32_t, int64_t> entry = stack.back();
    stack.pop_back();
    int32_t node = entry.first;
    int64_t ancestorCost = entry.second;
    if (ancestorCost + elimCost[node] < globalWorst) continue;
    outNodes.push_back(node);
    int64_t nextAncCost = ancestorCost + weights[node];
    for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) {
      if (nextAncCost + elimCost[child] >= globalWorst) stack.push_back({child, nextAncCost});
    }
  }
```

Capping `outNodes` at `maxCount` prevents runaway work on trees with thousands of tied critical leaves. Promotion and rebuild rounds focus all effort where `T` can drop.

## Complexity

Let `k` be the number of witches and `S` be the number of starting strategies (`21` for `k <= 150000`, `8` otherwise). The table breaks down time and memory by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and parse | `O(k)` | `O(k + 26^5)` |
| Euler tour and child arrays | `O(k)` | `O(k)` |
| Exact ranking (`buildSchafferRanking`) | `O(k * alpha(k))` | `O(k)` |
| Initial split portfolio | `O(S * k log k)` | `O(k)` |
| Exact DP on small pieces (`<= 10`) and paths (`<= 96`) | `O(k)` bounded | `O(1)` |
| Rotations, promotions, and critical rebuilds | `O(k log k)` bounded | `O(k)` |
| Iterative buffered output | `O(k)` | `O(1)` block |
| **Total** | **`O(S * k log k)`** | **`O(k + 26^5)`** |

The name lookup table uses a fixed `47.5 MB`, and all remaining arrays scale linearly with `k`. Exhaustive search over all elimination trees takes exponential time, whereas this multi-phase solver runs in near-linear time.
