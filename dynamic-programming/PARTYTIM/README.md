# PARTYTIM — Party Time (SPOJ)

<https://www.spoj.com/problems/PARTYTIM/>

## Problem

Two elevators start on floor 0 of a resort, and every guest waiting on floors 0 through n−1 must reach the party on floor n. A move from floor i to floor j costs `A[i] XOR A[j] XOR x` on elevator A, where x is the number of guests aboard, and elevator B uses its array B. The whole trip must finish in the smallest possible time; that smallest time is n, so elevators move upward only. Among all plans that finish in time n, pick the one with the smallest total cost.

Input starts with the number of test cases. Each case gives n, then n+1 values for A, then n+1 values for B, then n waiting counts. Output one minimum cost per line.

| item | bound |
|---|---|
| test cases | at most 10 |
| floors n | 1 to 30 |
| guests per floor | at least 1 |
| guests per case | at most 1000 |
| elevator values | 0 to 1000 |
| judge limit | 1000 ms, 1536 MB |
| source limit | 50000 bytes |

Sample input:

```
2
2
0 1 3
0 1 5
2 1
4
1 3 5 7 9
2 4 6 8 10
1 2 3 4
```

Sample output:

```
1
16
```

## Idea

Think of each elevator as a delivery van that may leave the road for good. A van pays one charge per run between two stops, no matter how many floors that run crosses. The trick is that an elevator does not have to reach floor n. Once both elevators stand on the same floor, one of them can hand over every rider, stay there forever, and pay nothing more. Only the other elevator finishes the trip.

A plan is therefore a walk up the floors. At each floor at least one elevator must stop, because every floor has a guest. When both stop, riders may switch at no cost. When only one stops, it takes the new guests and the other keeps its load. The program keeps a table per floor: where A last stopped, where B last stopped, and how many riders A holds. The full load of B follows from the running guest count.

The naive method lists every stop pattern for both elevators. Each elevator has about 2ⁿ patterns, so the pair costs about 4ⁿ steps. The table sweep keeps only the reachable combinations, so it costs a polynomial number of steps per case.

## Why It Works

1. The fastest delivery takes n time units, because a guest on floor 0 needs n upward units.
2. A plan that finishes in n time uses upward moves only, so each elevator visits its stops in increasing floor order.
3. Every floor holds at least one guest, so some elevator stops on every floor from 0 to n−1.
4. A rider can leave an elevator only where it stops, and can board the other only where that one stops too.
5. At a shared stop the transfer is free, so the split of the riders after the stop costs nothing.
6. A parked elevator has no later stops, so its future cost is zero.
7. The future depends only on each elevator's last stop and A's load. The table stores exactly that.

| term | meaning |
|---|---|
| `peoplePrefix` | guests picked up through the previous floor |
| `loadA` | riders inside elevator A during the current run |
| `loadB` | riders inside elevator B, equal to the prefix minus `loadA` |
| `sameState` | best cost when both elevators stopped on the previous floor |
| `currentA` | best cost when A last stopped on the previous floor and B stopped earlier |
| `currentB` | best cost when B last stopped on the previous floor and A stopped earlier |
| `onlyA` | best cost when B parked and A carries everyone |
| `onlyB` | best cost when A parked and B carries everyone |
| `bestBoth` | best cost when both stop on the current floor |

The table names the values used at each floor.

A generated trace walks the cheapest plan of the first sample case. The case has n = 2, A = [0, 1, 3], B = [0, 1, 5], and waiting = [2, 1]. The answer is 1.

```
floor 0: 2 guests. A takes 1, B takes 1.
floor 0 to 1, A carries 1: 0 XOR 1 XOR 1 = 0
floor 0 to 1, B carries 1: 0 XOR 1 XOR 1 = 0
floor 1: 1 guest boards. B hands its rider to A and parks at floor 1.
floor 1 to 2, A carries 3: 1 XOR 3 XOR 3 = 1
total 0 + 0 + 1 = 1
```

A plan that sends the empty B from floor 1 to floor 2 adds `B[1] XOR B[2] XOR 0 = 1 XOR 5 = 4`, so parking wins.

## Code

**Input scan.** One buffer holds the whole stream and a hand scanner reads integers.

```cpp
char *inputCursor = nullptr;
char *inputEnd = nullptr;

void readWholeInput(std::vector<char> &storage) {
    char block[1 << 16];
    size_t got;
    while ((got = fread(block, 1, sizeof(block), stdin)) > 0) {
        storage.insert(storage.end(), block, block + got);
    }
}

long long nextInteger() {
    while (inputCursor < inputEnd && (*inputCursor < '0' || *inputCursor > '9')) {
        ++inputCursor;
    }
    long long value = 0;
    while (inputCursor < inputEnd && *inputCursor >= '0' && *inputCursor <= '9') {
        value = value * 10 + (*inputCursor - '0');
        ++inputCursor;
    }
    return value;
}
```

The scanner skips every separator, including carriage returns and blank lines. It reads the stream once and touches each byte once.

**Output writer.** Answers collect in one block and leave with a single write.

```cpp
char outputBlock[flushBlockBytes];
int outputUsed = 0;

void flushOutput() {
    if (outputUsed > 0) {
        fwrite(outputBlock, 1, outputUsed, stdout);
        outputUsed = 0;
    }
}

void writeInteger(long long value) {
    if (outputUsed > flushBlockBytes - 32) {
        flushOutput();
    }
    char digits[24];
    int digitCount = 0;
    if (value == 0) {
        digits[digitCount++] = '0';
    } else {
        while (value > 0) {
            digits[digitCount++] = char('0' + int(value % 10));
            value /= 10;
        }
    }
    while (digitCount > 0) {
        outputBlock[outputUsed++] = digits[--digitCount];
    }
}
```

The block holds 128 KiB. Each answer is appended with one newline, and a final flush closes the output.

**Case input.** The two value arrays and the guest prefix are read once.

```cpp
        int floorCount = int(nextInteger());
        for (int floor = 0; floor <= floorCount; ++floor) {
            elevatorA[floor] = nextInteger();
        }
        for (int floor = 0; floor <= floorCount; ++floor) {
            elevatorB[floor] = nextInteger();
        }
        peoplePrefix[0] = 0;
        for (int floor = 0; floor < floorCount; ++floor) {
            peoplePrefix[floor + 1] = peoplePrefix[floor] + nextInteger();
        }
        long long totalPeople = peoplePrefix[floorCount];

        for (long long loadA = 0; loadA <= peoplePrefix[1]; ++loadA) {
            sameState[loadA] = 0;
        }
        for (int floor = 0; floor < floorCount; ++floor) {
            onlyA[floor] = infiniteCost;
            onlyB[floor] = infiniteCost;
        }
        onlyA[0] = 0;
        onlyB[0] = 0;
```

Both elevators stand on floor 0, so both count as stopped there. `onlyA[0]` and `onlyB[0]` cover the plan where one elevator parks at once.

**Shared-stop sweep.** When both elevators stop, the new floor's guests join the pool and the split is free.

```cpp
            {
                long long *rowA = nextA.data() + size_t(floor - 1) * loadStride;
                long long *rowB = nextB.data() + size_t(floor - 1) * loadStride;
                for (long long loadA = 0; loadA <= before; ++loadA) {
                    long long cost = sameState[loadA];
                    if (cost >= infiniteCost) {
                        continue;
                    }
                    long long loadB = before - loadA;
                    long long movedA = cost + (stepA ^ loadA);
                    long long movedB = cost + (stepB ^ loadB);
                    long long both = movedA + (stepB ^ loadB);
                    if (both < bestBoth) {
                        bestBoth = both;
                    }
                    if (movedA < rowA[loadA + here]) {
                        rowA[loadA + here] = movedA;
                    }
                    if (movedB < rowB[loadA]) {
                        rowB[loadA] = movedB;
                    }
                }
            }
```

`bestBoth` is the cheapest arrival with both elevators stopping here. Every split of the pool then shares that one value.

**One earlier stop.** Only A stops on the current floor while B keeps its old stop and its full load.

```cpp
            for (int otherStop = 0; otherStop < floor - 1; ++otherStop) {
                long long *table = currentA.data() + size_t(otherStop) * loadStride;
                long long *rowA = nextA.data() + size_t(otherStop) * loadStride;
                long long *rowB = nextB.data() + size_t(floor - 1) * loadStride;
                int legB = int(elevatorB[otherStop] ^ elevatorB[floor]);
                for (long long loadA = 0; loadA <= before; ++loadA) {
                    long long cost = table[loadA];
                    if (cost >= infiniteCost) {
                        continue;
                    }
                    long long loadB = before - loadA;
                    long long movedA = cost + (stepA ^ loadA);
                    long long both = movedA + (legB ^ loadB);
                    if (both < bestBoth) {
                        bestBoth = both;
                    }
                    if (movedA < rowA[loadA + here]) {
                        rowA[loadA + here] = movedA;
                    }
                    long long movedB = cost + (legB ^ loadB);
                    if (movedB < rowB[loadA]) {
                        rowB[loadA] = movedB;
                    }
                }
            }
```

The mirror loop with `currentB` covers the case where B stops and A keeps its old stop.

**Parking.** After both stop, one elevator may retire while the other carries everyone.

```cpp
            long long bestOnlyA = infiniteCost;
            long long bestOnlyB = infiniteCost;
            if (onlyA[floor - 1] < infiniteCost) {
                bestOnlyA = onlyA[floor - 1] + ((elevatorA[floor - 1] ^ elevatorA[floor]) ^ before);
            }
            if (onlyB[floor - 1] < infiniteCost) {
                bestOnlyB = onlyB[floor - 1] + ((elevatorB[floor - 1] ^ elevatorB[floor]) ^ before);
            }
            if (bestBoth < bestOnlyA) {
                bestOnlyA = bestBoth;
            }
            if (bestBoth < bestOnlyB) {
                bestOnlyB = bestBoth;
            }
            onlyA[floor] = bestOnlyA;
            onlyB[floor] = bestOnlyB;
```

A parked elevator pays no later run. That is the fix that a plan forcing both elevators to floor n misses.

**Closing cost.** Every still-running elevator pays its last run from its own last stop.

```cpp
        int topFloor = floorCount - 1;
        int finalStepA = int(elevatorA[topFloor] ^ elevatorA[floorCount]);
        int finalStepB = int(elevatorB[topFloor] ^ elevatorB[floorCount]);
        long long answer = infiniteCost;
        if (onlyA[topFloor] < infiniteCost) {
            long long candidate = onlyA[topFloor] +
                ((elevatorA[topFloor] ^ elevatorA[floorCount]) ^ totalPeople);
            if (candidate < answer) {
                answer = candidate;
            }
        }
        if (onlyB[topFloor] < infiniteCost) {
            long long candidate = onlyB[topFloor] +
                ((elevatorB[topFloor] ^ elevatorB[floorCount]) ^ totalPeople);
            if (candidate < answer) {
                answer = candidate;
            }
        }
```

The parked branch adds nothing. The two-elevator branches below it charge each elevator from its own last stop. Costs fit easily in 64 bits.

## Complexity

The floor sweep dominates. For each floor it visits every reachable stop pair and every rider count for that pair.

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | one input buffer |
| floor sweep | O(n² · P) | O(n · P) for the state rows |
| closing cost | O(n · P) | none |
| output | one write per block | one 128 KiB block |

Here P is the number of guests in the case.

| measure | Big O |
|---|---|
| time per case | O(n² · P) |
| space per case | O(n · P) |
| total | O(T · n² · P) |

With n at most 30 and P at most 1000, the sweep touches about nine hundred thousand states per case.

The naive route enumeration tries about 4ⁿ elevator pairs, which is far past the judge limit for n = 30. The table sweep stays inside the limit and handles the parking choice exactly.
