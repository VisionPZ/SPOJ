#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;

static const int BFS_MAX = 20;

struct FastInput {
    static const int SZ = 1 << 20;
    char buf[SZ];
    int len, pos;
    FastInput(): len(0), pos(0) {}
    inline int gc() {
        if (pos >= len) {
            len = (int)fread(buf, 1, SZ, stdin);
            pos = 0;
            if (len == 0) return -1;
        }
        return buf[pos++];
    }
    int nextInt() {
        int c = gc();
        while (c != -1 && (c < '0' || c > '9') && c != '-') c = gc();
        int sign = 1;
        if (c == '-') { sign = -1; c = gc(); }
        int v = 0;
        while (c >= '0' && c <= '9') { v = v * 10 + (c - '0'); c = gc(); }
        return v * sign;
    }
    string nextToken() {
        int c = gc();
        while (c != -1 && c <= ' ') c = gc();
        string s;
        while (c > ' ') { s.push_back((char)c); c = gc(); }
        return s;
    }
};

static vector<int> bfsDist;
static int bfsN = -1;
static int strideMask;

static void buildBfs(int n) {
    bfsN = n;
    strideMask = (1 << n) - 1;
    int rows = n + 2;
    bfsDist.assign((size_t)rows * (1u << n), -1);
    vector<int> queue((size_t)rows * (1u << n));
    size_t head = 0, tail = 0;
    for (int mask = 0; mask < (1 << n); ++mask) {
        size_t idx = (size_t)mask;
        bfsDist[idx] = 0;
        queue[tail++] = idx;
    }
    size_t stride = 1u << n;
    while (head < tail) {
        int cur = queue[head++];
        int p = (int)(cur / stride) - 1;
        int mask = (int)(cur & strideMask);
        int nd = bfsDist[cur] + 1;
        if (p - 1 >= -1) {
            size_t ni = (size_t)(p - 1 + 1) * stride + mask;
            if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
        }
        int beyond = p + 1;
        int bb = n - 1 - beyond;
        if (beyond <= n && (beyond >= n || bb < 0 || ((mask >> bb) & 1) == 0)) {
            size_t ni = (size_t)(beyond + 1) * stride + mask;
            if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
        }
        int d = p - 1;
        if (d >= 0 && d < n) {
            int rb = n - 1 - d;
            int cb = n - 2 - d;
            if (rb == 0 || (cb >= 0 && ((mask >> cb) & 1) == 1)) {
                int nm = mask ^ (1 << rb);
                size_t ni = (size_t)(p + 1) * stride + nm;
                if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
            }
        }
    }
}

static int ctz64(uint64_t v) {
    int c = 0;
    while ((v & 1) == 0) { v >>= 1; ++c; }
    return c;
}
static int pop64(uint64_t v) {
    int c = 0;
    while (v) { v &= v - 1; ++c; }
    return c;
}
static int64_t segmentCost(int64_t rank, int n) {
    return 3 * rank + (int64_t)n + 2 - (int64_t)pop64((uint64_t)rank) -
           (int64_t)pop64((uint64_t)(rank + 1));
}
static int64_t closedForm(int n, int p, int64_t bits) {
    if (p < 0) return 0;
    int64_t rank = bits;
    int64_t sh = bits >> 1;
    while (sh > 0) { rank ^= sh; sh >>= 1; }
    if (rank == 0) return (int64_t)p + 1;
    int64_t mid = (((int64_t)1 << (n + 1)) - 1) / 3;
    int ex = n - ctz64((uint64_t)rank);
    int en = (rank == mid) ? n : n - ctz64((uint64_t)(rank + 1));
    int lo = min(ex, en), hi = max(ex, en);
    if (p < lo) return (int64_t)(lo - p) + closedForm(n, lo, bits);
    if (p > hi) return (int64_t)(p - hi) + closedForm(n, hi, bits);
    int slide = abs(p - ex);
    if (rank <= mid) return (int64_t)slide + 1 + segmentCost(rank - 1, n);
    int64_t rc = (rank - mid) +
                 (rank - 1 - (int64_t)pop64((uint64_t)(rank - 1))) -
                 (mid - 1 - (int64_t)pop64((uint64_t)(mid - 1))) +
                 (rank - (int64_t)pop64((uint64_t)rank)) -
                 (mid - (int64_t)pop64((uint64_t)mid));
    return (int64_t)slide + 1 + segmentCost(mid - 1, n) + rc;
}

int main() {
    FastInput in;
    int count = in.nextInt();
    string out;
    out.reserve((size_t)count * 12);
    char tmp[32];
    for (int t = 0; t < count; ++t) {
        int n = in.nextInt();
        string s = in.nextToken();
        int p = in.nextInt();
        int64_t bits = 0;
        for (int i = 0; i < n; ++i)
            if (s[i] == 'v') bits |= (int64_t)1 << (n - 1 - i);
        bool safe = true;
        for (int i = p + 1; i < n; ++i)
            if (s[i] == 'v') { safe = false; break; }
        int64_t ans;
        if (!safe && n <= BFS_MAX) {
            if (bfsN != n) buildBfs(n);
            size_t idx = (size_t)(p + 1) * (1u << n) + (size_t)bits;
            ans = bfsDist[idx];
        } else {
            ans = closedForm(n, p, bits);
        }
        int len = sprintf(tmp, "%lld\n", (long long)ans);
        out.append(tmp, len);
        if (out.size() >= (1u << 18)) {
            fwrite(out.data(), 1, out.size(), stdout);
            out.clear();
        }
    }
    fwrite(out.data(), 1, out.size(), stdout);
    return 0;
}
