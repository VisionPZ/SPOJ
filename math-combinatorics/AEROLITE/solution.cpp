#include <cstdio>

namespace {

const int MOD = 11380;
const int MAXL = 10;
const int MAXD = 30;

int roundCount[MAXD + 1][MAXL + 1];
int squareCount[MAXD + 1][MAXL + 1][MAXL + 1];
int fullCount[MAXD + 1][MAXL + 1][MAXL + 1][MAXL + 1];

}

int main() {
    roundCount[0][0] = 1;
    squareCount[0][0][0] = 1;
    fullCount[0][0][0][0] = 1;
    for (int depth = 1; depth <= MAXD; ++depth) {
        int atomRound[MAXL + 1] = {};
        for (int c = 1; c <= MAXL; ++c) {
            atomRound[c] = roundCount[depth - 1][c - 1];
        }
        roundCount[depth][0] = 1;
        for (int c = 1; c <= MAXL; ++c) {
            long long total = atomRound[c];
            for (int u = 1; u < c; ++u) {
                total += static_cast<long long>(atomRound[u]) * roundCount[depth][c - u];
            }
            roundCount[depth][c] = static_cast<int>(total % MOD);
        }

        int atomSquare[MAXL + 1][MAXL + 1] = {};
        for (int b = 0; b <= MAXL; ++b) {
            for (int c = 0; c <= MAXL; ++c) {
                long long value = 0;
                if (b >= 1) {
                    value += squareCount[depth - 1][b - 1][c];
                }
                if (c >= 1 && b == 0) {
                    value += roundCount[depth - 1][c - 1];
                }
                atomSquare[b][c] = static_cast<int>(value % MOD);
            }
        }
        squareCount[depth][0][0] = 1;
        for (int b = 0; b <= MAXL; ++b) {
            for (int c = 0; c <= MAXL; ++c) {
                if (b == 0 && c == 0) {
                    continue;
                }
                long long total = atomSquare[b][c];
                for (int ub = 0; ub <= b; ++ub) {
                    for (int uc = 0; uc <= c; ++uc) {
                        if ((ub == 0 && uc == 0) || (ub == b && uc == c)) {
                            continue;
                        }
                        total += static_cast<long long>(atomSquare[ub][uc]) *
                                 squareCount[depth][b - ub][c - uc];
                    }
                }
                squareCount[depth][b][c] = static_cast<int>(total % MOD);
            }
        }

        int atomFull[MAXL + 1][MAXL + 1][MAXL + 1] = {};
        for (int a = 0; a <= MAXL; ++a) {
            for (int b = 0; b <= MAXL; ++b) {
                for (int c = 0; c <= MAXL; ++c) {
                    long long value = 0;
                    if (a >= 1) {
                        value += fullCount[depth - 1][a - 1][b][c];
                    }
                    if (b >= 1 && a == 0) {
                        value += squareCount[depth - 1][b - 1][c];
                    }
                    if (c >= 1 && a == 0 && b == 0) {
                        value += roundCount[depth - 1][c - 1];
                    }
                    atomFull[a][b][c] = static_cast<int>(value % MOD);
                }
            }
        }
        fullCount[depth][0][0][0] = 1;
        for (int a = 0; a <= MAXL; ++a) {
            for (int b = 0; b <= MAXL; ++b) {
                for (int c = 0; c <= MAXL; ++c) {
                    if (a == 0 && b == 0 && c == 0) {
                        continue;
                    }
                    long long total = atomFull[a][b][c];
                    for (int ua = 0; ua <= a; ++ua) {
                        for (int ub = 0; ub <= b; ++ub) {
                            for (int uc = 0; uc <= c; ++uc) {
                                if ((ua == 0 && ub == 0 && uc == 0) ||
                                    (ua == a && ub == b && uc == c)) {
                                    continue;
                                }
                                total += static_cast<long long>(atomFull[ua][ub][uc]) *
                                         fullCount[depth][a - ua][b - ub][c - uc];
                            }
                        }
                    }
                    fullCount[depth][a][b][c] = static_cast<int>(total % MOD);
                }
            }
        }
    }

    int l1 = 0;
    int l2 = 0;
    int l3 = 0;
    int d = 0;
    while (std::scanf("%d %d %d %d", &l1, &l2, &l3, &d) == 4) {
        int answer = 0;
        if (d == 0) {
            answer = fullCount[0][l1][l2][l3];
        } else {
            answer = fullCount[d][l1][l2][l3] - fullCount[d - 1][l1][l2][l3];
            if (answer < 0) {
                answer += MOD;
            }
        }
        std::printf("%d\n", answer);
    }
    return 0;
}
