# COUNT1IT - Counting in a multiset (SPOJ)

<https://www.spoj.com/problems/COUNT1IT/>

## Problem

A multiset starts with N numbers and receives Q queries:

| query | meaning |
|---|---|
| `1 x` | let `a` be how many elements are `<= x`, insert `x + a` |
| `2 y` | print how many elements are `<= y` |
| `3 z` | print the z-th smallest element, or `invalid` when z exceeds the size |

| item | bound |
|---|---|
| N | 1 to 100000 |
| Q | 1 to 100000 |
| x, initial values | 1 to 10^9 - 2*10^5 |
| y, z | 1 to 10^9 |

Duplicates are kept, so `1 2 2` has 3 elements and its 3rd smallest is 2.

## Idea

Every query is an order-statistics operation on a multiset whose values are not known in advance, because a type-1 insert depends on the current rank of x. A balanced search tree that stores subtree sizes answers rank and select in logarithmic time while accepting arbitrary values online.

Values are stored as `pair<int, int>`: the number itself plus a unique id. The id makes duplicates distinct, and `order_of_key({v, -1})` counts exactly the elements whose value is `<= v`.

## Why It Works

1. `order_of_key` returns the number of keys strictly smaller than its argument; `{v + 1, -1}` is smaller than `{v + 1, k}` for every stored id `k >= 0`, so it counts all elements `<= v`.
2. For `1 x`, that same count is `a`, and the new element `x + a` is inserted with a fresh id, so duplicates accumulate instead of being dropped.
3. For `3 z`, `find_by_order(z - 1)` walks the tree using subtree sizes, which is exactly the z-th smallest element; when `z` exceeds `size()` the answer does not exist and `invalid` is printed.
4. Every operation touches one root-to-leaf path of an RB tree, so the whole run is `O((N + Q) log(N + Q))`.

| term | meaning |
|---|---|
| `ordered_multiset` | GNU order-statistics tree |
| `nextId` | unique second key for duplicates |

## Code

```cpp
using ordered_multiset = tree<pair<int, int>, null_type, less<pair<int, int>>,
                              rb_tree_tag, tree_order_statistics_node_update>;
```

```cpp
            long long smaller = static_cast<long long>(
                values.order_of_key(make_pair(argument + 1, -1)));
            values.insert(make_pair(static_cast<int>(argument + smaller), nextId++));
```

```cpp
                printf("%d\n", values.find_by_order(
                    static_cast<size_t>(argument) - 1)->first);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log(N + Q)) | O(1) |
| whole input | O((N + Q) log(N + Q)) | O(N + Q) |

| measure | Big O |
|---|---|
| time | linearithmic in the number of elements |
| space | linear in the number of elements |
