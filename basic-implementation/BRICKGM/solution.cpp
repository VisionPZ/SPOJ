#include <cstdio>
#include <cstring>

static const int H = 20;
static const int W = 10;
static const int S = 14;
static const int R0 = 2;
static const int C0 = 2;
static const int BSZ = 24 * S;

static const int IN_BUF_SZ = 1 << 16;
static const int OUT_BUF_SZ = 1 << 16;

static unsigned char inBuf[IN_BUF_SZ];
static int inPos = 0;
static int inLen = 0;

static char outBuf[OUT_BUF_SZ];
static int outPos = 0;

static inline int readByte() {
    if (inPos >= inLen) {
        inLen = (int)std::fread(inBuf, 1, IN_BUF_SZ, stdin);
        inPos = 0;
        if (inLen <= 0) return -1;
    }
    return inBuf[inPos++];
}

static inline bool readInt(int &x) {
    int c = readByte();
    while (c != -1 && (c <= ' ')) c = readByte();
    if (c == -1) return false;
    int v = 0;
    while (c >= '0' && c <= '9') {
        v = v * 10 + (c - '0');
        c = readByte();
    }
    x = v;
    return true;
}

static inline bool readBrick(int out[3]) {
    for (int i = 0; i < 3; ++i) {
        int c = readByte();
        while (c != -1 && (c < '1' || c > '9')) c = readByte();
        if (c == -1) return false;
        out[i] = c - '0';
    }
    return true;
}

static inline void flushOut() {
    if (outPos > 0) {
        std::fwrite(outBuf, 1, (size_t)outPos, stdout);
        outPos = 0;
    }
}

static inline void writeMove(int col, int rot) {
    if (outPos + 8 >= OUT_BUF_SZ) flushOut();
    if (col == 10) {
        outBuf[outPos++] = '1';
        outBuf[outPos++] = '0';
    } else {
        outBuf[outPos++] = (char)('0' + col);
    }
    outBuf[outPos++] = ' ';
    outBuf[outPos++] = (char)('0' + rot);
    outBuf[outPos++] = '\n';
}

struct Board {
    unsigned char g[BSZ];
    int h[S];
    int maxH;
};

static inline void clearBoard(Board &b) {
    std::memset(b.g, 0, sizeof(b.g));
    for (int i = 0; i < S; ++i) b.h[i] = 0;
    b.maxH = 0;
}

static inline bool hasLineAt(const unsigned char *g, int r0, int c) {
    int base = r0 * S + c;
    unsigned char v0 = g[base];
    unsigned char v1 = g[base + S];
    unsigned char v2 = g[base + 2 * S];
    if (v0 == v1 && v1 == v2) return true;
    if (g[base - S] == v0 && (g[base - 2 * S] == v0 || v1 == v0)) return true;
    unsigned char vs[3];
    vs[0] = v0;
    vs[1] = v1;
    vs[2] = v2;
    for (int i = 0; i < 3; ++i) {
        int pos = base + i * S;
        unsigned char v = vs[i];
        int p = pos + 1;
        int cnt = 1;
        while (g[p] == v) { ++cnt; ++p; }
        p = pos - 1;
        while (g[p] == v) { ++cnt; --p; }
        if (cnt >= 3) return true;

        p = pos + (S + 1);
        cnt = 1;
        while (g[p] == v) { ++cnt; p += (S + 1); }
        p = pos - (S + 1);
        while (g[p] == v) { ++cnt; p -= (S + 1); }
        if (cnt >= 3) return true;

        p = pos + (S - 1);
        cnt = 1;
        while (g[p] == v) { ++cnt; p += (S - 1); }
        p = pos - (S - 1);
        while (g[p] == v) { ++cnt; p -= (S - 1); }
        if (cnt >= 3) return true;
    }
    return false;
}

static long long simulateFromPlaced(Board &b, int r0, int c) {
    unsigned int markCol[S];
    unsigned char *g = b.g;
    long long totalScore = 0;
    int step = 0;
    for (;;) {
        for (int cc = C0; cc < C0 + W; ++cc) markCol[cc] = 0;
        long long sumSq = 0;
        int lines = 0;
        if (step == 0) {
            int base = r0 * S + c;
            for (int i = 0; i < 3; ++i) {
                int r = r0 + i;
                int pos = base + i * S;
                unsigned char v = g[pos];
                unsigned int bit = 1u << r;

                int p = pos;
                int sc = c;
                while (g[p - 1] == v) { --p; --sc; }
                int ln = 0;
                while (g[p] == v) { ++ln; ++p; }
                if (ln >= 3) {
                    ++lines;
                    sumSq += (long long)ln * ln;
                    for (int q = 0; q < ln; ++q) markCol[sc + q] |= bit;
                }

                int rr = r;
                int cc = c;
                p = pos;
                while (g[p - (S + 1)] == v) { p -= (S + 1); --rr; --cc; }
                ln = 0;
                while (g[p] == v) { ++ln; p += (S + 1); }
                if (ln >= 3) {
                    ++lines;
                    sumSq += (long long)ln * ln;
                    for (int q = 0; q < ln; ++q) markCol[cc + q] |= (1u << (rr + q));
                }

                rr = r;
                cc = c;
                p = pos;
                while (g[p - (S - 1)] == v) { p -= (S - 1); --rr; ++cc; }
                ln = 0;
                while (g[p] == v) { ++ln; p += (S - 1); }
                if (ln >= 3) {
                    ++lines;
                    sumSq += (long long)ln * ln;
                    for (int q = 0; q < ln; ++q) markCol[cc - q] |= (1u << (rr + q));
                }
            }
            int hc = b.h[c];
            int r = R0;
            int rend = R0 + hc;
            while (r < rend) {
                unsigned char v = g[r * S + c];
                int e = r + 1;
                while (e < rend && g[e * S + c] == v) ++e;
                int ln = e - r;
                if (ln >= 3) {
                    ++lines;
                    sumSq += (long long)ln * ln;
                    markCol[c] |= ((1u << ln) - 1u) << r;
                }
                r = e;
            }
        } else {
            for (int cc = C0; cc < C0 + W; ++cc) {
                int hc = b.h[cc];
                int rend = R0 + hc;
                int p = R0 * S + cc;
                for (int r = R0; r < rend; ++r, p += S) {
                    unsigned char v = g[p];
                    if (g[p - 1] != v && g[p + 1] == v && g[p + 2] == v) {
                        int ln = 3;
                        int q = p + 3;
                        while (g[q] == v) { ++ln; ++q; }
                        ++lines;
                        sumSq += (long long)ln * ln;
                        unsigned int bit = 1u << r;
                        for (int k = 0; k < ln; ++k) markCol[cc + k] |= bit;
                    }
                    if (g[p - S] != v && g[p + S] == v && g[p + 2 * S] == v) {
                        int ln = 3;
                        int q = p + 3 * S;
                        while (g[q] == v) { ++ln; q += S; }
                        ++lines;
                        sumSq += (long long)ln * ln;
                        markCol[cc] |= ((1u << ln) - 1u) << r;
                    }
                    if (g[p - (S + 1)] != v && g[p + (S + 1)] == v && g[p + 2 * (S + 1)] == v) {
                        int ln = 3;
                        int q = p + 3 * (S + 1);
                        while (g[q] == v) { ++ln; q += (S + 1); }
                        ++lines;
                        sumSq += (long long)ln * ln;
                        for (int k = 0; k < ln; ++k) markCol[cc + k] |= (1u << (r + k));
                    }
                    if (g[p - (S - 1)] != v && g[p + (S - 1)] == v && g[p + 2 * (S - 1)] == v) {
                        int ln = 3;
                        int q = p + 3 * (S - 1);
                        while (g[q] == v) { ++ln; q += (S - 1); }
                        ++lines;
                        sumSq += (long long)ln * ln;
                        for (int k = 0; k < ln; ++k) markCol[cc - k] |= (1u << (r + k));
                    }
                }
            }
        }
        if (lines == 0) break;
        ++step;
        totalScore += sumSq * lines * step;
        int nm = 0;
        for (int cc = C0; cc < C0 + W; ++cc) {
            int hc = b.h[cc];
            unsigned int m = markCol[cc];
            if (m) {
                int rend = R0 + hc;
                int nr = R0;
                for (int r = R0; r < rend; ++r) {
                    if (!(m & (1u << r))) {
                        g[nr * S + cc] = g[r * S + cc];
                        ++nr;
                    }
                }
                for (int r = nr; r < rend; ++r) g[r * S + cc] = 0;
                hc = nr - R0;
                b.h[cc] = hc;
            }
            if (hc > nm) nm = hc;
        }
        b.maxH = nm;
    }
    return totalScore;
}

struct Params {
    int pairW;
    int gapW;
    int mscW;
    int h2W;
    int bumpW;
    int dangerStart;
    int overW;
    int beam;
    int useGaps;
};

static inline int heightPenalty(int hc, const Params &pr) {
    int pen = 0;
    if (hc >= pr.dangerStart) {
        int d = hc - (pr.dangerStart - 1);
        pen += d * d * pr.overW;
    }
    if (hc == 17) pen += pr.overW * 12;
    return pen;
}

static inline void calcFeatures(const Board &b, const Params &pr,
                                int &pairs, int &gaps, int &sumH2, int &bump, int &over) {
    const unsigned char *g = b.g;
    pairs = 0;
    gaps = 0;
    sumH2 = 0;
    bump = 0;
    over = 0;
    int prevH = 0;
    for (int cc = C0; cc < C0 + W; ++cc) {
        int hc = b.h[cc];
        sumH2 += hc * hc;
        over += heightPenalty(hc, pr);
        if (cc > C0) {
            int df = hc - prevH;
            bump += df < 0 ? -df : df;
        }
        prevH = hc;
        int rend = R0 + hc;
        int p = R0 * S + cc;
        if (pr.useGaps) {
            for (int r = R0; r < rend; ++r, p += S) {
                unsigned char v = g[p];
                pairs += (g[p + 1] == v) + (g[p + S] == v) + (g[p + S + 1] == v) + (g[p + S - 1] == v);
                if (g[p + 1] == 0 && g[p + 2] == v) ++gaps;
                if (g[p + S + 1] == 0 && g[p + 2 * (S + 1)] == v) ++gaps;
                if (g[p + S - 1] == 0 && g[p + 2 * (S - 1)] == v) ++gaps;
            }
        } else {
            for (int r = R0; r < rend; ++r, p += S) {
                unsigned char v = g[p];
                pairs += (g[p + 1] == v) + (g[p + S] == v) + (g[p + S + 1] == v) + (g[p + S - 1] == v);
            }
        }
    }
}

static inline long long scoreNoClear(const Board &b, int col, int r0, int t, int m, int bot,
                                     int basePairs, int baseGaps, int baseH2, int baseBump, int baseOver,
                                     const Params &pr) {
    const unsigned char *g = b.g;
    int oldH = b.h[col];
    int newH = oldH + 3;
    int dp = 0;
    int dg = 0;
    int base = r0 * S + col;
    unsigned char vs[3];
    vs[0] = (unsigned char)bot;
    vs[1] = (unsigned char)m;
    vs[2] = (unsigned char)t;
    for (int i = 0; i < 3; ++i) {
        int p = base + i * S;
        unsigned char v = vs[i];
        dp += (g[p - 1] == v) + (g[p + 1] == v)
            + (g[p - S - 1] == v) + (g[p - S + 1] == v)
            + (g[p + S - 1] == v) + (g[p + S + 1] == v);
        if (i == 0 && g[p - S] == v) ++dp;
        if (i < 2 && vs[i + 1] == v) ++dp;
        if (pr.useGaps) {
            if (g[p - 1] == 0 && g[p - 2] == v) ++dg;
            if (g[p + 1] == 0 && g[p + 2] == v) ++dg;
            if (g[p - S - 1] == 0 && g[p - 2 * S - 2] == v) ++dg;
            if (g[p - S + 1] == 0 && g[p - 2 * S + 2] == v) ++dg;
            if (g[p + S - 1] == 0 && g[p + 2 * S - 2] == v) ++dg;
            if (g[p + S + 1] == 0 && g[p + 2 * S + 2] == v) ++dg;
        }
    }
    int sumH2 = baseH2 - oldH * oldH + newH * newH;
    int over = baseOver - heightPenalty(oldH, pr) + heightPenalty(newH, pr);
    int nb = 0;
    int ob = 0;
    if (col > C0) {
        int lh = b.h[col - 1];
        int d1 = newH - lh;
        int d0 = oldH - lh;
        nb += d1 < 0 ? -d1 : d1;
        ob += d0 < 0 ? -d0 : d0;
    }
    if (col < C0 + W - 1) {
        int rh = b.h[col + 1];
        int d1 = newH - rh;
        int d0 = oldH - rh;
        nb += d1 < 0 ? -d1 : d1;
        ob += d0 < 0 ? -d0 : d0;
    }
    return (long long)(basePairs + dp) * pr.pairW
         + (long long)(baseGaps + dg) * pr.gapW
         - (long long)sumH2 * pr.h2W
         - (long long)over
         - (long long)(baseBump + nb - ob) * pr.bumpW;
}

static inline long long evalFull(const Board &b, const Params &pr) {
    int pairs, gaps, sumH2, bump, over;
    calcFeatures(b, pr, pairs, gaps, sumH2, bump, over);
    return (long long)pairs * pr.pairW
         + (long long)gaps * pr.gapW
         - (long long)sumH2 * pr.h2W
         - (long long)over
         - (long long)bump * pr.bumpW;
}

struct Cand {
    long long val;
    int col;
    int rot;
};

static Params chooseParams(int k, int n) {
    Params p;
    if (k <= 3) {
        p.pairW = 48; p.gapW = 0; p.mscW = 1; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 110; p.beam = 1; p.useGaps = 0;
    } else if (k == 4) {
        p.pairW = 45; p.gapW = 0; p.mscW = 1; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 110; p.beam = 1; p.useGaps = 0;
    } else if (k == 5) {
        p.pairW = 35; p.gapW = 0; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = 1; p.useGaps = 0;
    } else if (k == 6) {
        p.pairW = 35; p.gapW = 12; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = (n <= 50000 ? 5 : 3); p.useGaps = 1;
    } else if (k == 7) {
        p.pairW = 35; p.gapW = 12; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = (n <= 50000 ? 5 : 3); p.useGaps = 1;
    } else if (k == 8) {
        p.pairW = 22; p.gapW = 8; p.mscW = 4; p.h2W = 1; p.bumpW = 2;
        p.dangerStart = 15; p.overW = 80; p.beam = 5; p.useGaps = 1;
    } else {
        p.pairW = 18; p.gapW = 6; p.mscW = 4; p.h2W = 1; p.bumpW = 2;
        p.dangerStart = 15; p.overW = 80; p.beam = (n <= 20000 ? 8 : 5); p.useGaps = 1;
    }
    return p;
}

static inline void fillRotations(const int raw[3], int rv[3][3], int &nRot) {
    rv[0][0] = raw[0]; rv[0][1] = raw[1]; rv[0][2] = raw[2];
    rv[1][0] = raw[2]; rv[1][1] = raw[0]; rv[1][2] = raw[1];
    rv[2][0] = raw[1]; rv[2][1] = raw[2]; rv[2][2] = raw[0];
    nRot = (raw[0] == raw[1] && raw[1] == raw[2]) ? 1 : 3;
}

int main() {
    int n = 0;
    int k = 0;
    if (!readInt(n) || !readInt(k) || n <= 0) return 0;
    Params pr = chooseParams(k, n);

    int curBrick[3];
    int nextBrick[3];
    bool hasCur = readBrick(curBrick);
    bool hasNext = hasCur && (n > 1) && readBrick(nextBrick);

    Board b;
    clearBoard(b);

    for (int i = 0; i < n && hasCur; ++i) {
        int rotVals[3][3];
        int nRot = 0;
        fillRotations(curBrick, rotVals, nRot);

        int bp, bg, bh2, bbm, bov;
        calcFeatures(b, pr, bp, bg, bh2, bbm, bov);

        Cand cands[30];
        int nc = 0;
        for (int col = C0; col < C0 + W; ++col) {
            int hc = b.h[col];
            if (hc + 3 > H) continue;
            int r0 = R0 + hc;
            int base = r0 * S + col;
            for (int r = 0; r < nRot; ++r) {
                int t = rotVals[r][0];
                int m = rotVals[r][1];
                int bot = rotVals[r][2];
                b.g[base] = (unsigned char)bot;
                b.g[base + S] = (unsigned char)m;
                b.g[base + 2 * S] = (unsigned char)t;
                bool trig = hasLineAt(b.g, r0, col);
                long long val;
                if (!trig) {
                    b.g[base] = 0;
                    b.g[base + S] = 0;
                    b.g[base + 2 * S] = 0;
                    val = scoreNoClear(b, col, r0, t, m, bot, bp, bg, bh2, bbm, bov, pr);
                } else {
                    Board nb = b;
                    nb.h[col] = hc + 3;
                    if (nb.h[col] > nb.maxH) nb.maxH = nb.h[col];
                    b.g[base] = 0;
                    b.g[base + S] = 0;
                    b.g[base + 2 * S] = 0;
                    long long msc = simulateFromPlaced(nb, r0, col);
                    val = evalFull(nb, pr) + msc * pr.mscW;
                }
                cands[nc].val = val;
                cands[nc].col = col;
                cands[nc].rot = r;
                ++nc;
            }
        }
        if (nc == 0) break;

        int bestIdx = 0;
        if (pr.beam <= 1 || !hasNext) {
            for (int j = 1; j < nc; ++j) {
                if (cands[j].val > cands[bestIdx].val) bestIdx = j;
            }
        } else {
            int beam = pr.beam < nc ? pr.beam : nc;
            for (int j = 0; j < beam; ++j) {
                int mx = j;
                for (int q = j + 1; q < nc; ++q) {
                    if (cands[q].val > cands[mx].val) mx = q;
                }
                Cand tmp = cands[j];
                cands[j] = cands[mx];
                cands[mx] = tmp;
            }
            int r2v[3][3];
            int nRot2 = 0;
            fillRotations(nextBrick, r2v, nRot2);
            long long best2 = -9000000000000000000LL;
            for (int j = 0; j < beam; ++j) {
                Board nb = b;
                int c1 = cands[j].col;
                int r1 = cands[j].rot;
                int r01 = R0 + nb.h[c1];
                int base1 = r01 * S + c1;
                nb.g[base1] = (unsigned char)rotVals[r1][2];
                nb.g[base1 + S] = (unsigned char)rotVals[r1][1];
                nb.g[base1 + 2 * S] = (unsigned char)rotVals[r1][0];
                nb.h[c1] += 3;
                if (nb.h[c1] > nb.maxH) nb.maxH = nb.h[c1];
                long long m1 = hasLineAt(nb.g, r01, c1) ? simulateFromPlaced(nb, r01, c1) : 0;
                int bp2, bg2, bh22, bb2, bo2;
                calcFeatures(nb, pr, bp2, bg2, bh22, bb2, bo2);
                long long bestChild = -9000000000000000000LL;
                bool any2 = false;
                for (int col2 = C0; col2 < C0 + W; ++col2) {
                    int hc2 = nb.h[col2];
                    if (hc2 + 3 > H) continue;
                    int r02 = R0 + hc2;
                    int base2 = r02 * S + col2;
                    for (int rr2 = 0; rr2 < nRot2; ++rr2) {
                        int t2 = r2v[rr2][0];
                        int m2 = r2v[rr2][1];
                        int bot2 = r2v[rr2][2];
                        nb.g[base2] = (unsigned char)bot2;
                        nb.g[base2 + S] = (unsigned char)m2;
                        nb.g[base2 + 2 * S] = (unsigned char)t2;
                        bool trig2 = hasLineAt(nb.g, r02, col2);
                        long long v2;
                        if (!trig2) {
                            nb.g[base2] = 0;
                            nb.g[base2 + S] = 0;
                            nb.g[base2 + 2 * S] = 0;
                            v2 = scoreNoClear(nb, col2, r02, t2, m2, bot2, bp2, bg2, bh22, bb2, bo2, pr);
                        } else {
                            Board nb2 = nb;
                            nb2.h[col2] = hc2 + 3;
                            if (nb2.h[col2] > nb2.maxH) nb2.maxH = nb2.h[col2];
                            nb.g[base2] = 0;
                            nb.g[base2 + S] = 0;
                            nb.g[base2 + 2 * S] = 0;
                            long long ms2 = simulateFromPlaced(nb2, r02, col2);
                            v2 = evalFull(nb2, pr) + ms2 * pr.mscW;
                        }
                        if (!any2 || v2 > bestChild) {
                            any2 = true;
                            bestChild = v2;
                        }
                    }
                }
                long long comb = (any2 ? bestChild : -100000000LL) + m1 * pr.mscW;
                if (comb > best2) {
                    best2 = comb;
                    bestIdx = j;
                }
            }
        }

        int chosenCol = cands[bestIdx].col;
        int chosenRot = cands[bestIdx].rot;
        writeMove(chosenCol - C0 + 1, chosenRot);

        int r0 = R0 + b.h[chosenCol];
        int base = r0 * S + chosenCol;
        b.g[base] = (unsigned char)rotVals[chosenRot][2];
        b.g[base + S] = (unsigned char)rotVals[chosenRot][1];
        b.g[base + 2 * S] = (unsigned char)rotVals[chosenRot][0];
        b.h[chosenCol] += 3;
        if (b.h[chosenCol] > b.maxH) b.maxH = b.h[chosenCol];
        if (hasLineAt(b.g, r0, chosenCol)) simulateFromPlaced(b, r0, chosenCol);

        if (hasNext) {
            curBrick[0] = nextBrick[0];
            curBrick[1] = nextBrick[1];
            curBrick[2] = nextBrick[2];
            hasCur = true;
            hasNext = (i + 2 < n) && readBrick(nextBrick);
        } else {
            hasCur = false;
        }
    }
    flushOut();
    return 0;
}
