# FPOLICE — Fool the Police (SPOJ)

<https://www.spoj.com/problems/FPOLICE>

## Problem

A crook must travel from station 0 to station N-1 (the airport) within a time
limit T. Each station-to-station move has a travel time and a travel risk.
Find the path from station 0 to station N-1 that minimizes total risk while
keeping total travel time at most T. Output the minimum total risk and, among
paths achieving that risk, the smallest total time. If no path reaches the
airport within T, output `-1`.

| Input | N (3..100) | T (1..250) | time matrix (N x N) | risk matrix (N x N) |
|---|---|---|---|---|
| Format | station count and time limit | two integers per line, N lines each | j-th entry in i-th row = time from i to j | j-th entry in i-th row = risk from i to j |

| Judge | Time limit | Source limit | Memory limit |
|---|---|---|---|
| SPOJ | 3 s | 30000 B | 1536 MB |

| Sample input | Sample output |
|---|---|
| `1` `4 10` `0 6 2 3` `6 0 2 3` `3 1 0 2` `3 3 2 0` `0 2 2 7` `2 0 1 2` `2 2 0 5` `7 2 5 0` | `4 9` |

## Idea

Think of time as a resource budget and risk as the cost you pay. The task is a
shortest-path problem in a graph where each edge has two dimensions: time and
risk. Since T is small (at most 250), treat each (time, station) pair as a node
in a layered graph. The shortest path in this layered graph from (0, 0) to any
(t, N-1) with t ≤ T gives the answer.

The algorithm is a DP over time: `bestRisk[t][v]` = minimum risk to reach
station v at exactly time t. Start with `bestRisk[0][0] = 0`. For each current
node (t, u), try every move u→v that stays within T. If `bestRisk[t][u] +
risk[u][v]` is better than `bestRisk[t+time[u][v]][v]`, update it. After the
loop, scan `bestRisk[t][N-1]` for all t ≤ T and pick the smallest risk, then
the smallest t for that risk.

The naive approach — enumerating all paths — would explore N^T sequences, which
is astronomical. The DP runs in O(T · N^2) per test case, or about 250 · 100^2
= 2.5 million steps, which is trivial.

## Why It Works

1. **Optimal substructure.** Any prefix of an optimal path from 0 to N-1 that
   reaches some station v at time t is also optimal for reaching v at time t.
   Cheaper risk to an intermediate node cannot hurt the final answer.

2. **Layered independence.** The state (t, v) captures everything needed to
   continue. No past history matters beyond the current time and station.

3. **Monotonic time.** Time only increases, so the DP can advance by time in
   increasing order without looking back.

Worked example (sample case):
| Path | Time | Risk | Explanation |
|---|---|---|---|
| 0 → 3 (direct) | 3 | 7 | 0→3 takes time 3 with risk 7 |
| 0 → 2 → 3 | 2+2=4 | 2+5=7 | 0→2 time 2 risk 2, 2→3 time 2 risk 5 |
| 0 → 1 → 3 | 6+3=9 | 2+2=4 | 0→1 time 6 risk 2, 1→3 time 3 risk 2 |
| 0 → 2 → 1 → 3 | 2+1+3=6 | 2+2+2=6 | Longer but risk is higher than 4 |

The minimum risk is 4 (path 0→1→3, time 9). No path achieves risk 3 or lower
within T=10. Among risk-4 paths, 0→1→3 at time 9 is the fastest.

4. **Minimum risk, then minimum time.** The answer is `bestRisk = 4` with
   `bestTime = 9`. There is no path with risk 3 or less within T=10, and among
   all risk-4 paths, the one taking 9 time is fastest.

## Code

### Bulk input reader
Grows the buffer when stdin fills it. The scanner skips non-digit bytes and
builds the next integer. No per-token allocation.

```cpp
    std::vector<char> inputData(initialBufferSize);
    size_t inputLength = 0;
    while (true) {
        size_t bytesRead = fread(inputData.data() + inputLength, 1, inputData.size() - inputLength, stdin);
        inputLength += bytesRead;
        if (bytesRead < inputData.size() - inputLength + bytesRead) break;
        if (inputData.size() >= (1 << 22)) break;
        inputData.resize(inputData.size() * 2);
    }
    size_t readPos = 0;

    auto nextInt = [&]() -> int {
        while (readPos < inputLength && (inputData[readPos] < '0' || inputData[readPos] > '9')) {
            ++readPos;
        }
        int value = 0;
        while (readPos < inputLength && inputData[readPos] >= '0' && inputData[readPos] <= '9') {
            value = value * 10 + (inputData[readPos] - '0');
            ++readPos;
        }
        return value;
    };
```

### Block output writer
Appends digits to a 1 MB buffer. Flushes when nearly full and once at the end.
One write per case plus newline. The `writeInt` helper reverses digits into a
temp buffer, then copies them into the output.

```cpp
    char outputBuffer[1048576];
    size_t writePos = 0;

    auto flushOutput = [&]() {
        fwrite(outputBuffer, 1, writePos, stdout);
        writePos = 0;
    };

    auto writeInt = [&](int value) {
        if (value == -1) {
            outputBuffer[writePos++] = '-';
            outputBuffer[writePos++] = '1';
            return;
        }
        char temp[12];
        int tempPos = 0;
        if (value == 0) {
            temp[tempPos++] = '0';
        } else {
            while (value > 0) {
                temp[tempPos++] = '0' + (value % 10);
                value /= 10;
            }
        }
        for (int i = tempPos - 1; i >= 0; --i) {
            outputBuffer[writePos++] = temp[i];
        }
    };
```

### DP over time
`bestRisk[t][v]` = minimum risk to reach station v at exactly time t.
Initialized to a large sentinel. For each time from 0 to T and each station u,
if reachable, try every next station v. The loop is O(T · N^2).

```cpp
        std::vector<std::vector<int>> bestRisk(timeLimit + 1, std::vector<int>(stationCount, infiniteRisk));
        bestRisk[0][0] = 0;

        for (int currentTime = 0; currentTime <= timeLimit; ++currentTime) {
            for (int currentStation = 0; currentStation < stationCount; ++currentStation) {
                int currentRisk = bestRisk[currentTime][currentStation];
                if (currentRisk >= infiniteRisk) continue;
                for (int nextStation = 0; nextStation < stationCount; ++nextStation) {
                    int moveTime = travelTime[currentStation][nextStation];
                    int nextTime = currentTime + moveTime;
                    if (nextTime > timeLimit) continue;
                    int nextRisk = currentRisk + travelRisk[currentStation][nextStation];
                    if (nextRisk < bestRisk[nextTime][nextStation]) {
                        bestRisk[nextTime][nextStation] = nextRisk;
                    }
                }
            }
        }
```

### Answer extraction
Scans 0 to T and finds the smallest `bestRisk[t][N-1]`. The scan goes in
increasing time, so the first match for a new minimum becomes the time answer.

```cpp
        int minimumRisk = infiniteRisk;
        int minimumTime = timeLimit;
        for (int t = 0; t <= timeLimit; ++t) {
            if (bestRisk[t][stationCount - 1] < minimumRisk) {
                minimumRisk = bestRisk[t][stationCount - 1];
                minimumTime = t;
            }
        }
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(total input size) | O(input size) |
| DP per case | O(T · N^2) | O(T · N) |
| Answer scan | O(T) | O(1) |
| Write output | O(total output size) | 1 MB buffer |

Total: O(test cases · T · N^2) time, O(T · N) additional memory. With N ≤ 100
and T ≤ 250, each case runs about 2.5 million loop iterations. The naive
enumerative approach would examine up to N^T paths, which is impossible even
for small N and T.