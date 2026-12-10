# LAZYPROG — The lazy programmer (SPOJ)

<https://www.spoj.com/problems/LAZYPROG/>

## Problem

Schedule every contract before its deadline and pay the least extra money.
Paying on a contract shortens only that contract, at `speed` units of time per dollar.

Input: first `caseCount`, then `contractCount` and one line of three integers per contract.
Each line gives `a`, `b`, `d`: speed, normal duration, and deadline.
Output: one line per case with the minimum extra payment, rounded to two decimals.

| Item | Bound |
|---|---|
| Test cases `caseCount` | 1 to 45 |
| Contracts per case | 1 to 100000 |
| Speed and duration | 1 to 10000 |
| Deadline | 1 to 1000000000 |
| Cases with at most 10000 contracts | at least 90 percent |
| Judge limit | 1491 ms |

The sample case and its answer:

```
1
2
20 50 100
10 100 50
```

```
5.00
```

## Idea

Buy time from the contract that sells it cheapest, like filling a basket with the best deals.
A dollar spent on a contract with the largest `speed` removes the most time.

Sort contracts by deadline and add them one at a time.
When total time passes the current deadline, shorten the active contract with the largest speed.
A max-heap finds that contract in logarithmic time, so each case costs `N log N`.
Trying every job order costs `N!` and cannot work at this size.

One heap and one contract array are reused across cases.

## Why It Works

Four facts prove the greedy choice.

1. Earliest-deadline order is safe: if any order meets every deadline, this order does too.
2. After adding a contract, only the active contracts can take the blame for lateness.
3. A dollar removes `speed` time there, so the largest speed gives the cheapest time.
4. Shortening the same contract further never hurts a later, larger deadline.

The terms used in the update:

| Term | Meaning |
|---|---|
| `speed` | time removed per dollar on one contract |
| `duration` | normal time before any payment |
| `deadline` | latest finish time |
| `elapsedTime` | total time of active contracts |
| `reducedTime` | time cut from the current heap root |
| `extraCost` | sum of payments so far |

A script-generated trace of the sample:

```
add speed 10 duration 100 deadline 50 elapsed 100
  reduce speed 10 by 50 cost 5.0000 elapsed 50
add speed 20 duration 50 deadline 100 elapsed 100
total 5.00
```

The last line matches the sample output. The second contract needs no payment.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;

static char *ibuf;
static size_t ipos, ilen;

static void readAll() {
    size_t cap = 1u << 22;
    ibuf = (char*)malloc(cap);
    ilen = 0;
    while (true) {
        if (ilen + (1u << 16) > cap) {
            cap <<= 1;
            ibuf = (char*)realloc(ibuf, cap);
        }
        size_t r = fread(ibuf + ilen, 1, 1u << 16, stdin);
        ilen += r;
        if (r == 0) break;
    }
    ipos = 0;
}

static inline int nextInt() {
    while (ipos < ilen && (ibuf[ipos] < '0' || ibuf[ipos] > '9')) ipos++;
    int v = 0;
    while (ipos < ilen && ibuf[ipos] >= '0' && ibuf[ipos] <= '9') {
        v = v * 10 + (ibuf[ipos] - '0');
        ipos++;
    }
    return v;
}

struct Job {
    int speed;
    int duration;
    int deadline;
};

static inline bool byDeadline(const Job &a, const Job &b) {
    return a.deadline < b.deadline;
}
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp

static vector<int> heapSpeed, heapRemain;
static int heapSize;

static inline void heapPush(int speed, int remain) {
    int i = heapSize++;
    while (i > 0) {
        int p = (i - 1) >> 1;
        if (heapSpeed[p] >= speed) break;
        heapSpeed[i] = heapSpeed[p];
        heapRemain[i] = heapRemain[p];
        i = p;
    }
    heapSpeed[i] = speed;
    heapRemain[i] = remain;
}

static inline void heapPopRoot() {
    heapSize--;
    if (heapSize == 0) return;
    int speed = heapSpeed[heapSize];
    int remain = heapRemain[heapSize];
    int i = 0;
    while (true) {
        int left = i * 2 + 1;
        if (left >= heapSize) break;
        int right = left + 1;
        int chosen = left;
        if (right < heapSize && heapSpeed[right] > heapSpeed[left]) chosen = right;
        if (heapSpeed[chosen] <= speed) break;
        heapSpeed[i] = heapSpeed[chosen];
        heapRemain[i] = heapRemain[chosen];
        i = chosen;
    }
    heapSpeed[i] = speed;
    heapRemain[i] = remain;
}

int main() {
    readAll();
    int caseCount = nextInt();
    string out;
    out.reserve(1u << 16);
    vector<Job> jobs;
    char lineBuf[64];
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
    for (int tc = 0; tc < caseCount; tc++) {
        int n = nextInt();
        jobs.resize((size_t)n);
        for (int i = 0; i < n; i++) {
            jobs[i].speed = nextInt();
            jobs[i].duration = nextInt();
            jobs[i].deadline = nextInt();
        }
        sort(jobs.begin(), jobs.end(), byDeadline);

        heapSpeed.assign((size_t)n + 1, 0);
        heapRemain.assign((size_t)n + 1, 0);
        heapSize = 0;

        long long elapsed = 0;
        long double cost = 0.0L;
        for (int i = 0; i < n; i++) {
            int speed = jobs[i].speed;
            int duration = jobs[i].duration;
            int deadline = jobs[i].deadline;
            elapsed += duration;
            heapPush(speed, duration);
            while (elapsed > deadline) {
                int fastest = heapSpeed[0];
                long long excess = elapsed - deadline;
                int remain = heapRemain[0];
                long long reduced = (remain < excess) ? remain : excess;
                cost += (long double)reduced / (long double)fastest;
                elapsed -= reduced;
                int newRemain = remain - (int)reduced;
                if (newRemain == 0) heapPopRoot();
                else heapRemain[0] = newRemain;
            }
        }

        double ans = (double)cost;
        int len = snprintf(lineBuf, sizeof(lineBuf), "%.2f\n", ans);
        out.append(lineBuf, len);
        if (out.size() >= (1u << 18)) {
            fwrite(out.data(), 1, out.size(), stdout);
            out.clear();
        }
    }
    if (!out.empty()) fwrite(out.data(), 1, out.size(), stdout);
    free(ibuf);
    return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Deadline sort | O(N log N) per case | contract array |
| Heap work | O(N log N) per case | two flat arrays |
| Output | one write per block | block buffer |

Both flat arrays keep their capacity between cases.

| Measure | Big O |
|---|---|
| Time | O(c * N log N) |
| Space | O(N) |

Trying all `N!` job orders and testing each one is far slower than one sorted sweep.
