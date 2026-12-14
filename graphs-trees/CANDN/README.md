# CANDN - Charly and Nito (SPOJ)

<https://www.spoj.com/problems/CANDN/>

## Problem

An undirected weighted city graph with J junctions and S streets. The bar is at B, Charly's home at C, Nito's home at N. Each friend walks a shortest path from the bar to his own home. Maximize the distance they walk together, then report that distance T and how far each walks alone. Several test cases follow each other, terminated by a line of five -1 values.

| item | bound |
|---|---|
| junctions J | 3 to 5000 |
| streets S | 2 to 150000 |
| street length L | 1 to 10000 |

Sample:

```
5 3 2 1 6
3 4 10
4 5 10
5 1 3
5 2 4
1 3 23
2 3 24
8 1 7 8 8
1 2 1
2 4 1
2 3 1
4 5 1
3 5 1
5 6 1
6 8 1
6 7 1
-1 -1 -1 -1 -1
```

Output:

```
20 4 3
4 1 1
```

## Idea

Run Dijkstra three times, from the bar B, from Charly's home C and from Nito's home N. Let `dC = dist(B, C)` and `dN = dist(B, N)`. A junction v can be where they split exactly when `distB[v] + distC[v] == dC` and `distB[v] + distN[v] == dN`, meaning v lies on a shortest path to both homes. The largest `distB[v]` over such junctions is the maximum together distance T, and the alone distances are `dC - T` and `dN - T`.

## Why It Works

1. If they walk together for T and split at a point s, each total must equal his minimum, so `T + dist(s, C) = dC` and `T + dist(s, N) = dN`.
2. The triangle inequality gives `dist(s, C) >= dC - distB[s]`, hence `T <= distB[s]`; the together walk from B to s already has length at least `distB[s]`, so T equals `distB[s]` and s lies on shortest paths to both homes.
3. Splitting inside a street cannot beat a junction: the friend who turns back has to walk the split segment twice, forcing the segment length to zero.
4. Every junction v meeting both equalities is achievable: walk a shortest path from B to v, then each continues along his own shortest path, so the answer is the maximum of `distB[v]` over those junctions.

| term | meaning |
|---|---|
| `distB`, `distC`, `distN` | shortest distances from B, C, N |
| `dC`, `dN` | shortest distance from the bar to each home |
| `T` | maximum distance walked together |

## Code

```cpp
    for (const std::pair<int, int>& street : adjacency[junction]) {
      int next = street.first;
      long long candidate = currentDistance + street.second;
      if (candidate < distance[next]) {
        distance[next] = candidate;
        pending.push({candidate, next});
      }
    }
```

```cpp
    for (int junction = 1; junction <= junctionCount; junction++) {
      if (fromBar[junction] >= INF / 2) continue;
      if (fromBar[junction] + fromCharly[junction] != charlyDistance) continue;
      if (fromBar[junction] + fromNito[junction] != nitoDistance) continue;
      if (fromBar[junction] > together) together = fromBar[junction];
    }
```

```cpp
int readCharacter() {
  if (bufferPosition == bufferLength) {
    bufferLength = static_cast<int>(std::fread(buffer, 1, BUFFER_SIZE, stdin));
    bufferPosition = 0;
    if (bufferLength == 0) return -1;
  }
  return static_cast<unsigned char>(buffer[bufferPosition++]);
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O((J + S) log J) | O(J + S) |

| measure | Big O |
|---|---|
| time | three Dijkstra runs over the streets |
| space | adjacency lists plus three distance arrays |
