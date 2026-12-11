# PQUEUE - Printer Queue (SPOJ)

<https://www.spoj.com/problems/PQUEUE/>

## Problem

A printer processes jobs by priority: take the front job, and if any queued job has a higher priority, move it to the back; otherwise print it. Given the priorities and the position of your job, print the minute it finishes.

| item | bound |
|---|---|
| cases | up to 100 |
| jobs n | up to 100 |
| priority | 1 to 9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
1 0
5
4 2
1 2 3 4
6 0
1 1 9 1 1 1
```

Output:

```
1
2
5
```

## Idea

Simulate with a deque of (priority, original position) and a frequency table of the remaining priorities. A job prints exactly when its priority is the current maximum, so comparing against the maximum of the table is enough.

## Why It Works

1. The rule depends only on whether a higher priority exists, which the maximum of the frequency table answers.
2. Rotating the front job to the back is exactly the stated rule.
3. The minute of your job is counted when it is printed.

| term | meaning |
|---|---|
| `jobs` | deque of (priority, position) |
| `remaining` | priority frequencies |

## Code

```cpp
      if (higherExists) {
        jobs.push_back(front);
        continue;
      }
      minutes++;
      if (front.second == myPosition) break;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n^2) | O(n) |

| measure | Big O |
|---|---|
| time | O(n^2) per case |
| space | O(n) |
