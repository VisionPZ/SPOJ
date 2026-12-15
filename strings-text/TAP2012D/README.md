# TAP2012D - T-shirts (SPOJ)

<https://www.spoj.com/problems/TAP2012D/>

## Problem

Two rugby teams have N players each, and the ICPC supplies only N t-shirts for both teams. Every player must wear a t-shirt whose unique number is not repeated at the same time, and whose printed prefix must be a prefix of that player's surname. Each t-shirt is worn by one player of the under-18 team and one player of the under-21 team, so the prefixes must fit both. The total number of printed letters over all N t-shirts is to be maximized.

| item | bound |
|---|---|
| players per team N | 1 to 10000 |
| surname length | 1 to 100 uppercase letters |
| total characters in the 2N surnames | at most 100000 per case |
| cases | until a line with -1 |

Sample:

```
3
PEREZ GONZALEZ LOPEZ
GARCIA PERALTA RODRIGUEZ
2
RODRIGO GONZALEZ
GONZALO RODRIGUEZ
3
LOPEZ PEREZ LOPEZ
PEREZ LOPEZ LOPEZ
1
GIMENEZ
JIMENEZ
6
HEIDEGGER GAUSS GROTHENDIECK ERDOS CHURCH TURING
HEISENBERG GALOIS EULER ALLEN GODEL CHURCHILL
-1
```

Output:

```
4
12
15
0
13
```

## Idea

A matching of the two teams decides everything: a pair whose surnames share `L` letters can print any prefix up to `L`. Put all 2N surnames in one trie and, at every trie node, count how many surnames of each team pass through it. The best matching sends `min(first, second)` pairs through each node, because a pair that shares a prefix passes through all of its ancestors at once. The answer is the sum of those minima over all non-root nodes.

## Why It Works

1. For a fixed matching, the printed letters of a pair are at most the longest common prefix of its two surnames, and that length equals the number of shared prefix nodes on its path.
2. Hence the total is the sum over non-root trie nodes of the number of matched pairs passing through the node.
3. At any node the number of pairs inside its subtree is at most the smaller of the two team counts, and matching pairs bottom-up achieves exactly that minimum at every node simultaneously: leftovers of the smaller team are paired with the larger team at the node itself.
4. Maximizing each node independently therefore maximizes the sum, and no matching can beat the resulting total.

| term | meaning |
|---|---|
| `trie` | all surnames of both teams |
| `fromFirst` | under-18 surnames through a node |
| `fromSecond` | under-21 surnames through a node |

## Code

Counting the two teams along every trie path:

```cpp
          node = trie[node].child[letter];
          if (team == 0) {
            trie[node].fromFirst++;
          } else {
            trie[node].fromSecond++;
          }
```

Adding the per-node minimum:

```cpp
    for (std::size_t node = 1; node < trie.size(); node++) {
      total += trie[node].fromFirst < trie[node].fromSecond
                   ? trie[node].fromFirst
                   : trie[node].fromSecond;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(total surname characters) | O(total surname characters) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(26 * L) = O(L) for L trie nodes |
