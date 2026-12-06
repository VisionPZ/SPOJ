# SEQPAR — Partition the Sequence (SPOJ)
<https://www.spoj.com/problems/SEQPAR/>

## Problem

Each case gives n integers and a number k. Partition the sequence into exactly k contiguous nonempty segments so the largest segment sum is as small as possible. Print that smallest maximum sum M.

Input starts with the number of test cases. Each case gives n and k on one line, then one integer per line for n lines. Output one integer M per test case.

The constraints:

| Item | Bound |
| --- | --- |
| Test cases | 1 to 10 |
| n | 1 to 15000 |
| k | 1 to n |
| Elements | -30000 to 30000 |
| Time limit | 7414 ms |
| Memory limit | 1536 MB |

Segment sums can overflow a 32-bit integer, so the search uses 64-bit signed values.

The sample input and output:

```
1
9 4
1
1
1
3
2
2
1
3
1
```

```
5
```

A partition with maximum sum 5 is `[1,1,1] [3,2] [2,1] [3,1]`.

## Idea

Binary search the answer M. For a candidate M, test whether a partition with exactly k segments and all segment sums ≤ M exists. Think of adjusting a brightness dial on a screen: turn it down until only the right number of contrast bands fit.

The test uses dynamic programming over prefix positions. Track two values for each prefix: the smallest and largest number of segments that can cover it while staying under M. If k lies between them for the full sequence, M works.

A segment tree over prefix sums makes the DP fast: for each position i, query all earlier positions whose prefix sum is at least pref[i] - M, and take the min and max segment counts from those. Update with the new pair for position i.

The search costs O(n log n log range) per case. A naive O(n²) DP per guess would be 15000² × log range, which is too slow for the limit.

Takeaway: binary search the answer, and use a range query over compressed prefix sums to check feasibility.

## Why It Works

1. Feasibility is monotone: if a limit M works, every larger limit also works.
2. The DP tracks the range of possible segment counts for each prefix under limit M.
3. A segment tree over compressed prefix sums gives the min and max segment count for any query in O(log n).
4. Binary search narrows the gap between sumNeg (all negatives together) and sumPos (all positives together).
5. The answer is the smallest M where k fits between the min and max segment count for the whole array.

These terms drive the search.

| Term | Meaning |
| --- | --- |
| `sumNeg` | sum of all negative elements, lower bound for M |
| `sumPos` | sum of all positive elements, upper bound for M |
| `dpMin[i]` | fewest segments to cover first i elements under limit M |
| `dpMax[i]` | most segments to cover first i elements under limit M |
| `comp` | sorted unique prefix sums, used as segment tree keys |

Each guess halves the remaining range.

A script traced the sample case, with nine elements and k = 4:

| Guess M | Feasible? | Branch |
| --- | --- | --- |
| 5 | yes | lower |
| 2 | no | raise |
| 3 | no | raise |
| 4 | no | raise |

The search lands at 5, matching the sample output.

## Code

**Segment tree for range min and max.**
```cpp
struct SegTree {
    int size;
    std::vector<int> minSeg;
    std::vector<int> maxSeg;

    void init(int n) {
        size = 1;
        while (size < n) size <<= 1;
        minSeg.assign(2 * size, INF);
        maxSeg.assign(2 * size, -INF);
    }

    void update(int pos, int mn, int mx) {
        int idx = pos + size;
        minSeg[idx] = mn;
        maxSeg[idx] = mx;
        idx >>= 1;
        while (idx) {
            int l = idx << 1;
            int r = l | 1;
            minSeg[idx] = minSeg[l] < minSeg[r] ? minSeg[l] : minSeg[r];
            maxSeg[idx] = maxSeg[l] > maxSeg[r] ? maxSeg[l] : maxSeg[r];
            idx >>= 1;
        }
    }

    void query(int l, int r, int& outMin, int& outMax) {
        outMin = INF;
        outMax = -INF;
        if (l > r) return;
        l += size;
        r += size;
        while (l <= r) {
            if (l & 1) {
                if (minSeg[l] < outMin) outMin = minSeg[l];
                if (maxSeg[l] > outMax) outMax = maxSeg[l];
                ++l;
            }
            if (!(r & 1)) {
                if (minSeg[r] < outMin) outMin = minSeg[r];
                if (maxSeg[r] > outMax) outMax = maxSeg[r];
                --r;
            }
            l >>= 1;
            r >>= 1;
        }
    }
};
```

A segment tree that stores both min and max at every node. `init` fills the leaf array with sentinel values. `update` changes one leaf and rebuilds its ancestors. `query` returns the min and max over a closed range.

**Feasibility check.**
```cpp
bool feasible(int limit, const std::vector<long long>& comp) {
    SegTree seg;
    seg.init(comp.size());

    int idx0 = int(std::lower_bound(comp.begin(), comp.end(), 0LL) - comp.begin());
    seg.update(idx0, 0, 0);

    for (int i = 1; i <= n; ++i) {
        long long needLow = pref[i] - limit;
        int ql = int(std::lower_bound(comp.begin(), comp.end(), needLow) - comp.begin());
        int qr = int(comp.size()) - 1;
        int qmin, qmax;
        seg.query(ql, qr, qmin, qmax);

        int dpMin, dpMax;
        if (qmin >= INF / 2) {
            dpMin = INF;
            dpMax = -INF;
        } else {
            dpMin = qmin + 1;
            dpMax = qmax + 1;
        }

        int cidx = int(std::lower_bound(comp.begin(), comp.end(), pref[i]) - comp.begin());
        seg.update(cidx, dpMin, dpMax);

        if (i == n) {
            if (dpMin <= k && k <= dpMax) return true;
        }
    }
    return false;
}
```

Place prefix 0 with 0 segments in the tree. For each position i, find all previous prefixes whose sum is at least `pref[i] - limit`. Query the tree for the min and max segment count among those. Add one segment to get the counts for prefix i, then insert that pair. If the final prefix has k within its range, the limit works.

**Main driver.**
```cpp
int main() {
    int testCount;
    scanf("%d", &testCount);
    while (testCount--) {
        scanf("%d %d", &n, &k);
        for (int i = 1; i <= n; ++i) {
            scanf("%d", &arr[i]);
        }

        pref[0] = 0;
        long long sumPos = 0;
        long long sumNeg = 0;
        for (int i = 1; i <= n; ++i) {
            pref[i] = pref[i - 1] + arr[i];
            if (arr[i] > 0) sumPos += arr[i];
            else sumNeg += arr[i];
        }

        std::vector<long long> comp;
        comp.reserve(n + 1);
        for (int i = 0; i <= n; ++i) {
            comp.push_back(pref[i]);
        }
        std::sort(comp.begin(), comp.end());
        comp.erase(std::unique(comp.begin(), comp.end()), comp.end());

        long long low = sumNeg;
        long long high = sumPos;
        long long answer = low;

        while (low <= high) {
            long long mid = (low + high) / 2;
            if (feasible(mid, comp)) {
                answer = mid;
                high = mid - 1;
            } else {
                low = mid + 1;
            }
        }
        printf("%lld\n", answer);
    }
    return 0;
}
```

Read the test count and each case. Build the prefix sums and compute bounds from the element signs. Compress the prefix sums so the segment tree fits. Binary search M between sumNeg and sumPos, calling feasible for each midpoint. Print the smallest M that works.

## Complexity

The element count n sets the work per case.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | O(n) | n integers |
| Prefix sum + compression | O(n log n) | O(n) |
| Binary search | O(log range) iterations | O(n) |
| Feasibility check | O(n log n) per iteration | O(n) |
| Total per case | O(n log n log range) | O(n) |

The log range factor covers roughly log2(sumPos - sumNeg) ≤ 30 iterations.

| Measure | Big O |
| --- | --- |
| Time per case | O(n log n log (sumPos - sumNeg)) |
| Space per case | O(n) |

A naive O(n²) DP per guess would be O(n² log range), which at n = 15000 is about 225 million operations per guess — too slow for the limit.