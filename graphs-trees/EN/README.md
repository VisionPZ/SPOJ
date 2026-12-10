# EN — Entrapment (SPOJ)

<https://www.spoj.com/problems/EN/>

## Problem

A one-way road map connects planets. Every route from planet `1` to planet `n` has to cross some planets. Find the planet closest to `1`, other than `1` itself, that lies on every route. If every route shares no planet except the two ends, the answer is planet `n`.

The input starts with `t`, the number of maps. Each map starts with `n` and `m`, the planet count and the connection count. Then `m` lines follow, each a one-way connection `p q` from planet `p` to planet `q`. Planet `1` is the start and planet `n` is the destination, and at least one route always exists.

The output is one line per map: the index of the required planet.

| Limit | Value |
|---|---|
| Test cases `t` | ≤ 20 |
| Planets `n` | 2 ≤ n ≤ 30011 |
| Connections `m` | ≤ 100011 |
| Time | 1 s |
| Memory | 1536 MB |
| Source | 50000 bytes |

Sample:

```
Input:
2
3 2
1 3
3 2
4 4
1 3
3 4
1 2
2 4

Output:
3
4
```

## Idea

Picture a river that splits into many branches and later rejoins. The first place where all water must pass through one narrow channel is the planet the convoy cannot avoid.

The trick is to turn the map around. Reverse every one-way connection, so the destination becomes the start. Now a planet lies on every route from `1` to `n` exactly when it dominates `1` in the reversed map.

The algorithm is the **dominator tree** of the reversed map, built with Lengauer–Tarjan in O((n + m) log n) per map. The immediate dominator of planet `1` is the closest unavoidable planet, which is the answer.

The naive way deletes each candidate planet and runs a search again, which costs O(n(n + m)) per map.

## Why It Works

1. In a map with a start `s`, a planet `d` **dominates** a planet `v` when every route from `s` to `v` crosses `d`.
2. Reverse every connection and start at `n`. A route from `n` to `1` in the reversed map is a route from `1` to `n` read backward. So the dominators of `1` are exactly the planets shared by all routes.
3. The **immediate dominator** is the closest dominator. It is the first planet after `1` that every route must cross.
4. If the only shared planet is `n`, the immediate dominator is `n` itself, and the answer is `n`.

| Term | Meaning |
|---|---|
| Dominator | Planet on every route from `1` to `n` |
| Immediate dominator | Closest dominator; the first unavoidable stop |
| Reversed graph | Every connection flipped, so `n` is the source |
| Answer | Immediate dominator of `1`, or `n` when it is the source |

Worked example: `n = 6` with connections `1→2, 2→3, 2→4, 3→5, 4→5, 5→6`.

- Forward routes: `1-2-3-5-6` and `1-2-4-5-6`.
- Planets on every forward route: `1, 2, 5, 6`.
- Reversed connections: `2→1, 3→2, 4→2, 5→3, 5→4, 6→5`.
- Dominator sets in the reversed map rooted at `6`: `1: {1,2,5,6}`, `2: {2,5,6}`, `5: {5,6}`, `6: {6}`.
- Dominator chain from `1` up to `6`: `1 → 2 → 5 → 6`, so the immediate dominator of `1` is `2`.

The answer is `2`: every route leaves `1` through `2`, while `5` is crossed later.

## Code

The input layer reads all of standard input in 64 KiB blocks into one string.

```cpp
    std::string inputData;
    char readChunk[1 << 16];
    size_t chunkLength;
    while ((chunkLength = fread(readChunk, 1, sizeof readChunk, stdin)) > 0) {
        inputData.append(readChunk, chunkLength);
    }
```

The scanner walks that string once and builds each integer by hand.

```cpp
    auto nextInt = [&inputData, &scanPos]() {
        while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
            ++scanPos;
        }
        int value = 0;
        while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };
```

Each map owns adjacency lists sized from its own `n` and `m`, so a hidden test larger than the statement cannot overflow a fixed table.

```cpp
    void init(int vertexCount, int edgeCountWanted) {
        head.assign(vertexCount + 1, -1);
        to.resize(edgeCountWanted);
        next.resize(edgeCountWanted);
        edgeCount = 0;
    }

    void addEdge(int fromVertex, int toVertex) {
        to[edgeCount] = toVertex;
        next[edgeCount] = head[fromVertex];
        head[fromVertex] = edgeCount;
        ++edgeCount;
    }
```

The depth-first search is iterative, so a chain of 30011 planets cannot overflow the call stack. Each discovery numbers the planet and records its parent.

```cpp
            if (dfsNumber[nextVertex] == 0) {
                parent[nextVertex] = dfsVertexStack[stackTop];
                ++dfsCounter;
                dfsNumber[nextVertex] = dfsCounter;
                dfsOrder[dfsCounter] = nextVertex;
                semi[nextVertex] = dfsCounter;
                ++stackTop;
                dfsVertexStack[stackTop] = nextVertex;
                dfsEdgeStack[stackTop] = reverseGraph.head[nextVertex];
            }
```

Path compression keeps the near-linear bound. The path is collected first and updated from the deepest node back.

```cpp
static void compress(int vertex) {
    int pathTop = 0;
    int current = vertex;
    while (ancestor[ancestor[current]] != 0) {
        pathNodes[pathTop] = current;
        ++pathTop;
        current = ancestor[current];
    }
    while (pathTop > 0) {
        --pathTop;
        int node = pathNodes[pathTop];
        int parentNode = ancestor[node];
        if (semi[label[parentNode]] < semi[label[node]]) {
            label[node] = label[parentNode];
        }
        ancestor[node] = ancestor[parentNode];
    }
}
```

`eval` returns the vertex with the smallest semi-dominator number on the compressed path.

```cpp
static int eval(int vertex) {
    if (ancestor[vertex] == 0) {
        return label[vertex];
    }
    compress(vertex);
    return label[vertex];
}
```

The main pass processes vertices in reverse DFS order. It updates each semi-dominator, empties the matching bucket, and links the vertex to its parent.

```cpp
        int semiVertex = dfsOrder[semi[currentVertex]];
        bucketNext[currentVertex] = bucketHead[semiVertex];
        bucketHead[semiVertex] = currentVertex;
        int bucketIdx = bucketHead[currentVertex];
        while (bucketIdx != -1) {
            int childVertex = bucketIdx;
            int candidate = eval(childVertex);
            if (semi[childVertex] == semi[candidate]) {
                idom[childVertex] = currentVertex;
            } else {
                idom[childVertex] = candidate;
            }
            bucketIdx = bucketNext[childVertex];
        }
        bucketHead[currentVertex] = -1;
        if (parent[currentVertex] != 0) {
            link(parent[currentVertex], currentVertex);
        }
        --idx;
```

The result is the immediate dominator of planet `1`. A zero means `1` sits directly under the destination, so the destination is printed.

```cpp
        int resultVertex = idom[1];
        if (resultVertex == 0) {
            resultVertex = planetCount;
        }
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan one map | O(n + m) | O(n + m) |
| Iterative DFS numbering | O(n + m) | O(n + m) |
| Lengauer–Tarjan pass | O((n + m) log n) | O(n + m) |
| Second idom pass | O(n) | O(1) |
| **Total per map** | **O((n + m) log n)** | **O(n + m)** |

Big O: O((n + m) log n) time per map and O(n + m) space. With the statement bounds, the log factor stays small.

The naive way removes each candidate and searches again, O(n(n + m)) per map. The dominator tree answers every candidate in one pass.
