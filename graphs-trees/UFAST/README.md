# UFAST — Unite Fast (SPOJ)

https://www.spoj.com/problems/UFAST/

## Problem

N agents with radio range D sit on a road at given positions. Every agent must be able to reach every other through one or more relays (the communication graph must be connected). Agents can move to new positions along the road; moving one unit costs one unit of time. Compute the minimal time to unite them in two modes: (a) all agents move at once, so the cost is the farthest any agent travels; (b) agents move one at a time, so the cost is the sum of all travel distances.

**Input:** T (≤20). Each test case: N D (1 ≤ N, D ≤ 100), then N integers (positions on [0, 1000]).

**Output:** For each test case, two integers separated by a space on its own line: the independent-mode answer and the sequential-mode answer.

| Constraint | Value |
|---|---|
| Test cases | ≤ 20 |
| Agents (N) | 1 ≤ N ≤ 100 |
| Range (D) | 1 ≤ D ≤ 100 |
| Position | 0 … 1000 |
| Time limit | 1 s |
| Source limit | 50 000 B |

**Sample**

```
Input:
2
4 3
10 20 30 35
5 3
1 2 3 4 30

Output:
8 23
12 23
```

## Idea

Think of the agents as beads on a string: you can slide each bead left or right, but neighboring beads can be at most D apart for the graph to stay connected. The input order is arbitrary, so each case is sorted first. For the independent (all-at-once) case, find the smallest T such that every agent can land inside [p[i]–T, p[i]+T] (and at or above zero) while keeping consecutive agents within D. This is a feasibility check, answered by a binary search over T and a backward-forward pass that propagates reachable ranges. For the sequential (one-at-a-time) case, minimize the sum |f[i]–p[i]| directly with DP: dp[x] = cheapest total movement to put agent i at position x. A deque sliding-window min makes each DP row O(maxPos). N ≤ 100 and positions ≤ 1000 keep both methods instantly fast.

## Why It Works

1. **Order preserved:** Agents are labeled and can't cross, so final positions stay sorted.
2. **Connectivity on a line:** The graph (edges when |a–b| ≤ D) is connected iff every consecutive pair in sorted order is within D.
3. **Feasibility (independent):** For a candidate T, interval [lo[i], hi[i]] = [max(0, p[i]–T), p[i]+T] is where agent i can land. Propagate backwards: reachable[i] is the set of positions agent i can take such that agents i+1..N–1 can be placed. If all reachable ranges are non-empty, T works.
4. **Optimality (independent):** Binary search on T finds the exact minimum because feasibility is monotonic (larger T is always easier).
5. **DP (sequential):** Let dp[i][x] = min total travel for first i+1 agents with f[i] = x. Transition: dp[i][x] = |x – p[i]| + min{dp[i–1][y] | y ∈ [x–D, x]}. The window min is a deque that inserts new entries and evicts stale ones in amortized O(1) per x.
6. **Bound for DP:** An agent never needs to go beyond max(p) + (N–1)·D to bridge the farthest gap, so the DP array is small (~11000 entries).

**Worked example:** Input `5 3 / 1 2 3 4 30`. The four left agents are already within D of each other. Agent at 30 needs to be ≤ 3 from the group, so it moves to 7 (cost 23). Independent binary search finds T=12: range for agent 30 is [18, 42], propagation finds a valid chain ending with agent 0 in [6, 13], max move is 12.

## Code

The full program is one file. Key excerpts below.

```cpp
  int nextInt() {
    while (position < length && (data[position] < '0' || data[position] > '9'))
      position++;
    int value = 0;
    while (position < length && data[position] >= '0' && data[position] <= '9') {
      value = value * 10 + data[position] - firstDigitValue;
      position++;
    }
    return value;
  }
```

Hand digit scanner over one pre-read buffer: no per-token allocation. Skips non-digits (safe since all values are non-negative).

```cpp
  void addInt(int v) {
    if (position + 12 > (1 << 18)) flush();
    char temp[12];
    int idx = 0;
    if (v == 0) temp[idx++] = '0';
    else {
      while (v > 0) {
        temp[idx++] = '0' + (v % 10);
        v /= 10;
      }
    }
    while (idx > 0) buffer[position++] = temp[--idx];
  }
```

Block-buffered output: one `fwrite` at the end. The 256 KiB buffer flushes automatically if it fills.

```cpp
    bool feasible = true;
      for (int i = agentCount - 2; i >= 0; i--) {
        int candidateLo = max(lo[i], rlo[i + 1] - maxDist);
        int candidateHi = min(hi[i], rhi[i + 1]);
        if (candidateLo > candidateHi) { feasible = false; break; }
        rlo[i] = candidateLo;
        rhi[i] = candidateHi;
      }
```

Binary search on T. Feasibility: backward pass computes for each agent the range of positions that leaves room for all agents to its right. `candidateLo = max(lo[i], rlo[i+1] - maxDist)` — agent i must be low enough for i+1 to connect. `candidateHi = min(hi[i], rhi[i+1])` — agent i must stay within its own range.

```cpp
      for (int i = 1; i < agentCount; i++) {
        vector<int> cur(limit + 1, INF);
        deque<pair<int, int>> dq;
        int windowStart = 0;
        for (int x = 0; x <= limit; x++) {
          while (!dq.empty() && dq.front().second < x - maxDist)
            dq.pop_front();
          while (windowStart <= x && windowStart <= limit) {
            int val = prev[windowStart];
            while (!dq.empty() && dq.back().first >= val) dq.pop_back();
            dq.push_back({val, windowStart});
            windowStart++;
          }
          if (!dq.empty()) {
            cur[x] = abs(x - positions[i]) + dq.front().first;
          }
        }
        prev.swap(cur);
      }
```

Sliding window minimum across the DP row. For each x, the min of prev over [x-D, x] is kept in a deque that is monotonic in value. The window slides right in lockstep with x.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Independent (binary search × feasibility) | O(N · log(11000)) | O(N) |
| Sequential (DP) | O(N · Pmax) where Pmax ≤ 11000 | O(Pmax) |
| **Total per test case** | **O(N + N · Pmax)** = **O(N · Pmax)** worst-case, but both passes are cheap enough at N ≤ 100 | **O(Pmax)** |

**Big O:** O(N · Pmax) ≈ 1.1 million operations per test case. The naive approach would check every possible final position for every agent with no sliding window, costing O(N · Pmax²) ≈ 1.2 × 10⁸ — still fast at N ≤ 100, but the deque keeps it comfortably below 1 ms even at maximum input.