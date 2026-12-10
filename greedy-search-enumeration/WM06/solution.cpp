#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>

using namespace std;

static const int MAXN = 2224;

static int n;
static int perm[MAXN];
static int slotOf[MAXN];
static int facingOf[MAXN];
static vector<pair<int, int>> moves;

static void refreshSlots() {
    slotOf[0] = 0;
    facingOf[0] = 1;
    slotOf[n + 1] = n + 1;
    facingOf[n + 1] = 1;
    for (int i = 1; i <= n; ++i) {
        int v = perm[i], x = abs(v);
        slotOf[x] = i;
        facingOf[x] = v > 0 ? 1 : -1;
    }
}

static void turnBlock(int left, int right) {
    if (left > right) return;
    for (int i = left; i <= right; ++i) perm[i] = -perm[i];
    reverse(perm + left, perm + right + 1);
    for (int i = left; i <= right; ++i) {
        int v = perm[i], x = abs(v);
        slotOf[x] = i;
        facingOf[x] = v > 0 ? 1 : -1;
    }
    moves.push_back(make_pair(left, right));
}

static bool orientedPair(int k) {
    return facingOf[k] != facingOf[k + 1];
}

static void inducedBlock(int k, int &left, int &right) {
    int p = slotOf[k], q = slotOf[k + 1];
    int lo = min(p, q), hi = max(p, q);
    if (perm[lo] + perm[hi] == 1) {
        left = lo;
        right = hi - 1;
    } else {
        left = lo + 1;
        right = hi;
    }
}

static int scoreOf(int k) {
    int left, right;
    inducedBlock(k, left, right);
    int score = 0;
    for (int v = 0; v <= n; ++v) {
        int a = facingOf[v], b = facingOf[v + 1];
        if (slotOf[v] >= left && slotOf[v] <= right) a = -a;
        if (slotOf[v + 1] >= left && slotOf[v + 1] <= right) b = -b;
        if (a != b) ++score;
    }
    return score;
}

static void sortOriented() {
    while (true) {
        int bestK = -1, bestScore = -1;
        for (int k = 0; k <= n; ++k) {
            if (!orientedPair(k)) continue;
            int sc = scoreOf(k);
            if (sc > bestScore) {
                bestScore = sc;
                bestK = k;
            }
        }
        if (bestK < 0) return;
        int left, right;
        inducedBlock(bestK, left, right);
        turnBlock(left, right);
    }
}

struct Analysis {
    int cycles;
    int hurdles;
    bool fortress;
    int distance;
    vector<int> hurdleMin;
    vector<int> hurdleMax;
    vector<char> hurdleSuper;
};

static int sortingU[2 * MAXN + 4];
static int sortingPos[2 * MAXN + 4];
static int arcLeft[MAXN], arcRight[MAXN];
static char arcOriented[MAXN];
static int dsu[MAXN];

static int findRoot(int x) {
    while (dsu[x] != x) {
        dsu[x] = dsu[dsu[x]];
        x = dsu[x];
    }
    return x;
}

static void joinSets(int a, int b) {
    a = findRoot(a);
    b = findRoot(b);
    if (a != b) dsu[a] = b;
}

static bool circularContains(int outerMin, int outerMax, int innerMin, int innerMax, int modulus) {
    int outerLen = (outerMax - outerMin + modulus) % modulus + 1;
    int innerLen = (innerMax - innerMin + modulus) % modulus + 1;
    int offset = (innerMin - outerMin + modulus) % modulus;
    return offset + innerLen <= outerLen;
}

static int positionOfValue(const vector<int> &p, int value);

static void analyzePermutation(const vector<int> &p, bool wantSuper, Analysis &result) {
    int m = (int)p.size();
    int total = 2 * m + 2;
    sortingU[0] = 0;
    for (int i = 1; i <= m; ++i) {
        int v = p[i - 1], x = abs(v);
        if (v > 0) {
            sortingU[2 * i - 1] = 2 * x - 1;
            sortingU[2 * i] = 2 * x;
        } else {
            sortingU[2 * i - 1] = 2 * x;
            sortingU[2 * i] = 2 * x - 1;
        }
    }
    sortingU[2 * m + 1] = 2 * m + 1;
    for (int i = 0; i < total; ++i) sortingPos[sortingU[i]] = i;

    vector<char> seen(total, 0);
    int cycles = 0;
    for (int s = 0; s < total; ++s) {
        if (seen[s]) continue;
        ++cycles;
        int v = s;
        while (!seen[v]) {
            seen[v] = 1;
            int black = v ^ 1;
            seen[black] = 1;
            v = sortingPos[sortingU[black] ^ 1];
        }
    }

    for (int x = 0; x <= m; ++x) {
        int a = sortingPos[2 * x], b = sortingPos[2 * x + 1];
        arcLeft[x] = min(a, b);
        arcRight[x] = max(a, b);
        arcOriented[x] = ((arcRight[x] - arcLeft[x] + 1) & 1) ? 1 : 0;
        dsu[x] = x;
    }
    for (int x = 0; x <= m; ++x) {
        for (int y = x + 1; y <= m; ++y) {
            if (arcLeft[x] < arcLeft[y] && arcLeft[y] < arcRight[x] && arcRight[x] < arcRight[y]) {
                joinSets(x, y);
            } else if (arcLeft[y] < arcLeft[x] && arcLeft[x] < arcRight[y] && arcRight[y] < arcRight[x]) {
                joinSets(x, y);
            }
        }
    }

    vector<int> rootId(m + 1, -1);
    vector<vector<int>> compArcs;
    vector<char> compOriented;
    for (int x = 0; x <= m; ++x) {
        int root = findRoot(x);
        if (rootId[root] < 0) {
            rootId[root] = (int)compArcs.size();
            compArcs.push_back(vector<int>());
            compOriented.push_back(0);
        }
        int id = rootId[root];
        compArcs[id].push_back(x);
        if (arcOriented[x]) compOriented[id] = 1;
    }

    vector<int> compMin, compMax, compSize;
    for (int id = 0; id < (int)compArcs.size(); ++id) {
        vector<int> &arcs = compArcs[id];
        sort(arcs.begin(), arcs.end());
        int size = (int)arcs.size();
        int bestGap = -1, bestStart = 0, bestEnd = 0;
        for (int t = 0; t < size; ++t) {
            int nextArc = (t + 1 < size) ? arcs[t + 1] : arcs[0] + (m + 1);
            int gap = nextArc - arcs[t];
            if (gap > bestGap || (gap == bestGap && arcs[t] > bestEnd)) {
                bestGap = gap;
                bestStart = nextArc % (m + 1);
                bestEnd = arcs[t];
            }
        }
        compMin.push_back(bestStart);
        compMax.push_back(bestEnd);
        compSize.push_back(size);
    }

    vector<int> badIds;
    for (int id = 0; id < (int)compArcs.size(); ++id) {
        if (compOriented[id]) continue;
        if (compSize[id] == 1 && arcRight[compArcs[id][0]] - arcLeft[compArcs[id][0]] + 1 == 2) continue;
        badIds.push_back(id);
    }

    int modulus = m + 1;
    vector<int> hurdles;
    for (int idx = 0; idx < (int)badIds.size(); ++idx) {
        int a = badIds[idx];
        bool separates = false;
        for (int i = 0; i < (int)badIds.size() && !separates; ++i) {
            if (i == idx) continue;
            for (int j = i + 1; j < (int)badIds.size() && !separates; ++j) {
                if (j == idx) continue;
                bool bi = circularContains(compMin[a], compMax[a], compMin[badIds[i]], compMax[badIds[i]], modulus);
                bool bj = circularContains(compMin[a], compMax[a], compMin[badIds[j]], compMax[badIds[j]], modulus);
                if (bi != bj) separates = true;
            }
        }
        if (!separates) hurdles.push_back(a);
    }

    result.cycles = cycles;
    result.hurdles = (int)hurdles.size();
    result.hurdleMin.clear();
    result.hurdleMax.clear();
    result.hurdleSuper.assign(hurdles.size(), 0);
    for (int id : hurdles) {
        result.hurdleMin.push_back(compMin[id]);
        result.hurdleMax.push_back(compMax[id]);
    }
    result.fortress = false;
    if (wantSuper && result.hurdles > 0) {
        bool allSuper = true;
        Analysis inner;
        for (int idx = 0; idx < (int)hurdles.size(); ++idx) {
            int i = compMin[hurdles[idx]];
            vector<int> copy = p;
            int p1 = positionOfValue(copy, i);
            int p2 = positionOfValue(copy, i + 1);
            bool reduces = false;
            if (p1 >= -1 && p2 >= -1) {
                int lo = min(p1, p2), hi = max(p1, p2);
                if (lo + 1 <= hi - 1) {
                    for (int t = lo + 1; t <= hi - 1; ++t) copy[t] = -copy[t];
                    reverse(copy.begin() + lo + 1, copy.begin() + hi);
                    analyzePermutation(copy, false, inner);
                    reduces = inner.hurdles < result.hurdles;
                }
            }
            if (reduces) {
                allSuper = false;
            } else {
                result.hurdleSuper[idx] = 1;
            }
        }
        result.fortress = (result.hurdles % 2 == 1) && allSuper;
    }
    result.distance = m + 1 - cycles + result.hurdles + (result.fortress ? 1 : 0);
}

static void reducePermutation(vector<int> &reduced, vector<pair<int, int>> &spans) {
    vector<int> cur;
    spans.clear();
    for (int i = 1; i <= n; ++i) {
        cur.push_back(perm[i]);
        spans.push_back(make_pair(i, i));
    }
    bool changed = true;
    while (changed) {
        changed = false;
        for (int i = 0; i + 1 < (int)cur.size(); ++i) {
            if (cur[i + 1] == cur[i] + 1) {
                int removed = cur[i + 1];
                spans[i].second = spans[i + 1].second;
                cur.erase(cur.begin() + i + 1);
                spans.erase(spans.begin() + i + 1);
                for (int t = 0; t < (int)cur.size(); ++t) {
                    if (cur[t] > removed) --cur[t];
                }
                changed = true;
                break;
            }
        }
    }
    reduced = cur;
}

static int positionOfValue(const vector<int> &p, int value) {
    if (value == 0) return -1;
    if (value == (int)p.size() + 1) return (int)p.size();
    for (int t = 0; t < (int)p.size(); ++t) {
        if (abs(p[t]) == value) return t;
    }
    return -2;
}

static void solvePermutation() {
    sortOriented();
    while (true) {
        bool sorted = true;
        for (int i = 1; i <= n; ++i) {
            if (perm[i] != i) {
                sorted = false;
                break;
            }
        }
        if (sorted) return;

        vector<int> reduced;
        vector<pair<int, int>> spans;
        reducePermutation(reduced, spans);

        Analysis analysis;
        analyzePermutation(reduced, true, analysis);
        int m = (int)reduced.size();
        int target = analysis.distance;

        int simpleIndex = -1;
        for (int idx = 0; idx < analysis.hurdles; ++idx) {
            if (!analysis.hurdleSuper[idx]) {
                simpleIndex = idx;
                break;
            }
        }

        vector<pair<int, int>> candidates;
        if (analysis.hurdles == 1) {
            candidates.push_back(make_pair(0, -1));
        } else if (analysis.hurdles % 2 == 1 && simpleIndex >= 0) {
            candidates.push_back(make_pair(simpleIndex, -1));
        } else {
            int pairs[3][2] = {{0, 1}, {0, 2}, {1, 2}};
            for (auto &pr : pairs) {
                if (pr[0] < analysis.hurdles && pr[1] < analysis.hurdles && pr[0] != pr[1]) {
                    candidates.push_back(make_pair(pr[0], pr[1]));
                }
            }
        }

        bool chosen = false;
        int chosenLeft = 1, chosenRight = 1;
        for (auto &cand : candidates) {
            vector<int> copy = reduced;
            int lo, hi;
            if (cand.second < 0) {
                int value = analysis.hurdleMin[cand.first];
                int p1 = positionOfValue(copy, value);
                int p2 = positionOfValue(copy, value + 1);
                if (p1 < -1 || p2 < -1) continue;
                lo = min(p1, p2);
                hi = max(p1, p2);
                if (lo + 1 > hi - 1) continue;
                for (int t = lo + 1; t <= hi - 1; ++t) copy[t] = -copy[t];
                reverse(copy.begin() + lo + 1, copy.begin() + hi);
            } else {
                int rightValue = analysis.hurdleMax[cand.first] + 1;
                int leftValue = analysis.hurdleMin[cand.second];
                int p1 = positionOfValue(copy, rightValue);
                int p2 = positionOfValue(copy, leftValue);
                if (p1 < -1 || p2 < -1) continue;
                lo = min(p1, p2);
                hi = max(p1, p2);
                lo = max(lo, 0);
                hi = min(hi, m - 1);
                if (lo > hi) continue;
                for (int t = lo; t <= hi; ++t) copy[t] = -copy[t];
                reverse(copy.begin() + lo, copy.begin() + hi + 1);
            }
            Analysis after;
            analyzePermutation(copy, false, after);
            if (after.distance == target - 1) {
                chosen = true;
                if (cand.second < 0) {
                    chosenLeft = lo + 2;
                    chosenRight = hi;
                } else {
                    chosenLeft = lo + 1;
                    chosenRight = hi + 1;
                }
                break;
            }
        }
        if (!chosen) return;
        int fullLeft = spans[chosenLeft - 1].first;
        int fullRight = spans[chosenRight - 1].second;
        turnBlock(fullLeft, fullRight);
        sortOriented();
    }
}

static void solveCase(const vector<int> &init, const vector<int> &target,
                      vector<vector<int>> &trace) {
    n = (int)init.size();
    int inverse[MAXN];
    for (int i = 1; i <= n; ++i) {
        int v = target[i - 1], x = abs(v);
        inverse[x] = v > 0 ? i : -i;
    }
    vector<int> start(n);
    for (int i = 1; i <= n; ++i) {
        int v = init[i - 1], x = abs(v);
        start[i - 1] = v > 0 ? inverse[x] : -inverse[x];
    }
    perm[0] = 0;
    perm[n + 1] = n + 1;
    for (int i = 1; i <= n; ++i) perm[i] = start[i - 1];
    moves.clear();
    refreshSlots();
    solvePermutation();

    trace.clear();
    trace.push_back(start);
    for (auto &mv : moves) {
        int l = mv.first, r = mv.second;
        vector<int> next = trace.back();
        for (int t = l - 1; t <= r - 1; ++t) next[t] = -next[t];
        reverse(next.begin() + l - 1, next.begin() + r);
        trace.push_back(next);
    }
}

static char outputBuffer[1 << 16];
static int outputLength;

static void flushOutput() {
    if (outputLength) {
        fwrite(outputBuffer, 1, outputLength, stdout);
        outputLength = 0;
    }
}

static void putCharBuffered(char c) {
    if (outputLength == (int)sizeof(outputBuffer)) flushOutput();
    outputBuffer[outputLength++] = c;
}

static void putIntBuffered(int value) {
    if (value < 0) {
        putCharBuffered('-');
        value = -value;
    }
    char digits[12];
    int count = 0;
    do {
        digits[count++] = (char)('0' + value % 10);
        value /= 10;
    } while (value);
    while (count) putCharBuffered(digits[--count]);
}

static void putText(const char *text) {
    while (*text) putCharBuffered(*text++);
}

static char inputBuffer[1 << 16];
static int inputLength, inputPos;

static int nextChar() {
    if (inputPos == inputLength) {
        inputLength = (int)fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
        inputPos = 0;
        if (inputLength <= 0) return -1;
    }
    return inputBuffer[inputPos++];
}

static int readInt() {
    int c = nextChar();
    while (c == ' ' || c == '\n' || c == '\r' || c == '\t') c = nextChar();
    if (c < 0) return -1;
    int sign = 1;
    if (c == '-') {
        sign = -1;
        c = nextChar();
    } else if (c == '+') {
        c = nextChar();
    }
    int value = 0;
    while (c >= '0' && c <= '9') {
        value = value * 10 + (c - '0');
        c = nextChar();
    }
    return sign * value;
}

int main() {
    static int initLine[MAXN], targetLine[MAXN];
    while (true) {
        int size = readInt();
        if (size <= 0) break;
        n = size;
        for (int i = 0; i < n; ++i) initLine[i] = readInt();
        for (int i = 0; i < n; ++i) targetLine[i] = readInt();
        vector<int> init(initLine, initLine + n);
        vector<int> target(targetLine, targetLine + n);
        vector<vector<int>> trace;
        solveCase(init, target, trace);
        putIntBuffered((int)trace.size() - 1);
        putText(" Steps\n");
        for (auto &state : trace) {
            for (int i = 0; i < n; ++i) {
                if (i) putCharBuffered(' ');
                int v = state[i], p = abs(v);
                int orig = targetLine[p - 1];
                if (v < 0) orig = -orig;
                if (orig > 0) putCharBuffered('+');
                putIntBuffered(orig);
            }
            putCharBuffered('\n');
        }
    }
    flushOutput();
    return 0;
}
