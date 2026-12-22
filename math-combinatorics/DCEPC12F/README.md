# DCEPC12F — Fitting in the Team (SPOJ)

https://www.spoj.com/problems/DCEPC12F/

## Problem

Three people stand on separate coordinates along a single infinite line and want to reach separate target coordinates simultaneously. Each move picks one index from `0` to `N - 1` and adds that index's jump value from each person's array. Consecutive moves must alternate between even and odd indices, while the first move may pick any index.

The input starts with an integer `T`, the number of test cases. Each case gives three start coordinates, three target coordinates, an integer `N`, and three lines of `N` jump values.

Print one line per test case with the minimum move count, or `-1` when no alternating sequence reaches all three targets together.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | `1 <= T <= 5` |
| Coordinates | `-50 <= A1, A2, G1, G2, V1, V2 <= 50` |
| Jump count (`N`) | `1 <= N <= 20` |
| Jump values | `-10 <= A[i], G[i], V[i] <= 10` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
1
1 2 3
2 3 5
2
1 3
1 2
2 1
```

```text
1
```

## Idea

Think of the moves as a recipe of even-indexed and odd-indexed ingredients whose order does not change the final total. Because vector addition commutes, any valid alternating sequence exists if and only if the even move count and odd move count differ by at most `1`.

That turns the path search into three small integer linear programs (one for each parity difference `-1`, `0`, and `+1`) with at most `4` rows and `20` variables. A plain breadth-first search fails when jumps cancel each other and force thousands of moves through coordinates far outside `[-50, 50]`.

Combining exact simplex, the Gomory group shortest path (a modular relaxation of the optimal basis), parity meet-in-the-middle, and branch-and-bound handles both huge and tightly constrained instances.

## Why It Works

1. Subtracting start coordinates from target coordinates leaves a single displacement vector `(targetA, targetG, targetV)` in `[-100, 100]^3`.
2. Zero displacement needs `0` moves with no index chosen, so the alternation rule holds vacuously.
3. Assigning each index `i` a parity sign of `+1` when even and `-1` when odd encodes alternation as one linear row summing to `diff` in `{-1, 0, +1}`.
4. Duplicate columns with identical `(jumpA, jumpG, jumpV, paritySign)` behave identically, so keeping one copy preserves every achievable count.
5. Each `4 x 4` basis matrix `B` has `|det(B)| <= 16,000` and cofactors within `[-4,000, 4,000]`, keeping basis arithmetic exact.
6. Computing the column Hermite normal form (a lower-triangular integer basis) maps residues modulo `B` to integers in `0 .. |det(B)| - 1`.
7. Running Dijkstra on that finite group with non-negative reduced costs finds the optimal modular completion; when every remaining basic variable stays non-negative, that answer is globally optimal.
8. When the group relaxation leaves a negative basic variable, iterative parity meet-in-the-middle checks small move counts directly by matching even sums against odd sums.
9. Any case still unresolved runs best-first branch-and-bound with exact bounded-variable simplex and continued-fraction ratio tests.

This table defines each term in the `4`-row integer system.

| Expression | Meaning |
| :--- | :--- |
| `fullMat[0..2][j]` | Jump vector `(A[j], G[j], V[j])` |
| `fullMat[3][j]` | Parity sign (`+1` even, `-1` odd) |
| `fullRhs` | `(targetA, targetG, targetV, diff)` |
| `detAbs` | Absolute determinant `|det(B)|` of basis `B` |
| `edgeWeight` | Exact scaled reduced cost `detAbs - sum(invMat * A_j)` |
| `groupId` | Mixed-radix index inside `Z^r / B Z^r` |

Together, these exact integer terms eliminate rounding error across simplex pivots, lattice reductions, and shortest-path weights.

For the sample `1 2 3` to `2 3 5` with jumps `(1, 1, 2)` at index `0` and `(3, 2, 1)` at index `1`, this table traces the displacement check.

| Choice | Parity diff | Resulting sum | Moves |
| :--- | :--- | :--- | :--- |
| Zero moves | `0` | `(0, 0, 0)` | Miss |
| Index `0` once | `+1` | `(1, 1, 2)` | `1` |
| Index `1` once | `-1` | `(3, 2, 1)` | Miss |

Index `0` matches `(2 - 1, 3 - 2, 5 - 3) = (1, 1, 2)` in one step, returning `1`.

## Code

Bulk input reads `64 KiB` chunks with `fread` and parses signed integers directly from the buffer.

```cpp
bool readInteger(int &valueOut) {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return false;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    int value = 0;
    while (current >= '0' && current <= '9') {
        value = value * 10 + (current - '0');
        current = nextByte();
    }
    valueOut = sign * value;
    return true;
}
```

This skips blank lines, tabs, leading zeros, and `+` signs while keeping `-` intact. It runs in linear time over the input bytes.

Exact ratio comparison uses a continued-fraction loop so simplex ratio tests never overflow intermediate products.

```cpp
int compareRatio(double numFirst, double denFirst, double numSecond, double denSecond) {
    if (numFirst == numSecond && denFirst == denSecond) {
        return 0;
    }
    int swapSign = 1;
    for (int step = 0; step < 64; ++step) {
        double quotFirst = floorDivDouble(numFirst, denFirst);
        double quotSecond = floorDivDouble(numSecond, denSecond);
        if (quotFirst < quotSecond) {
            return -swapSign;
        }
        if (quotFirst > quotSecond) {
            return swapSign;
        }
        double remFirst = numFirst - quotFirst * denFirst;
        double remSecond = numSecond - quotSecond * denSecond;
        if (remFirst == 0.0 && remSecond == 0.0) {
            return 0;
        }
        if (remFirst == 0.0) {
            return -swapSign;
        }
        if (remSecond == 0.0) {
            return swapSign;
        }
        numFirst = denFirst;
        denFirst = remFirst;
        numSecond = denSecond;
        denSecond = remSecond;
        swapSign = -swapSign;
    }
    return 0;
}
```

Flipping `swapSign` on every reciprocal step compares two exact rational numbers in `O(log max)` iterations. It avoids cross-multiplying large `rhs` values against column entries.

The group reduction maps any integer vector modulo the columns of `hnf` into a compact mixed-radix index.

```cpp
int hnfIndexInt(int rank, int hnf[maxRows][maxRows], const int vec[maxRows]) {
    int work[maxRows];
    for (int idx = 0; idx < rank; ++idx) {
        work[idx] = vec[idx];
    }
    int groupId = 0;
    for (int row = 0; row < rank; ++row) {
        int quotient = floorDivInt(work[row], hnf[row][row]);
        for (int idx = row; idx < rank; ++idx) {
            work[idx] -= quotient * hnf[idx][row];
        }
        groupId = groupId * hnf[row][row] + work[row];
    }
    return groupId;
}
```

Because `hnf` is lower triangular, each row update leaves earlier rows untouched. The resulting index spans `0 .. detAbs - 1`, bounded by `16,000`.

Coordinate packing stores three small signed coordinates in one `30`-bit unsigned integer for the parity meet-in-the-middle hash set.

```cpp
unsigned int packCoord(int coordA, int coordG, int coordV) {
    return static_cast<unsigned int>(coordA + coordOffset)
         | (static_cast<unsigned int>(coordG + coordOffset) << coordBits)
         | (static_cast<unsigned int>(coordV + coordOffset) << (coordBits * 2));
}

int unpackCoord(unsigned int key, int axis) {
    return static_cast<int>((key >> (axis * coordBits)) & static_cast<unsigned int>(coordMask))
         - coordOffset;
}
```

Using `coordOffset = 256` and `10` bits per axis keeps every reachable partial sum within range with no overlap. Layer checks verify coordinate bounds before probing the stamped hash table.

`solveCase` deduplicates jumps, evaluates all three parity differences, and dispatches meet-in-the-middle and branch-and-bound only when needed.

```cpp
    DiffSummary summaries[3];
    double bestExact = static_cast<double>(infinityMoves);
    double unresolvedLower = static_cast<double>(infinityMoves);
    bool hasUnresolved = false;
    for (int diffIdx = 0; diffIdx < 3; ++diffIdx) {
        int fullRhs[maxRows];
        fullRhs[0] = targetA;
        fullRhs[1] = targetG;
        fullRhs[2] = targetV;
        fullRhs[3] = diffIdx - 1;
        summaries[diffIdx] = analyzeParityDiff(fullMat, fullRhs, uniqueCount);
        if (summaries[diffIdx].exact && summaries[diffIdx].exactMoves < bestExact) {
            bestExact = summaries[diffIdx].exactMoves;
        } else if (summaries[diffIdx].possible && !summaries[diffIdx].exact) {
            hasUnresolved = true;
            if (summaries[diffIdx].lowerBound < unresolvedLower) {
                unresolvedLower = summaries[diffIdx].lowerBound;
            }
        }
    }
    if (!hasUnresolved || unresolvedLower >= bestExact) {
        return (bestExact >= static_cast<double>(infinityMoves) - 0.5)
               ? -1
               : static_cast<int>(bestExact + 0.5);
    }
```

Exact group answers immediately tighten `bestExact`, so many cases return before meet-in-the-middle or branch-and-bound ever start.

## Complexity

Let `N <= 20` be the jump count, `D <= 16,000` be the basis determinant bound, and `S <= 250,000` be the meet-in-the-middle layer cap. This table summarizes each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(64 KiB)` |
| Rank reduction and simplex | `O(pivots * N)` | `O(N)` |
| Gomory group Dijkstra | `O(D * N * log D)` | `O(D)` |
| Parity meet-in-the-middle | `O(S * N)` | `O(S + 2^20)` |
| Branch-and-bound fallback | `O(nodes * pivots * N)` | `O(nodes * N)` |
| Output buffer | `O(T)` | `O(64 KiB)` |

The total work per case stays tiny because `D <= 16,000` caps the group graph and `S` caps each half-sum layer. By contrast, direct 3D breadth-first search scales with the intermediate coordinate volume, which exceeds `10^8` states on unimodular cancellations.

Small parameters and exact lattice reduction turn an unbounded 3D move search into a fast, exact solver.
