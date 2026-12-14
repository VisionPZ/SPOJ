#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

int main() {
    int r;
    char col[1005];
    while (scanf("%d", &r) == 1) {
        if (r == 0) {
            break;
        }
        if (scanf("%1000s", col) != 1) {
            return 0;
        }
        int n = static_cast<int>(strlen(col));
        int start[26];
        int occ[26];
        int total = 0;
        for (int c = 0; c < 26; ++c) {
            occ[c] = 0;
        }
        for (int i = 0; i < n; ++i) {
            ++occ[col[i] - 'a'];
        }
        for (int c = 0; c < 26; ++c) {
            start[c] = total;
            total += occ[c];
            occ[c] = 0;
        }
        std::vector<int> lf(static_cast<size_t>(n));
        for (int i = 0; i < n; ++i) {
            int c = col[i] - 'a';
            lf[static_cast<size_t>(i)] = start[c] + occ[c];
            ++occ[c];
        }
        std::string out(static_cast<size_t>(n), ' ');
        int row = r - 1;
        for (int i = n - 1; i >= 0; --i) {
            out[static_cast<size_t>(i)] = col[row];
            row = lf[static_cast<size_t>(row)];
        }
        printf("%s\n", out.c_str());
    }
    return 0;
}
