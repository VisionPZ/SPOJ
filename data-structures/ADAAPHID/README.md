# ADAAPHID - Ada and Aphids (SPOJ)

<https://www.spoj.com/problems/ADAAPHID/>

## Problem

Aphids are born one at a time and get a pair as ID: a first integer and a second integer. The second integer is the sum of the random values of every aphid whose first integer is less than or equal to this aphid's first integer, including the aphid itself. The input is XOR-encoded: with `L` the second integer of the previous ID (0 before the first query), the line `A V` means first integer `A ^ L` and random value `V ^ L`. Print both integers of each ID.

| item | bound |
|---|---|
| Q, aphids added | 1 to 3*10^5 |
| decoded first integer | 1 to 2^60 - 1 |
| decoded random value | 1 to 999 |
| time limit | 5 s |
| source limit | 50000 B |

Sample:

```
7
1 1
3 3
4 0
3 2
5 6
13 13
19 19
```

Output:

```
1 1
2 3
7 6
5 7
2 4
9 20
7 18
```

## Idea

Keep the aphids in a treap ordered by the first integer, where each node stores its own accumulated value, the sum of values in its subtree, and a random priority. For each query, decode the pair with the running `L`, insert the value at the decoded key (equal keys accumulate), answer with the prefix sum over all keys `<= decoded key`, print the pair, and set `L` to the answer.

| term | meaning |
|---|---|
| `key` | first integer of the ID |
| `value` | sum of random values of all aphids with that key |
| `sum` | total value of the subtree |
| `last` | `L`, the second integer of the previous ID |

## Why It Works

1. The treap is a binary search tree by `key`, so an in-order walk visits keys in increasing order.
2. `sum` is maintained as `value + sum(left) + sum(right)`, so each subtree holds the total value of exactly the keys inside its key interval.
3. The prefix query descends from the root: when the node key is `<= key` it adds the whole left subtree and the node value, then continues right; otherwise it continues left. Every key `<= key` is added exactly once.
4. Equal keys are merged by adding their values, so duplicate IDs contribute their full total to later queries.
5. XOR with `L` is its own inverse, so decoding `A ^ L` and `V ^ L` recovers the intended integers, and the answer is fed back as the next `L`.
6. Keys reach `2^60 - 1`, so they are stored in 64-bit integers; the answer is at most `3*10^5 * 999`, which fits in 32 bits.

## Code

```cpp
  if (nodes[node].key == nodes[root].key) {
    nodes[root].value += nodes[node].value;
    pull(root);
    return root;
  }
```

```cpp
    if (nodes[root].key <= key) {
      total += subtreeSum(nodes[root].left) + nodes[root].value;
      root = nodes[root].right;
    } else {
      root = nodes[root].left;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one insert | O(log Q) expected | O(1) |
| one prefix query | O(log Q) expected | O(1) |
| all queries | O(Q log Q) expected | O(Q) |

| measure | Big O |
|---|---|
| time | O(Q log Q) expected |
| space | O(Q) |
