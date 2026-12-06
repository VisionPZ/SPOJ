#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>

using namespace std;

int n;
int perm[2222];
int target[2222];
vector<vector<int>> steps;

void applyRev(int i, int j) {
    int len = j - i + 1;
    for (int k = 0; k < len / 2; k++) {
        int a = i + k;
        int b = j - k;
        int tmp = perm[a];
        perm[a] = -perm[b];
        perm[b] = -tmp;
    }
    if (len % 2 == 1) {
        int m = i + len / 2;
        perm[m] = -perm[m];
    }
}

void snap() {
    vector<int> s(n);
    for (int i = 0; i < n; i++) s[i] = perm[i];
    steps.push_back(s);
}

int undone() {
    for (int i = 0; i < n; i++) {
        if (perm[i] != i + 1) return 1;
    }
    return 0;
}

int findOrientedRev(int &ri, int &rj) {
    int m = 2 * n + 2;
    int *u = new int[m];
    u[0] = 0;
    for (int i = 1; i <= n; i++) {
        int v = perm[i - 1];
        if (v > 0) { u[2 * i - 1] = 2 * v - 1; u[2 * i] = 2 * v; }
        else { u[2 * i - 1] = 2 * (-v); u[2 * i] = 2 * (-v) - 1; }
    }
    u[2 * n + 1] = 2 * n + 1;
    int bestK = -1;
    int bestSpan = 1000000;
    for (int k = 0; k <= n; k++) {
        int lv = 2 * k, rv = 2 * k + 1;
        int p = -1, q = -1;
        for (int t = 0; t < m; t++) {
            if (u[t] == lv) p = t;
            if (u[t] == rv) q = t;
        }
        if (p < 0 || q < 0) continue;
        if (p > q) swap(p, q);
        int span = q - p + 1;
        if (span > 1 && span % 2 == 1) {
            if (span < bestSpan) {
                bestSpan = span;
                bestK = k;
            }
        }
    }
    delete[] u;
    if (bestK >= 0) {
        int m2 = 2 * n + 2;
        int *u2 = new int[m2];
        u2[0] = 0;
        for (int i = 1; i <= n; i++) {
            int v = perm[i - 1];
            if (v > 0) { u2[2 * i - 1] = 2 * v - 1; u2[2 * i] = 2 * v; }
            else { u2[2 * i - 1] = 2 * (-v); u2[2 * i] = 2 * (-v) - 1; }
        }
        u2[2 * n + 1] = 2 * n + 1;
        int lv = 2 * bestK, rv = 2 * bestK + 1;
        int p = -1, q = -1;
        for (int t = 0; t < m2; t++) {
            if (u2[t] == lv) p = t;
            if (u2[t] == rv) q = t;
        }
        delete[] u2;
        if (p > q) swap(p, q);
        ri = (p + 2) / 2;
        rj = q / 2;
        if (ri >= 1 && rj <= n && ri <= rj) return 1;
    }
    return 0;
}

int findHurdleRev(int &ri, int &rj) {
    int pos[2222];
    for (int i = 0; i < n; i++) {
        int av = abs(perm[i]);
        if (av >= 1 && av <= n) pos[av] = i;
    }
    for (int v = 1; v < n; v++) {
        if (pos[v] + 1 != pos[v + 1]) {
            int i = pos[v];
            int j = pos[v + 1];
            if (i > j) swap(i, j);
            ri = i + 2;
            rj = j + 1;
            if (ri > rj) { ri = i + 1; rj = j; }
            if (ri >= 1 && rj <= n && ri <= rj) return 1;
            ri = i + 1; rj = j;
            return 1;
        }
    }
    return 0;
}

int main() {
    while (true) {
        scanf("%d", &n);
        if (n == 0) break;
        steps.clear();
        vector<int> init(n);
        for (int i = 0; i < n; i++) scanf("%d", &init[i]);
        for (int i = 0; i < n; i++) scanf("%d", &target[i]);
        int inv[2222];
        for (int i = 0; i < n; i++) {
            int v = target[i], av = abs(v);
            inv[av] = (v > 0) ? (i + 1) : -(i + 1);
        }
        for (int i = 0; i < n; i++) {
            int v = init[i], av = abs(v), si = (v > 0) ? 1 : -1;
            int mapped = inv[av];
            int sm = (mapped > 0) ? 1 : -1;
            if (si != sm) mapped = -abs(mapped);
            perm[i] = mapped;
        }
        snap();
        int limit = n * 15;
        while (undone() && limit-- > 0) {
            int ri, rj;
            if (findOrientedRev(ri, rj)) {
                applyRev(ri - 1, rj - 1);
            } else {
                if (findHurdleRev(ri, rj)) {
                    applyRev(ri - 1, rj - 1);
                } else {
                    break;
                }
            }
            snap();
        }
        int cnt = (int)steps.size() - 1;
        printf("%d Steps\n", cnt);
        for (const auto &s : steps) {
            for (int i = 0; i < n; i++) {
                if (i > 0) putchar(' ');
                int v = s[i], p = abs(v);
                int orig = target[p - 1];
                if (v < 0) orig = -orig;
                if (orig > 0) putchar('+');
                printf("%d", orig);
            }
            putchar('\n');
        }
    }
    return 0;
}