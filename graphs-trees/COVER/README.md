# COVER — K-path Cover (SPOJ)

<https://www.spoj.com/problems/COVER/>

## Problem

Pick exactly `k` directed edges so no two start at the same vertex and no two end at the same vertex. The cost of an edge is the sum of its two endpoint costs; find the smallest total cost of such a cover.

Input starts with the case count. Each case gives `k`, `n`, `m`, then `n` vertex costs and `m` edges. Output the minimum cost, or NONE when no cover exists.

| Item | Bound |
|---|---|
| Cases | 1 to 20 |
| Cover size `k` | 1 to 100 |
| Vertices `n` | 1 to 10000 |
| Edges `m` | 0 to 1000000 |
| Vertex costs | -100000 to 100000 |
| Judge limit | 1.205 s, 1536 MB |

The edge count drives each scan; the cover size sets how many scans run.

The sample input:

```
1
4 6 9
5
4
6
10
2
3
1 2
1 4
2 4
3 2
4 3
5 4
6 3
5 6
6 5
```

The sample output:

```
33
```

## Idea

Only the first and last vertices of an augmenting chain add cost. Every middle vertex leaves one edge and joins another, so its cost cancels.

Picture sliding a row of dominoes: you pay for the first tile you push and the last tile that stops the row.

The algorithm keeps a matching of chosen edges and repeatedly augments it. Each augmentation floods the alternating graph from free start vertices in increasing cost, then takes the cheapest reachable free end. One flood costs `O(n + m)`.

An ordinary min-cost flow runs a heap-based search over all arcs for every augmentation. The cancellation here removes the heap and most reverse arcs.

Cheap endpoint pairs and a simple flood give each new edge at its true minimum cost.

## Why It Works

1. Edge `u -> v` costs `cost[u] + cost[v]`, so a cover's total is the sum of its chosen endpoint costs.
2. An augmenting path starts at an unmatched start vertex `s` and ends at an unmatched end vertex `t`, alternating through matched pairs.
3. Swapping along that path adds one edge. Every middle vertex leaves one matched edge and enters another, so its cost appears once with each sign and cancels.
4. The increase is therefore `cost[s] + cost[t]`. The cheapest augmentation is the cheapest reachable free pair.
5. Flooding from free starts in increasing cost gives each right vertex the smallest reachable start cost. Successive cheapest augmentations give the minimum-cost cover of every size.

The arrays used by one flood:

| Term | Meaning |
|---|---|
| `leftMatch`, `rightMatch` | chosen partner of each start vertex and end vertex |
| `leftLabel`, `rightLabel` | cost of the cheapest free start reaching a vertex |
| `rightFromLeft`, `leftFromRight` | predecessor used to rebuild the augmenting path |
| `minimumFreeRight` | cheapest unmatched end, used to stop the start loop |
| `totalCost` | sum of all augmentation costs |

The table shows why one flood needs no distance heap.

A script-generated trace of the sample case:

```
augment 5 -> 6, cost 2 + 3 = 5
augment 6 -> 5, cost 3 + 2 = 5
augment 1 -> 2, cost 5 + 4 = 9
augment 2 -> 4, cost 4 + 10 = 14
total 5 + 5 + 9 + 14 = 33
```

The four chosen edges have distinct starts and distinct ends, and their total matches the sample.

## Code

`infiniteLabel` marks unseen vertices and `flushBlockBytes` bounds each output write.

```cpp
#include <bits/stdc++.h>
using namespace std;

const int infiniteLabel = 1000000000;
const size_t flushBlockBytes = 1 << 18;
```

**Input reader.** One bulk read fills the buffer, and the scanner handles negative costs.

```cpp
struct InputData {
  string content;
  size_t position;
  InputData() : position(0) {
    char chunk[1 << 16];
    size_t received;
    while ((received = fread(chunk, 1, sizeof(chunk), stdin)) > 0) content.append(chunk, received);
  }
  int nextInt() {
    while (position < content.size() && (content[position] < '0' || content[position] > '9') && content[position] != '-') ++position;
    int sign = 1;
    if (position < content.size() && content[position] == '-') { sign = -1; ++position; }
    int value = 0;
    while (position < content.size() && content[position] >= '0' && content[position] <= '9') {
      value = value * 10 + (int(content[position]) - 48);
      ++position;
    }
    return value * sign;
  }
};
```

The sign branch preserves negative vertex costs. No token object is built while scanning.

**Case setup.** Read costs and edges, remove duplicate targets, and sort vertices by cost.

```cpp
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  InputData inputData;
  string outputBuffer;
  const int caseCount = inputData.nextInt();
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    const int coverSize = inputData.nextInt();
    const int vertexCount = inputData.nextInt();
    const int edgeCount = inputData.nextInt();
    vector<int> vertexCost(vertexCount);
    for (int vertex = 0; vertex < vertexCount; ++vertex) vertexCost[vertex] = inputData.nextInt();

    vector<vector<int>> adjacency(vertexCount);
    for (int edgeIndex = 0; edgeIndex < edgeCount; ++edgeIndex) {
      const int startVertex = inputData.nextInt() - 1;
      const int endVertex = inputData.nextInt() - 1;
      adjacency[startVertex].push_back(endVertex);
    }
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      auto &list = adjacency[vertex];
      sort(list.begin(), list.end());
      list.erase(unique(list.begin(), list.end()), list.end());
    }

    vector<int> leftByCost(vertexCount), rightByCost(vertexCount);
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      leftByCost[vertex] = vertex;
      rightByCost[vertex] = vertex;
    }
    sort(leftByCost.begin(), leftByCost.end(), [&](int first, int second) {
      if (vertexCost[first] != vertexCost[second]) return vertexCost[first] < vertexCost[second];
      return first < second;
    });
    sort(rightByCost.begin(), rightByCost.end(), [&](int first, int second) {
      if (vertexCost[first] != vertexCost[second]) return vertexCost[first] < vertexCost[second];
      return first < second;
    });

    vector<int> leftMatch(vertexCount, -1), rightMatch(vertexCount, -1);
    vector<int> leftLabel(vertexCount), rightLabel(vertexCount);
    vector<int> rightFromLeft(vertexCount), leftFromRight(vertexCount);
    vector<int> queueNodes(vertexCount * 2);
    long long totalCost = 0;
    bool possible = true;
```

Vertices become zero-based on input. Sorted orders make the flood visit cheap free starts first, and `queueNodes` holds each vertex once per flood.

**Augmentation.** Flood from free starts, keep the cheapest reachable pair, and swap along its path.

```cpp
    for (int unit = 0; unit < coverSize; ++unit) {
      int minimumFreeRight = infiniteLabel;
      for (int right : rightByCost) {
        if (rightMatch[right] == -1) { minimumFreeRight = vertexCost[right]; break; }
      }
      if (minimumFreeRight == infiniteLabel) { possible = false; break; }

      fill(leftLabel.begin(), leftLabel.end(), infiniteLabel);
      fill(rightLabel.begin(), rightLabel.end(), infiniteLabel);
      long long bestCost = (long long)4 * infiniteLabel;
      vector<pair<int, int>> bestPath;
      int bestStart = -1, bestEnd = -1;

      for (int source : leftByCost) {
        if (leftMatch[source] != -1) continue;
        const int sourceCost = vertexCost[source];
        if ((long long)sourceCost + minimumFreeRight >= bestCost) break;
        if (leftLabel[source] < infiniteLabel) continue;

        leftLabel[source] = sourceCost;
        int queueHead = 0, queueTail = 0;
        queueNodes[queueTail++] = source;
        int bestRightCost = infiniteLabel;
        int bestRight = -1;

        while (queueHead < queueTail) {
          const int node = queueNodes[queueHead++];
          if (node < vertexCount) {
            for (int right : adjacency[node]) {
              if (rightLabel[right] > sourceCost) {
                rightLabel[right] = sourceCost;
                rightFromLeft[right] = node;
                queueNodes[queueTail++] = vertexCount + right;
              }
              if (rightMatch[right] == -1 && vertexCost[right] < bestRightCost) {
                bestRightCost = vertexCost[right];
                bestRight = right;
              }
            }
          } else {
            const int right = node - vertexCount;
            const int matchedLeft = rightMatch[right];
            if (matchedLeft != -1 && leftLabel[matchedLeft] > sourceCost) {
              leftLabel[matchedLeft] = sourceCost;
              leftFromRight[matchedLeft] = right;
              queueNodes[queueTail++] = matchedLeft;
            }
          }
        }

        if (bestRight != -1 && (long long)sourceCost + bestRightCost < bestCost) {
          bestCost = (long long)sourceCost + bestRightCost;
          bestStart = source;
          bestEnd = bestRight;
          vector<pair<int, int>> path;
          int currentRight = bestRight;
          while (true) {
            const int left = rightFromLeft[currentRight];
            path.push_back(make_pair(left, currentRight));
            if (leftMatch[left] == -1) break;
            currentRight = leftFromRight[left];
          }
          reverse(path.begin(), path.end());
          bestPath = path;
        }
      }

      if (bestStart == -1) { possible = false; break; }
      for (const auto &pairValue : bestPath) {
        leftMatch[pairValue.first] = pairValue.second;
        rightMatch[pairValue.second] = pairValue.first;
      }
      totalCost += bestCost;
    }
```

The bound on `sourceCost` stops the loop once no later start can beat `bestCost`. Predecessor arrays rebuild one augmenting path, and the swap raises the cover size by one.

**Output.** Write one answer per case and flush in blocks.

```cpp
    if (possible) {
      outputBuffer += to_string(totalCost);
      outputBuffer += '\n';
    } else {
      outputBuffer += "NONE\n";
    }
    if (outputBuffer.size() >= flushBlockBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  outputBuffer.clear();
  return 0;
}
```

A failed augmentation writes NONE. The final write covers the buffer tail.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over `m` edges | input bytes |
| Edge cleanup | sort each adjacency list | `m` targets |
| Cost ordering | sort `n` vertices twice | `2n` indices |
| One augmentation | flood `n` vertices and `m` targets | `4n` label arrays |
| Output | one write per block | block buffer |

The flood dominates, and cleanup is paid once per case.

| Measure | Big O |
|---|---|
| Time | `O(m log m + k * (n + m))` per case |
| Space | `O(n + m)` per case |

A heap-based min-cost flow rescans every arc, including dead reverse arcs, for each of the `k` augmentations.
