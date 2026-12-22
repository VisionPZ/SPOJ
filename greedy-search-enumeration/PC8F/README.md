# PC8F — Optimal Strategy for the ICPC (SPOJ)

<https://www.spoj.com/problems/PC8F/>

## Problem

Three androids compete for 300 minutes. Each problem takes its estimated time from one android, and an android handles one problem at a time. Choose the problems and the order that solve the most, then the smallest penalty, then the first order alphabetically.

Input starts with the number of data sets. Each data set is one line: the problem count `k`, then the `k` estimated times. Problems are labeled `A`, `B`, ... in line order. Output is one line per data set: `Data set d: ORDER solved penalty`.

| Item | Bound |
|---|---|
| Data sets | 1 to 99 |
| Problems per data set `k` | 5 to 15 |
| Estimated time | 1 to 300 minutes |
| Contest length | 300 minutes |
| Androids | 3 |
| Judge limit | 1.204 s, 1536 MB, 50000 B source |

Sample input:

```
4
9 25 50 100 150 100 100 150 225 300
10 60 120 99 129 15 150 225 135 50 123
12 6 60 99 45 135 66 231 63 96 39 50 123
15 75 75 75 75 75 75 75 75 75 75 75 75 75 75 75
```

Sample output:

```
Data set 1: A B C D E F G H 8 1450
Data set 2: E I A J C B F H D 9 1473
Data set 3: A J D B K F H I C E L 11 1452
Data set 4: A B C D E F G H I J K L 12 2250
```

## Idea

An optimal plan always solves the shortest problems. Sort the problems by estimated time and cross names off the top of the list. If a set fits, replacing any problem with a shorter one still fits and scores no worse.

The program finds the longest prefix that fits on three androids. Then it hands that prefix out in every way, runs each android shortest-first, and keeps the plan with the smallest penalty. Ties are broken by merging the three completion lists and comparing the resulting label strings.

The method is branch and bound over assignments, with an exact memoized suffix table as the bound. One suffix entry covers one load triple and costs three transitions. Trying every subset and every order is factorial in `k`, which dies quickly.

The takeaway: shrink the problem to a sorted prefix first, then search only over three-way splits of that prefix.

## Why It Works

1. If a set fits on three androids within 300 minutes, replacing one problem by a shorter one keeps the same assignment valid.
2. A shorter problem also finishes no later, so it cannot raise the completion time of any later problem on its android.
3. Hence the solved set can always be taken as the `c` shortest problems, and the best `c` is a prefix length.
4. On one android, shortest-first minimizes that android's sum of completion times by a swap argument.
5. Every optimal plan is therefore an assignment of the prefix to three androids, each running shortest-first.
6. The suffix table gives the exact cheapest remaining penalty for a position and load triple, so the bound never drops an optimal plan.
7. Two androids with equal load are interchangeable: the union of future completion events is the same whichever one receives the next problem.

| Term | Meaning |
|---|---|
| `problemTime[position]` | estimated minutes for the current problem |
| `load` | minutes already used on one android |
| completion | load plus the problem time, the submission minute |
| penalty | sum of all completion times |
| event key | `completion * 32 + label`, the submission order key |
| suffix table | cheapest remaining penalty from a position and load triple |

A script trace for seven problems with times `A=8, B=5, C=9, D=4, E=4, F=12, G=8`:

```
problem times: A=8, B=5, C=9, D=4, E=4, F=12, G=8
android: A@8 -> F@20
android: B@5 -> C@14
android: D@4 -> E@8 -> G@16
merged submissions: D B A E C G F
solved: 7 penalty: 75
```

The merge sorts by submission minute, then by label, which is exactly the tie rule.

## Code

**Integer scanner.** One pass over the whole input buffer.

```cpp
    auto nextInt = [&]() -> int {
        while (scanPos < inputLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) ++scanPos;
        int value = 0;
        while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };
```

It skips any separator, so spaces, tabs, CRLF and blank lines all parse.

**Prefix packing.** Can the first `count` problems fit on three androids?

```cpp
bool packSearch(int depth, int count, int firstLoad, int secondLoad, int thirdLoad) {
    if (depth == count) return true;
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int machine = 0; machine < machineCount; ++machine) {
        if (machine > 0 && loads[machine] == loads[machine - 1]) continue;
        if (loads[machine] + problemTime[depth] > contestMinutes) continue;
        int nextLoads[machineCount] = {firstLoad, secondLoad, thirdLoad};
        nextLoads[machine] += problemTime[depth];
        sort(nextLoads, nextLoads + machineCount);
        if (packSearch(depth + 1, count, nextLoads[0], nextLoads[1], nextLoads[2])) return true;
    }
    return false;
}
```

Equal loads are tried once, which removes duplicate branches.

**Exact suffix bound.** Cheapest penalty for the remaining problems from a load triple.

```cpp
inline long long suffixPenalty(int position, int firstLoad, int secondLoad) {
    if (position == solvedCount) return 0;
    int thirdLoad = prefixTime[position] - firstLoad - secondLoad;
    int cell = firstLoad * loadRange + secondLoad;
    if (memoStamp[position][cell] == currentStamp) return memoPenalty[position][cell];
    long long best = infinitePenalty;
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int machine = 0; machine < machineCount; ++machine) {
        if (machine > 0 && loads[machine] == loads[machine - 1]) continue;
        if (loads[machine] + problemTime[position] > contestMinutes) continue;
        int nextLoads[machineCount] = {firstLoad, secondLoad, thirdLoad};
        nextLoads[machine] += problemTime[position];
        sort(nextLoads, nextLoads + machineCount);
        long long rest = suffixPenalty(position + 1, nextLoads[0], nextLoads[1]);
        if (rest == infinitePenalty) continue;
        long long total = loads[machine] + problemTime[position] + rest;
        if (total < best) best = total;
    }
    memoStamp[position][cell] = currentStamp;
    memoPenalty[position][cell] = best;
    return best;
}
```

The third load is implied by the prefix sum, so the state is only two numbers.

**Assignment search.** Every split that can still match the best penalty is explored.

```cpp
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int group = 0; group <= largestGroup + 1 && group < machineCount; ++group) {
        if (loads[group] + problemTime[position] > contestMinutes) continue;
        bool sameLoadBefore = false;
        for (int earlier = 0; earlier < group; ++earlier)
            if (loads[earlier] == loads[group]) sameLoadBefore = true;
        if (sameLoadBefore) continue;
        loads[group] += problemTime[position];
        groupJob[group][groupSize[group]++] = position;
        searchSchedule(position + 1, loads[0], loads[1], score + loads[group],
                       largestGroup > group ? largestGroup : group);
        --groupSize[group];
        loads[group] = (group == 0 ? firstLoad : group == 1 ? secondLoad : thirdLoad);
    }
```

A new android opens only after the earlier ones, so each split is visited once.

**Submission merge.** Sorting the completion events by minute then label builds the order string.

```cpp
    for (int left = 0; left < eventCount; ++left) {
        for (int right = left + 1; right < eventCount; ++right) {
            bool shouldSwap = eventTime[right] < eventTime[left] ||
                        (eventTime[right] == eventTime[left] && eventLabel[right] < eventLabel[left]);
            if (shouldSwap) {
                swap(eventTime[left], eventTime[right]);
                swap(eventLabel[left], eventLabel[right]);
            }
        }
    }
```

At most 15 events, so the quadratic sort is free.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and parse | `O(input bytes)` | `O(input bytes)` |
| Sort one data set | `O(k log k)` | `O(k)` |
| Prefix packing | `O(3^k)` worst case | `O(k)` |
| Suffix table | `O(k * 301^2)` | `O(k * 301^2)` |
| Optimal-plan walk | `O(3^k)` worst case | `O(k)` |

| Measure | Big O |
|---|---|
| Time | `O(3^k)` per data set, `k <= 15` |
| Space | `O(k * 301^2)` |

Worst-case Big O hides the pruning: the suffix table cuts the assignment tree to plans that can still reach the best penalty. Enumerating every subset and every permutation instead is `O(2^k * k!)`, hopeless at `k = 15`.
