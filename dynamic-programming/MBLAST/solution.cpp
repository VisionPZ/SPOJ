#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

static int trim(char *s) {
    int n = static_cast<int>(strlen(s));
    while (n > 0 && strchr(" \t\r\n", s[n - 1]) != nullptr) --n;
    s[n] = '\0';
    int p = 0;
    while (p < n && strchr(" \t\r\n", s[p]) != nullptr) ++p;
    if (p > 0) memmove(s, s + p, static_cast<size_t>(n - p) + 1);
    return n - p;
}

int main() {
    char a[4100];
    char b[4100];
    if (fgets(a, static_cast<int>(sizeof a), stdin) == nullptr) return 0;
    if (fgets(b, static_cast<int>(sizeof b), stdin) == nullptr) return 0;
    int k = 0;
    if (scanf("%d", &k) != 1) return 0;
    const int la = trim(a);
    const int lb = trim(b);
    const char *rows = a;
    const char *cols = b;
    int n = la;
    int m = lb;
    if (m > n) {
        std::swap(n, m);
        std::swap(rows, cols);
    }
    std::vector<int> previous(static_cast<size_t>(m) + 1);
    std::vector<int> current(static_cast<size_t>(m) + 1);
    for (int j = 0; j <= m; ++j) previous[static_cast<size_t>(j)] = j * k;
    for (int i = 1; i <= n; ++i) {
        current[0] = i * k;
        for (int j = 1; j <= m; ++j) {
            int diff = static_cast<unsigned char>(rows[i - 1]) -
                       static_cast<unsigned char>(cols[j - 1]);
            if (diff < 0) diff = -diff;
            int best = previous[static_cast<size_t>(j - 1)] + diff;
            best = std::min(best, previous[static_cast<size_t>(j)] + k);
            best = std::min(best, current[static_cast<size_t>(j - 1)] + k);
            current[static_cast<size_t>(j)] = best;
        }
        previous.swap(current);
    }
    printf("%d\n", previous[static_cast<size_t>(m)]);
    return 0;
}
