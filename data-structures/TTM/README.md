# TTM - To the Moon (SPOJ)

<https://www.spoj.com/problems/TTM/>

## Problem

An array of N integers is edited over time, and every range addition creates a new numbered version of the array, so the program must answer both current and old range sums and must honor rewinds to an earlier version.

The input starts with `N M`, then the N initial values, then M operation lines:

| operation | meaning |
|---|---|
| `C l r d` | add `d` to every A[i] with l ≤ i ≤ r, then start a new version |
| `Q l r` | current sum of A[l..r] |
| `H l r t` | sum of A[l..r] as the array stood in version t |
| `B t` | rewind to version t, discarding every later version |

Constraints and judge limits:

| item | bound |
|---|---|
| N, M | up to 100000 |
| A[i] | -10^9 to 10^9 |
| d | -10^4 to 10^4 |
| version t | 0 up to the current version, never a future one |
| time limit | 0.100 s - 1 s |
| memory limit | 1536 MB |

Sample input 1:

```
10 5
1 2 3 4 5 6 7 8 9 10
Q 4 4
Q 1 10
Q 2 4
C 3 6 3
Q 2 4
```

Sample output 1:

```
4
55
9
15
```

Sample input 2:

```
2 4
0 0
C 1 1 1
C 2 2 -1
Q 1 2
H 1 2 1
```

Sample output 2:

```
0
1
```

## Idea

Keep every version alive instead of copying it: an update touches only the nodes on its path, so a new version shares all untouched nodes with the version it came from. It is like editing a document with track changes - only the edited paragraphs get a fresh sheet, the rest stay shared.

The actual structure is a persistent segment tree with mark-permanent lazy tags. Each node holds the sum of its segment plus its own pending addition, and a range add clones the O(log N) visited nodes along the way. A query walks down while carrying the sum of the pending additions of all ancestors, so it never needs to push tags into children. Version t is simply the root stored after t updates, and `B t` moves a time pointer back to `roots[t]`. Copying the whole array per update would cost O(N) per operation; cloning the path costs O(log N).

## Why It Works

1. A range add only changes nodes that intersect the range, which is O(log N) nodes, and cloning each of them before writing leaves every older version byte-identical.
2. A node's stored sum includes its own tag and all tags below it, but not the tags above it; carrying the ancestor tags down during a query adds exactly the missing part.
3. Version numbers are times: the k-th `C` stores its root at `roots[k]`, so `H l r t` reads `roots[t]` and `Q l r` reads the current time.
4. `B t` only moves the current time back to t. The next `C` writes version t+1 again, which is safe because the statement says a rewound array can never reach its abandoned future.

| term | meaning |
|---|---|
| `subtreeSum` | sum of a segment plus its own pending tag |
| `lazyTag` | pending addition that covers the whole node segment |
| `carry` | sum of pending tags on the path above the current node |
| `roots` | root node of each version, indexed by time |

Worked example on sample 1: `Q 4 4` answers 4, `Q 1 10` answers 55, `Q 2 4` answers 2+3+4 = 9. Then `C 3 6 3` turns the array into 1 2 6 7 8 9 7 8 9 10, so the last `Q 2 4` answers 2+6+7 = 15.

On sample 2, version 1 is 1 0 after the first `C`, version 2 is 1 -1 after the second, `Q 1 2` sums the current version to 0, and `H 1 2 1` reads version 1 and answers 1.

## Code

Cloning a node before any write, so the old version stays intact:

```cpp
int cloneNode(int node) {
  leftChild.push_back(leftChild[node]);
  rightChild.push_back(rightChild[node]);
  lazyTag.push_back(lazyTag[node]);
  subtreeSum.push_back(subtreeSum[node]);
  return static_cast<int>(leftChild.size()) - 1;
}
```

A fully covered node keeps the addition in its own tag and never pushes it down:

```cpp
  if (queryLeft <= left && right <= queryRight) {
    lazyTag[copy] += delta;
    subtreeSum[copy] += static_cast<long long>(delta) * (right - left + 1);
    return copy;
  }
```

The query adds the carried ancestor tags to a fully covered node:

```cpp
long long queryTree(int node, int left, int right, int queryLeft, int queryRight, long long carry) {
  if (queryLeft <= left && right <= queryRight) {
    return subtreeSum[node] + carry * (right - left + 1);
  }
  int middle = (left + right) >> 1;
  long long result = 0;
  long long childCarry = carry + lazyTag[node];
```

Rewinding only moves the time pointer, and the next update branches from it:

```cpp
    if (kind == 'C') {
      int from = readInt();
      int to = readInt();
      int delta = readInt();
      currentTime++;
      roots[currentTime] = updateTree(roots[currentTime - 1], 1, elementCount, from, to, delta);
```

The rewind itself is one assignment:

```cpp
    } else if (kind == 'B') {
      currentTime = readInt();
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N) | O(N) nodes |
| `C` | O(log N) | O(log N) new nodes |
| `Q` | O(log N) | O(1) |
| `H` | O(log N) | O(1) |
| `B` | O(1) | O(1) |
| total | O((N + M) log N) | O(N + M log N) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N + M log N) |

The naive array copy per update is O(N) per `C`, which is O(N M) overall and far too slow for 100000 operations.
