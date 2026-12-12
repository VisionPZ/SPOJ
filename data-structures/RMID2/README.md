# RMID2 - Running Median Again (SPOJ)

<https://www.spoj.com/problems/RMID2/>

## Problem

Several test cases. Within one, positive integers are inserted into a list and each `-1` asks for the median, which is printed and removed. For an even count the smaller of the two middle elements is the median. Each test case ends with `0`.

| item | bound |
|---|---|
| inserts per case | up to 100000 |
| queries per case | up to 100000 |
| value | up to 10^9 |

Sample:

```
1
9
10
2
5
1
18
-1
-1
4
3
-1
8
7
-1
0
```

Output:

```
5
9
3
7
```

## Idea

Keep the lower half in a max-heap and the upper half in a min-heap, with the lower heap holding the median. Every insert restores the size invariant, and every query prints and removes the lower heap's top.

## Why It Works

1. All lower-half values are at most all upper-half values because an inserted value joins the lower heap only when it is at most the current lower maximum, and rebalancing only moves the boundary element.
2. Keeping `lower.size()` equal to `upper.size()` or one larger makes `lower.top()` the middle element, and the smaller middle on ties.
3. Removing the median from the lower heap leaves at most one element of imbalance, fixed by one move from the upper heap.
4. Each operation touches at most one heap top, so a case costs O(log n) per insert or query.

| term | meaning |
|---|---|
| `lower` | max-heap with the smaller half, leader is the median |
| `upper` | min-heap with the larger half |

## Code

Insert and restore the size invariant:

```cpp
        if (lower.empty() || value <= lower.top()) {
          lower.push(value);
        } else {
          upper.push(value);
        }
        if (lower.size() > upper.size() + 1) {
          upper.push(lower.top());
          lower.pop();
        } else if (upper.size() > lower.size()) {
          lower.push(upper.top());
          upper.pop();
        }
```

Query the median and repair the halves:

```cpp
      if (value == -1) {
        std::printf("%d\n", lower.top());
        lower.pop();
        if (upper.size() > lower.size()) {
          lower.push(upper.top());
          upper.pop();
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| insert | O(log n) | O(n) |
| query | O(log n) | O(n) |

| measure | Big O |
|---|---|
| time | O((inserts + queries) log n) per case |
| space | O(n) |
