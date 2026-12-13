## Problem

Given a sequence a1..an (n ≤ 1,000,000, 0 ≤ ai ≤ 1,000,000,000), the
operation `reduce(i)` replaces ai and ai+1 by a single element
max(ai, ai+1), costing max(ai, ai+1). Apply it n-1 times and print the
minimum total cost of ending with one element.

## Idea

Let m be the global minimum, at position p. Any merge tree makes m a leaf
whose parent node merges it with a sibling subtree S adjacent to p, at cost
max(S) ≥ min of p's neighbours. Deleting m and suppressing that parent
leaves a valid merge tree for the sequence without m. Merging m with its
smaller neighbour first reaches exactly that bound, so

    f(A) = min(neighbours of m) + f(A without m).

Unrolling this, elements disappear in increasing value order and each pays
the smaller of its two current neighbours. When element i disappears its
neighbours are the nearest remaining elements: the nearest value ≥ ai on
one side and the nearest value > ai on the other (which side counts equal
values is just a tie-break, the total is the same). So

    answer = sum over i of min(nearest ≥ left, nearest > right).

A non-increasing monotonic stack computes that sum in one pass: a new value
pops every smaller stack top, being their first strictly greater element on
the right, while the element below each popped one is its nearest ≥ element
on the left.

## Why It Works

Upper bound: merge the global minimum m with the smaller of its two
neighbours, paying that neighbour's value, then solve the shortened
sequence optimally.

Lower bound: in an arbitrary merge tree, m's parent node merges m with a
subtree S lying on one side of p, so its cost max(S) is at least that side's
neighbour; removing m and its parent leaves a merge tree on the remaining
elements. Hence no tree beats min(neighbours) + f(A without m), and the two
bounds meet.

In the stack, values are stored from bottom to top in non-increasing order.
When value v arrives, every top t < v is popped: v is the first strictly
greater element to the right of t, and the stack element below t is the
nearest element ≥ t on the left, so t pays min(below, v). A popped element
with nothing below pays v. At the end no remaining element has a greater
element to the right, so each pays its left neighbour, exactly the drain
loop. Every element is charged once, so the total is the optimal cost.

## Code

```cpp
    while (top > 0 && stack[top - 1] < value) {
      top--;
      int left = top > 0 ? stack[top - 1] : INT_MAX;
      answer += left < value ? left : value;
    }
```

```cpp
  while (top > 1) {
    top--;
    answer += stack[top - 1];
  }
```

```cpp
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
```

## Complexity

O(n) time and O(n) memory for the stack. The answer is at most
(n-1)·10^9 < 10^15, so it fits in a signed 64-bit integer.
