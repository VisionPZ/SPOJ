# CHUNK2 - Popatlal's Marriage Bureau (SPOJ)

<https://www.spoj.com/problems/CHUNK2/>

## Problem

A list of n girls and m connections between pairs of them says who knows whom, and knowing is transitive: if a knows b and b knows c, then a knows c too. Find the largest group of girls who know each other, call its size K, and print the K-th prime, or -1 when there are no connections at all. The number 1 counts as composite.

Input: t test cases. Each case starts with a line `n m`, then m lines `u v` meaning girl u and girl v know each other. Output: one line per case with the K-th prime number, or -1 when m is 0.

| item | bound |
|---|---|
| t | 1 to 100 |
| n | 1 to 100000 |
| m | 0 to n |
| u, v | 1 to n |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 bytes |

Sample:

```
1
10 6
1 2
2 3
3 4
4 5
6 7
9 10
```

Output:

```
11
```

## Idea

Transitive knowing turns every connection into a connected component, so the largest group is the biggest component of the graph. Think of merging overlapping guest lists: two lists that share one name become one list, and the answer is the size of the longest list at the end.

The program keeps a union-find forest over the girls. Each pair arrives, the two roots are merged by size, and the biggest set size seen so far is recorded. At the end, K indexes a prime table built once by a sieve. Each edge costs near O(1), so one case costs O(n + m), while the naive way rescans all edges for every group at O(n * m).

## Why It Works

1. Walking along edges reaches exactly the connected component of a start girl, so the girls who know each other are the components.
2. Union-find keeps one tree per component: merging two different roots joins two groups, and skipping equal roots leaves a group unchanged.
3. Merging by size keeps every tree shallow, so a root lookup is near constant.
4. The largest component size K is the index of the wanted prime, and the sieve stores primes in order, so the table entry for K is the K-th prime.
5. With no connections the largest group has no pair, and the statement asks for -1.

| term | meaning |
|---|---|
| `parent` | tree root of each girl |
| `groupSize` | number of girls in a root's component |
| `largestGroup` | K, the biggest component size |
| `primes` | the first 100000 primes in order |

Worked example on the sample: the edges merge 1, 2, 3, 4, 5 into one group of size 5, then 6 with 7 and 9 with 10. The sizes are 5, 2, 2 and 1, so K = 5. The primes are 2, 3, 5, 7, 11, and the 5th is 11.

## Code

Build the prime table once with a sieve:

```cpp
  for (int value = 2; value <= sieveLimit; ++value) {
    if (composite[value]) continue;
    primes[primeCount++] = value;
    if (primeCount == maximumGirls) return;
```

Find a root and flatten the path, so later lookups are short:

```cpp
int findRoot(int node) {
  int root = node;
  while (parent[root] != root) root = parent[root];
  while (parent[node] != root) {
    int next = parent[node];
    parent[node] = root;
    node = next;
  }
  return root;
}
```

Merge two components, larger root first, and track the biggest size:

```cpp
      if (firstRoot == secondRoot) continue;
      if (groupSize[firstRoot] < groupSize[secondRoot]) {
        int swap = firstRoot;
        firstRoot = secondRoot;
        secondRoot = swap;
      }
      parent[secondRoot] = firstRoot;
      groupSize[firstRoot] += groupSize[secondRoot];
      if (groupSize[firstRoot] > largestGroup) largestGroup = groupSize[firstRoot];
```

Print -1 for an empty case, else the K-th prime:

```cpp
    if (edgeCount == 0) {
      output.writeInt(-1);
    } else {
      output.writeInt(primes[largestGroup - 1]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| prime sieve | O(limit log log limit) | O(limit) |
| one case | O((n + m) alpha(n)) | O(n) |
| total | O(limit log log limit + sum(n + m) alpha(n)) | O(n + limit) |

Here alpha(n) is the union-find factor, at most 4 for any input this size.

| measure | Big O |
|---|---|
| time | near-linear in the input |
| space | O(n + limit) |

The naive alternative rebuilds each group from every edge, which is O(n * m) per case.
