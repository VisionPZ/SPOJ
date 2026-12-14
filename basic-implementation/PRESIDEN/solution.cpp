#include <cstdio>
#include <vector>

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) return 0;
    while (t-- > 0) {
        int c = 0;
        int v = 0;
        if (std::scanf("%d %d", &c, &v) != 2) return 0;
        std::vector<std::vector<int>> pref(v, std::vector<int>(c, 0));
        for (int i = 0; i < v; ++i) {
            for (int j = 0; j < c; ++j) {
                if (std::scanf("%d", &pref[i][j]) != 1) return 0;
            }
        }
        std::vector<int> votes(c + 1, 0);
        for (int i = 0; i < v; ++i) ++votes[pref[i][0]];
        int first = 1;
        for (int cand = 2; cand <= c; ++cand) {
            if (votes[cand] > votes[first]) first = cand;
        }
        if (votes[first] * 2 > v) {
            std::printf("%d 1\n", first);
            continue;
        }
        int second = 0;
        for (int cand = 1; cand <= c; ++cand) {
            if (cand == first) continue;
            if (second == 0 || votes[cand] > votes[second]) second = cand;
        }
        int lead = 0;
        int rival = 0;
        for (int i = 0; i < v; ++i) {
            for (int j = 0; j < c; ++j) {
                int cand = pref[i][j];
                if (cand == first) {
                    ++lead;
                    break;
                }
                if (cand == second) {
                    ++rival;
                    break;
                }
            }
        }
        if (lead > rival) {
            std::printf("%d 2\n", first);
        } else {
            std::printf("%d 2\n", second);
        }
    }
    return 0;
}
