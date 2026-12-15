# TEMPLEQ - Temple Queue (SPOJ)

<https://www.spoj.com/problems/TEMPLEQ/>

## Problem

N queues of pilgrims, each with a current size. Queries of three kinds: one
pilgrim joins queue A; count the queues holding at least X pilgrims; open the
door of every queue holding at least Y pilgrims, letting exactly one pilgrim
leave each of them. Print the count for every query of the second kind.

| item | bound |
|---|---|
| N | 100000 |
| Q | 500000 |
| initial queue size | 0 to 100000000 |
| X, Y | 0 to 1000000000 |

Sample:

```
5 6
20 30 10 50 40
2 31
1 2
2 31
3 11
2 20
2 50
```

Output:

```
2
3
3
0
```

## Idea

Keep the queue sizes as one sorted sequence stored in a splay tree ordered by
value, one node per queue, with size, maximum and a lazy addition on every
subtree. A type 3 query is a suffix decrement: find the first value >= Y, split
there, apply -1 to the whole right part and merge. A type 2 query is the same
lower bound, answered by N minus its position. A type 1 query splays the queue's
own node to the root, increments it, and reinserts it after every value <= the
new value.

## Why It Works

1. The sequence stays sorted: a type 3 suffix starts at the first value >= Y, so the element before it is at most Y-1 and the decremented first element is at least Y-1.
2. A lazy addition shifts every value of a subtree at once, so a suffix decrement costs one split and one merge.
3. On a sorted sequence, lower_bound(X) is exactly the number of elements below X, so N minus that position counts the elements >= X.
4. Incrementing one element can only break order locally, and reinserting it after all values <= v+1 restores the sorted sequence.
5. Splitting, merging and splaying are amortized O(log N), and every query uses a constant number of them.

| term | meaning |
|---|---|
| `sz[x]` | number of queues in the subtree of node x |
| `mx[x]` | largest value in the subtree of node x |
| `lazyAdd[x]` | pending addition for the whole subtree of node x |

## Code

```cpp
static int lowerBound(int key) {
  int cur = root;
  int acc = 0;
  while (cur) {
    push(cur);
    int left = lc[cur];
    if (mx[left] >= key) {
      cur = left;
    } else if (val[cur] >= key) {
      return acc + sz[left];
    } else {
      acc += sz[left] + 1;
      cur = rc[cur];
    }
  }
  return acc;
}
```

```cpp
      } else {
        int pos = lowerBound(x);
        int a, b;
        split(pos, a, b);
        apply(b, -1);
        root = join(a, b);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log N) amortized | O(1) |
| whole input | O((N + Q) log N) | O(N) |

| measure | Big O |
|---|---|
| time | O((N + Q) log N) |
| space | O(N) |
