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
