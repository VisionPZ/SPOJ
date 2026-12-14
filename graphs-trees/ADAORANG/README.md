# ADAORANG - Ada and Orange Tree (SPOJ)

<https://www.spoj.com/problems/ADAORANG/>

## Problem

A rooted tree of N oranges carries a shade on each orange, and each question asks for the number of distinct shades in the subtrees of all oranges on the shortest path between A and B.

The input gives T cases. Each case starts with N, Q and the root R, then N shades, then N-1 branches, then Q pairs A B. Print one line per pair.

| item | bound |
|---|---|
| cases T | up to 100 |
| N and Q per case | up to 4.5e5 |
| shades | 1 to 250 |
| sum of N and sum of Q | up to 1e6 |
| time limit | 2.5 s |
| memory limit | 1536 MB |

Sample:

```
1
10 7 1
1 2 1 4 5 6 6 8 9 9
0 9
9 3
3 4
4 6
4 5
4 8
1 3
1 2
2 7
4 4
8 6
0 6
7 0
7 2
0 0
2 3
```

Output:

```
3
3
5
7
2
1
7
```

## Idea

Walking the path from A to B, each subtree on the path is nested inside the subtree of the highest orange on it, the lowest common ancestor. So the union of all those subtrees is exactly the subtree of that one ancestor, and each answer is the number of distinct shades below it.

The program roots the tree at R, finds each ancestor with heavy-light chains, and merges 250-bit shade masks bottom-up as four 64-bit words per orange. A query pays O(log N) for the ancestor and O(1) for the popcount.

## Why It Works

1. Every orange on the path A-B is a descendant of L = LCA(A, B), so every subtree on the path sits inside subtree(L).
2. L itself is on the path, so subtree(L) is one of the collected subtrees.
3. The union equals subtree(L), and the question only counts distinct shades in that union.
4. One 250-bit mask per orange records the shades below it; OR-ing each child into its parent fills every mask in one reverse pass.
5. The popcount of the mask of L is the number of distinct shades in subtree(L).

| term | meaning |
|---|---|
| `L` | lowest common ancestor of A and B |
| `subtreeShades` | four 64-bit words of shades below an orange |
| `chainHead` | top orange of a heavy-light chain |
| `heavyChild` | child with the largest subtree |

## Code

Heavy-light ancestor: climb the deeper chain head until both sit on one chain.

```cpp
static int lowestCommonAncestor(int first, int second) {
    while (chainHead[first] != chainHead[second]) {
        if (depthNode[chainHead[first]] > depthNode[chainHead[second]]) {
            first = parentNode[chainHead[first]];
        } else {
            second = parentNode[chainHead[second]];
        }
    }
    return depthNode[first] < depthNode[second] ? first : second;
}
```

Mask merge: a reverse traversal order ORs every child mask into its parent.

```cpp
        for (int index = nodeCount - 1; index > 0; index--) {
            int node = traversalOrder[index];
            int parent = parentNode[node];
            for (int word = 0; word < 4; word++) {
                subtreeShades[parent][word] |= subtreeShades[node][word];
            }
        }
```

Answer: locate the ancestor, then count the set bits of its four words.

```cpp
            int ancestor = lowestCommonAncestor(first, second);
            int answer = __builtin_popcountll(subtreeShades[ancestor][0])
                       + __builtin_popcountll(subtreeShades[ancestor][1])
                       + __builtin_popcountll(subtreeShades[ancestor][2])
                       + __builtin_popcountll(subtreeShades[ancestor][3]);
```

## Complexity

| phase | time | space |
|---|---|---|
| rooting and chains | O(N) | O(N) |
| mask merge | O(4N) | O(4N) |
| one query | O(log N) | O(1) |
| total | O((N + Q) log N) | O(N) |

The naive form walks both paths orange by orange and scans each subtree, which is O(N) per query.
