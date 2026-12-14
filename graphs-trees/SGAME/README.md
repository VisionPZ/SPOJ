# SGAME - Shape Game (SPOJ)

<https://www.spoj.com/problems/SGAME/>

## Problem

A figure is a set of undirected lines and a start point n. Can every line be traced exactly once, starting and ending at n, without lifting the pencil and without retracing a line? Print YES or NO.

| item | bound |
|---|---|
| test cases t | 1 to 100 |
| start point n | 1 to 300 |
| line endpoints i, j | 1 to 300, i not equal to j |
| terminator | -1 -1 |
| judge limit | 100 ms, 1536 MB |

Sample input:

```
1
1
1 2
1 4
2 3
2 5
2 6
3 6
4 7
5 6
6 7
-1 -1
```

Sample output:

```
YES
```

## Idea

The figure must be drawn in one closed trail, so it is an Eulerian circuit rooted at n. Three conditions decide it: every point touched by a line has even degree, all touched points lie in one connected component, and n lies in that component. Union-find merges the line endpoints while the degree counters are filled, so each case needs one pass over its lines.

A single odd degree kills the trail, and so does a line in another component. When there are no lines at all the empty figure is trivially drawable from n.

## Why It Works

1. A closed trail enters and leaves every visited point equally often, so each touched point has even degree.
2. Consecutive lines share a point, so all touched points form one connected component.
3. The trail starts and ends at n, so n must belong to that component whenever lines exist.
4. Conversely, a connected graph with all degrees even has an Eulerian circuit, and it can be started at any vertex of the component, including n.
5. Union-find gives the components and the degree array gives the parity, both in near-linear time.

| term | meaning |
|---|---|
| `degree` | number of lines touching each point |
| `parent` | union-find parent of each point |
| `start` | required start and end point |
| `edgeCount` | number of lines in the case |

## Code

Input is scanned from a buffered reader, keeping the minus sign so the -1 -1 terminator is visible.

```cpp
static int nextInt(bool &ok) {
  int sign = 1;
  int value = 0;
  char c;
  for (;;) {
    if (offset == length) {
      length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
      offset = 0;
      if (length <= 0) {
        ok = false;
        return 0;
      }
    }
    c = buffer[offset++];
    if (c == '-') {
      sign = -1;
    } else if (c >= '0' && c <= '9') {
      value = c - '0';
      break;
    }
  }
```

Each line updates two degrees and merges its endpoints.

```cpp
      if (first == -1 && second == -1) break;
      edgeCount++;
      present[first] = true;
      present[second] = true;
      degree[first]++;
      degree[second]++;
      int rootFirst = find(first);
      int rootSecond = find(second);
      if (rootFirst != rootSecond) parent[rootFirst] = rootSecond;
```

The final check combines parity, connectivity and the start point.

```cpp
    bool possible = true;
    for (int vertex = 1; vertex <= 300; vertex++) {
      if (degree[vertex] % 2 != 0) possible = false;
    }
    if (edgeCount > 0) {
      int component = -1;
      for (int vertex = 1; vertex <= 300; vertex++) {
        if (present[vertex]) {
          component = find(vertex);
          break;
        }
      }
      if (!present[start] || find(start) != component) possible = false;
      for (int vertex = 1; vertex <= 300; vertex++) {
        if (present[vertex] && find(vertex) != component) possible = false;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and merge lines | O(lines) | O(1) |
| validate one case | O(300) | O(1) |

| measure | Big O |
|---|---|
| time | O(total lines + 300 per case) |
| space | O(300) |

Exhaustively searching trails would grow factorially with the line count; the two linear checks settle it instead.
