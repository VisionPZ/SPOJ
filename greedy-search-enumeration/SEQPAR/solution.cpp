#include <algorithm>
#include <cstdio>
#include <vector>

const int INF = 1000000000;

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

int n, k;
int arr[15005];
long long pref[15005];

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