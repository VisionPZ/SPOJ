#include <cstdio>
#include <vector>

int main() {
    int t;
    if (std::scanf("%d", &t) != 1) return 0;
    std::vector<int> n(t), k(t);
    for (int i = 0; i < t; ++i) {
        if (std::scanf("%d %d", &n[i], &k[i]) != 2) return 0;
    }
    const int LIMIT = 545;
    int maxN = 0;
    for (int i = 0; i < t; ++i) {
        if (n[i] <= LIMIT && k[i] >= n[i] && k[i] <= 6 * n[i] && n[i] > maxN) {
            maxN = n[i];
        }
    }
    std::vector<std::vector<int>> byN(maxN + 1);
    for (int i = 0; i < t; ++i) {
        if (n[i] <= LIMIT && k[i] >= n[i] && k[i] <= 6 * n[i]) {
            byN[n[i]].push_back(i);
        }
    }
    std::vector<int> answer(t, 0);
    std::vector<double> cur(1, 1.0);
    for (int i = 1; i <= maxN; ++i) {
        std::vector<double> nxt(6 * i + 1, 0.0);
        double window = 0.0;
        for (int s = i; s <= 6 * i; ++s) {
            if (s - 1 <= 6 * (i - 1)) window += cur[s - 1];
            if (s - 7 >= 0) window -= cur[s - 7];
            nxt[s] = window / 6.0;
        }
        for (int index : byN[i]) {
            answer[index] = static_cast<int>(nxt[k[index]] * 100.0);
        }
        cur.swap(nxt);
    }
    for (int i = 0; i < t; ++i) {
        std::printf("%d\n", answer[i]);
    }
    return 0;
}
