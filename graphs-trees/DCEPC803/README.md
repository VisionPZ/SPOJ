# DCEPC803 — Trip To London (SPOJ)

https://www.spoj.com/problems/DCEPC803/

## Problem

You receive a directed distance matrix for $N$ places with one entry replaced by `-1`, plus the true all-pairs shortest distance matrix. Count how many integers $x$ from `0` to `100` can replace `-1` and reproduce every entry of the shortest distance matrix.

The first line holds $N$. The next $N$ lines hold the direct distance matrix, where row `i` and column `j` is the direct edge weight from place `i` to place `j`, or `-1` for the missing entry. The final $N$ lines hold the shortest distance matrix.

The table lists the problem constraints and judge limits.

| Item | Value |
|---|---|
| Places $N$ | $2 \le N \le 20$ |
| Direct distances | $0$ to $100$ inclusive |
| Diagonal entries | Always $0$ |
| Edge direction | Asymmetric ($W_{i,j}$ need not equal $W_{j,i}$) |
| Missing entries | Exactly one (`-1`) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Print one integer: the count of valid integer values in `[0, 100]` for the missing entry.

Sample input:

```
4
0 51 61 63
-1 0 66 24
80 83 0 71
60 64 52 0
0 51 61 63
84 0 66 24
80 83 0 71
60 64 52 0
```

Sample output:

```
17
```

## Idea

Think of a single road closed for repairs while every other road stays open. First find the shortest detour between every pair of places without that road. Reopening it at length $x$ creates at most one new candidate route per pair.

We delete the missing edge $(r, c)$, run Floyd-Warshall (triple-loop all-pairs shortest paths) once to obtain baseline distances $D_0$, and intersect the linear interval bounds on $x$ implied by every pair $(u, v)$. The work is $O(N^3)$ total, instead of testing all `101` candidate values of $x$ with a fresh all-pairs shortest-path run each time.

One all-pairs pass turns a search over `101` matrices into a single interval intersection.

## Why It Works

1. All edge weights are non-negative, so removing any cycle never increases a path length.
2. Every simple shortest path from `u` to `v` uses the missing edge `(r, c)` zero times or one time.
3. Paths that avoid `(r, c)` have minimum length `D0[u][v]`.
4. Paths that use `(r, c)` once have minimum length `D0[u][r] + x + D0[c][v]`.
5. Therefore the shortest distance with missing weight `x` equals `min(D0[u][v], D0[u][r] + x + D0[c][v])` for every pair `(u, v)`.
6. If `D0[u][v] < D[u][v]`, no value of `x` can raise the shortest distance, so the count is `0`.
7. If `D0[u][v] == D[u][v]`, the new route must not beat `D[u][v]`, which enforces `x >= D[u][v] - (D0[u][r] + D0[c][v])`.
8. If `D0[u][v] > D[u][v]`, the new route must match `D[u][v]` exactly, which pins `x = D[u][v] - (D0[u][r] + D0[c][v])`.
9. Unreachable detour legs (marked with `infiniteDistance = 100000000`) leave `baseDist == targetDist` unchanged and rule out `baseDist > targetDist`.

The table summarizes the constraint produced by each pair `(u, v)`.

| Relation | Requirement on `viaBase + x` | Effect on `[lowerBound, upperBound]` |
|---|---|---|
| `baseDist < targetDist` | Impossible | Return `0` |
| `baseDist == targetDist` | `viaBase + x >= targetDist` | Raise `lowerBound` to `targetDist - viaBase` |
| `baseDist > targetDist` | `viaBase + x == targetDist` | Pin both bounds to `targetDist - viaBase` |

Intersecting these rules with the initial range `[0, 100]` yields every valid integer weight.

On the sample input, `missingRow = 1` and `missingCol = 0`. Removing `(1, 0)` gives `D0[1][0] = 24 + 60 = 84` via place `3`, matching the target matrix `D` on every cell.

| Pair `(u, v)` | `baseDist` | `targetDist` | `viaBase` | Bound on `x` |
|---|---|---|---|---|
| `(1, 0)` | `84` | `84` | `0` | `x >= 84` |
| `(1, 2)` | `66` | `66` | `61` | `x >= 5` |
| All other pairs | `D0[u][v]` | `D[u][v]` | `D0[u][1] + D0[0][v]` | `x <= 0` or negative |

The active interval is `[84, 100]`, which contains `100 - 84 + 1 = 17` integers.

## Code

Bulk input reader and integer scanner:

```cpp
struct FastReader {
    std::vector<char> inputData;
    size_t scanPos;

    FastReader() : scanPos(0) {
        char chunk[readChunkBytes];
        size_t bytesRead = 0;
        while ((bytesRead = std::fread(chunk, 1, readChunkBytes, stdin)) > 0) {
            inputData.insert(inputData.end(), chunk, chunk + bytesRead);
        }
    }

    int nextInt() {
        size_t totalBytes = inputData.size();
        while (scanPos < totalBytes) {
            char current = inputData[scanPos];
            if (current == '-' || (current >= '0' && current <= '9')) {
                break;
            }
            ++scanPos;
        }
        int sign = 1;
        if (scanPos < totalBytes && inputData[scanPos] == '-') {
            sign = -1;
            ++scanPos;
        }
        int value = 0;
        while (scanPos < totalBytes) {
            char current = inputData[scanPos];
            if (current < '0' || current > '9') {
                break;
            }
            value = value * 10 + (current - '0');
            ++scanPos;
        }
        return sign * value;
    }
};
```

`FastReader` reads all of `stdin` in 64 KiB chunks into one byte buffer. `scanPos` walks forward past whitespace, handles an optional `-` sign for `-1`, and parses digits without allocating per token. Cost is linear in input bytes.

Baseline all-pairs shortest paths without the missing edge:

```cpp
void computeShortestWithoutMissing(
    int placeCount,
    int distWithoutEdge[maxPlaces][maxPlaces]
) {
    for (int mid = 0; mid < placeCount; ++mid) {
        for (int src = 0; src < placeCount; ++src) {
            int firstLeg = distWithoutEdge[src][mid];
            if (firstLeg >= infiniteDistance) {
                continue;
            }
            for (int dst = 0; dst < placeCount; ++dst) {
                int secondLeg = distWithoutEdge[mid][dst];
                if (secondLeg >= infiniteDistance) {
                    continue;
                }
                int candidate = firstLeg + secondLeg;
                if (candidate < distWithoutEdge[src][dst]) {
                    distWithoutEdge[src][dst] = candidate;
                }
            }
        }
    }
}
```

Three nested loops relax every `(src, dst)` pair through intermediate node `mid` from `0` to `placeCount - 1`. Skipping `infiniteDistance` legs prevents sentinel overflow when the missing edge disconnects a pair. Cost is $O(N^3)$.

Interval intersection for valid weights of the missing edge:

```cpp
int countValidMissingWeights(
    int placeCount,
    int missingRow,
    int missingCol,
    int distWithoutEdge[maxPlaces][maxPlaces],
    int shortestDistance[maxPlaces][maxPlaces]
) {
    if (missingRow < 0 || missingCol < 0) {
        return 0;
    }
    int lowerBound = 0;
    int upperBound = maxDirectDistance;
    for (int src = 0; src < placeCount; ++src) {
        int toMissing = distWithoutEdge[src][missingRow];
        for (int dst = 0; dst < placeCount; ++dst) {
            int baseDist = distWithoutEdge[src][dst];
            int targetDist = shortestDistance[src][dst];
            if (baseDist < targetDist) {
                return 0;
            }
            int fromMissing = distWithoutEdge[missingCol][dst];
            bool hasViaPath = (toMissing < infiniteDistance && fromMissing < infiniteDistance);
            int viaBase = hasViaPath ? (toMissing + fromMissing) : infiniteDistance;
            if (baseDist == targetDist) {
                if (hasViaPath) {
                    int minWeight = targetDist - viaBase;
                    if (minWeight > lowerBound) {
                        lowerBound = minWeight;
                    }
                }
            } else {
                if (!hasViaPath) {
                    return 0;
                }
                int exactWeight = targetDist - viaBase;
                if (exactWeight > lowerBound) {
                    lowerBound = exactWeight;
                }
                if (exactWeight < upperBound) {
                    upperBound = exactWeight;
                }
            }
        }
    }
    if (lowerBound > upperBound) {
        return 0;
    }
    return upperBound - lowerBound + 1;
}
```

`lowerBound` starts at `0` and `upperBound` starts at `100`. Every pair `(src, dst)` either leaves the range intact, raises `lowerBound`, pins both bounds, or returns `0` on contradiction. Guarding `hasViaPath` avoids subtracting sentinel values when a detour leg is unreachable. Cost is $O(N^2)$.

Buffered integer output:

```cpp
void writeIntLine(int value) {
    char outputBuffer[16];
    int digitCount = 0;
    if (value == 0) {
        outputBuffer[digitCount++] = '0';
    } else {
        char reversedDigits[16];
        int remaining = value;
        while (remaining > 0) {
            reversedDigits[digitCount++] = static_cast<char>('0' + (remaining % 10));
            remaining /= 10;
        }
        for (int i = 0; i < digitCount / 2; ++i) {
            char swapChar = reversedDigits[i];
            reversedDigits[i] = reversedDigits[digitCount - 1 - i];
            reversedDigits[digitCount - 1 - i] = swapChar;
        }
        for (int i = 0; i < digitCount; ++i) {
            outputBuffer[i] = reversedDigits[i];
        }
    }
    outputBuffer[digitCount++] = '\n';
    std::fwrite(outputBuffer, 1, static_cast<size_t>(digitCount), stdout);
}
```

`writeIntLine` formats the single non-negative answer into a fixed stack buffer and writes it in one `std::fwrite` call. Cost is $O(1)$ because the answer lies in `[0, 101]`.

Driver wiring input, baseline paths, interval bounds, and output:

```cpp
int main() {
    FastReader reader;
    int placeCount = reader.nextInt();
    int distWithoutEdge[maxPlaces][maxPlaces];
    int shortestDistance[maxPlaces][maxPlaces];
    int missingRow = -1;
    int missingCol = -1;
    for (int row = 0; row < placeCount; ++row) {
        for (int col = 0; col < placeCount; ++col) {
            int entry = reader.nextInt();
            if (entry == -1) {
                missingRow = row;
                missingCol = col;
                distWithoutEdge[row][col] = (row == col) ? 0 : infiniteDistance;
            } else {
                distWithoutEdge[row][col] = entry;
            }
        }
    }
    for (int row = 0; row < placeCount; ++row) {
        for (int col = 0; col < placeCount; ++col) {
            shortestDistance[row][col] = reader.nextInt();
        }
    }
    computeShortestWithoutMissing(placeCount, distWithoutEdge);
    int answer = countValidMissingWeights(
        placeCount,
        missingRow,
        missingCol,
        distWithoutEdge,
        shortestDistance
    );
    writeIntLine(answer);
    return 0;
}
```

`main` records `(missingRow, missingCol)` while loading the direct matrix and replaces an off-diagonal `-1` with `infiniteDistance`. It then calls the baseline solver, intersects the interval bounds, and prints the final count. Cost is dominated by the $O(N^3)$ Floyd-Warshall step.

## Complexity

The table reports time and space for every phase, where $N \le 20$ is the number of places.

| Phase | Time | Space |
|---|---|---|
| Bulk input and parsing | $O(N^2)$ | $O(N^2)$ |
| Floyd-Warshall without missing edge | $O(N^3)$ | $O(N^2)$ |
| Interval intersection across all pairs | $O(N^2)$ | $O(1)$ |
| Output write | $O(1)$ | $O(1)$ |
| **Total** | **$O(N^3)$** | **$O(N^2)$** |

At $N = 20$, the triple loop runs at most `8,000` inner iterations and fits in two `20 x 20` integer matrices. By contrast, trying every candidate value in `[0, 100]` and recomputing all-pairs shortest paths takes $O(V \cdot N^3)$ where $V = 101$, doing over `100` times more work.

One baseline shortest-path pass solves the entire problem cleanly inside fixed arrays.
