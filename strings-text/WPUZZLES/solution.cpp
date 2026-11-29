#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
using namespace std;

static char *ibuf;
static size_t ipos, ilen;

static void readAll() {
    size_t cap = 1u << 22;
    if (fseek(stdin, 0, SEEK_END) == 0) {
        long sz = ftell(stdin);
        if (sz > 0) cap = (size_t)sz + 1;
        fseek(stdin, 0, SEEK_SET);
    }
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

static inline void skipSpace() {
    while (ipos < ilen && (unsigned char)ibuf[ipos] <= ' ') ipos++;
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

static inline int nextWord(char *out) {
    skipSpace();
    int n = 0;
    while (ipos < ilen && (unsigned char)ibuf[ipos] > ' ') out[n++] = ibuf[ipos++];
    out[n] = 0;
    return n;
}

static inline void appendInt(string &s, int v) {
    char buf[16];
    int n = 0;
    if (v == 0) buf[n++] = '0';
    else {
        char t[16]; int m = 0;
        while (v > 0) { t[m++] = (char)('0' + v % 10); v /= 10; }
        while (m > 0) buf[n++] = t[--m];
    }
    s.append(buf, n);
}

static vector<int> nxt, failLink, dictLink, outHead;
static vector<int> bfsQueue;

static inline int createNode() {
    int id = (int)failLink.size();
    size_t old = nxt.size();
    nxt.resize(old + 26);
    for (int i = 0; i < 26; i++) nxt[old + i] = -1;
    failLink.push_back(0);
    dictLink.push_back(0);
    outHead.push_back(-1);
    return id;
}

static void buildLinks() {
    for (int c = 0; c < 26; c++) if (nxt[c] < 0) nxt[c] = 0;
    bfsQueue.clear();
    for (int c = 0; c < 26; c++) {
        int child = nxt[c];
        if (child != 0) bfsQueue.push_back(child);
    }
    size_t head = 0;
    while (head < bfsQueue.size()) {
        int node = bfsQueue[head++];
        int base = node * 26;
        int fbase = failLink[node] * 26;
        for (int c = 0; c < 26; c++) {
            int child = nxt[base + c];
            if (child < 0) continue;
            failLink[child] = nxt[fbase + c];
            bfsQueue.push_back(child);
        }
        for (int c = 0; c < 26; c++)
            if (nxt[base + c] < 0) nxt[base + c] = nxt[fbase + c];
    }
    for (size_t qi = 0; qi < bfsQueue.size(); qi++) {
        int node = bfsQueue[qi];
        int f = failLink[node];
        dictLink[node] = (outHead[f] != -1) ? f : dictLink[f];
    }
}

static const int ROW_STEP[8] = {-1, -1, 0, 1, 1, 1, 0, -1};
static const int COL_STEP[8] = {0, 1, 1, 1, 0, -1, -1, -1};

int main() {
    readAll();
    int caseCount = nextInt();
    string out;
    out.reserve(1u << 20);
    char *wordBuf = (char*)malloc(8192);

    for (int tc = 0; tc < caseCount; tc++) {
        int R = nextInt();
        int C = nextInt();
        int W = nextInt();

        vector<unsigned char> grid((size_t)R * C);
        for (int r = 0; r < R; r++) {
            skipSpace();
            unsigned char *row = &grid[(size_t)r * C];
            for (int c = 0; c < C; c++) {
                while (ipos < ilen && (unsigned char)ibuf[ipos] < 'A') ipos++;
                row[c] = (unsigned char)(ibuf[ipos++] - 'A');
            }
        }

        vector<string> words(W);
        size_t totalLen = 0;
        for (int i = 0; i < W; i++) {
            int n = nextWord(wordBuf);
            words[i].assign(wordBuf, n);
            totalLen += (size_t)n;
        }

        nxt.clear();     nxt.reserve((totalLen + 1) * 26);
        failLink.clear(); failLink.reserve(totalLen + 1);
        dictLink.clear(); dictLink.reserve(totalLen + 1);
        outHead.clear();  outHead.reserve(totalLen + 1);
        createNode();

        vector<int> outNext(W), wordLen(W);
        for (int i = 0; i < W; i++) {
            const string &w = words[i];
            int state = 0;
            for (size_t k = 0; k < w.size(); k++) {
                int letter = w[k] - 'A';
                int slot = state * 26 + letter;
                int child = nxt[slot];
                if (child < 0) {
                    child = createNode();
                    nxt[slot] = child;
                }
                state = child;
            }
            wordLen[i] = (int)w.size();
            outNext[i] = outHead[state];
            outHead[state] = i;
        }
        words.clear();
        words.shrink_to_fit();
        buildLinks();

        vector<int> ansR(W), ansC(W);
        vector<char> ansD(W), seen(W, 0);
        int found = 0;

        for (int d = 0; d < 8 && found < W; d++) {
            int rs = ROW_STEP[d], cs = COL_STEP[d];
            for (int sr = 0; sr < R && found < W; sr++) {
                for (int sc = 0; sc < C && found < W; sc++) {
                    int br = sr - rs, bc = sc - cs;
                    if (br >= 0 && br < R && bc >= 0 && bc < C) continue;
                    int state = 0, wr = sr, wc = sc;
                    while (wr >= 0 && wr < R && wc >= 0 && wc < C && found < W) {
                        state = nxt[state * 26 + grid[(size_t)wr * C + wc]];
                        int out = state;
                        while (out != 0) {
                            for (int w = outHead[out]; w != -1; w = outNext[w]) {
                                if (!seen[w]) {
                                    int off = wordLen[w] - 1;
                                    ansR[w] = wr - off * rs;
                                    ansC[w] = wc - off * cs;
                                    ansD[w] = (char)('A' + d);
                                    seen[w] = 1;
                                    found++;
                                }
                            }
                            out = dictLink[out];
                        }
                        wr += rs;
                        wc += cs;
                    }
                }
            }
        }

        if (tc > 0) out.push_back('\n');
        for (int i = 0; i < W; i++) {
            appendInt(out, ansR[i]);
            out.push_back(' ');
            appendInt(out, ansC[i]);
            out.push_back(' ');
            out.push_back(ansD[i]);
            out.push_back('\n');
            if (out.size() >= (1u << 18)) {
                fwrite(out.data(), 1, out.size(), stdout);
                out.clear();
            }
        }
    }
    if (!out.empty()) fwrite(out.data(), 1, out.size(), stdout);
    free(wordBuf);
    free(ibuf);
    return 0;
}
