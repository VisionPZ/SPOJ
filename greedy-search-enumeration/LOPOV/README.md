# LOPOV

## Problem

A jewellery heist leaves Mirko with N pieces, each of mass Mi and value Vi, and K bags of capacity Ci. Each bag holds at most one piece. Print the maximum total value of the pieces that can be carried away.

## Idea

Sort the pieces by mass and the bags by capacity, both ascending. Sweep the bags from smallest to largest, pushing the value of every piece whose mass fits the current bag into a max-heap. For each bag, if the heap is non-empty, take the largest value from it.

```cpp
std::sort(pieces.begin(), pieces.end());
std::sort(bags.begin(), bags.end());
std::priority_queue<int> heap;
```

```cpp
for (int i = 0; i < k; ++i) {
    while (next < n && pieces[next].first <= bags[i]) {
        heap.push(pieces[next].second);
        ++next;
    }
    if (!heap.empty()) {
        total += heap.top();
        heap.pop();
    }
}
```

## Why It Works

Bags are processed in ascending capacity, so every piece already in the heap fits the current bag and every later, larger bag as well. Suppose an optimal solution gives the current smallest bag some piece Y while the heap maximum X goes to a later bag or nowhere. Swapping X into the current bag and Y into X's later bag keeps the assignment feasible and does not lower the total, because X has at least Y's value. Repeating the exchange turns an optimum into the greedy assignment, so the greedy total is optimal. The sweep keeps a 64-bit running sum, so the answer cannot overflow.

## Code

```cpp
#include <cstdio>
#include <vector>
#include <queue>
#include <algorithm>
```

```cpp
    printf("%lld\n", total);
    return 0;
```

## Complexity

Sorting costs O(N log N + K log K) time. Each piece is pushed once and popped at most once, so the heap sweep adds O(N log N). Total time is O((N + K) log(N + K)), with O(N + K) memory for the vectors and the heap.
