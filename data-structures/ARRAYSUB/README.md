# ARRAYSUB — Subarrays (SPOJ)

<https://www.spoj.com/problems/ARRAYSUB/>

## Problem

For an array of n numbers and a window size k, print the maximum of every contiguous window of length k, in order.

Input is n, the array, then k. Output the maxima separated by spaces.

| item | bound |
|---|---|
| n | up to 10^5 |
| k | 1 to n |
| elements | 0 to 10^6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
9
1 2 3 1 4 5 2 3 6
3
```

Output:

```
3 3 4 5 5 5 6
```

## Idea

Keep a deque of indices whose values are decreasing from front to back. Each new element pops smaller values from the back (they can never be a maximum again while the new one is in the window), and indices that left the window are popped from the front. The front is the window maximum.

## Why It Works

1. The deque holds only indices of the current window, in increasing order, with decreasing values.
2. A value popped from the back is at most the new value and expires no later, so it can never be the maximum again.
3. The front is therefore the largest value still inside the window.
4. Each index enters and leaves the deque once, so the whole pass is linear.

| term | meaning |
|---|---|
| `window` | deque of candidate indices |
| `values` | the array |

## Code

```cpp
  for (int index = 0; index < elementCount; index++) {
    while (!window.empty() && values[window.back()] <= values[index]) window.pop_back();
    window.push_back(index);
    if (window.front() <= index - windowSize) window.pop_front();
    if (index + 1 >= windowSize) {
      std::printf(index + 1 == windowSize ? "%d" : " %d", values[window.front()]);
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| whole array | O(n) | O(k) |

| measure | Big O |
|---|---|
| time | O(n) |
| space | O(k) |
