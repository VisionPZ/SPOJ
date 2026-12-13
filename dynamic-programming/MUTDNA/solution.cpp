#include <algorithm>
#include <cstdio>

int main() {
    int n = 0;
    if (std::scanf("%d", &n) != 1) {
        return 0;
    }
    static char s[1000002];
    if (std::scanf("%1000001s", s) != 1) {
        return 0;
    }
    const int inf = 1000000000;
    int dp0 = 0;
    int dp1 = inf;
    for (int i = n - 1; i >= 0; --i) {
        const int bad0 = s[i] == 'B' ? 1 : 0;
        const int bad1 = 1 - bad0;
        const int next0 = bad0 + std::min(dp0, dp1 + 1);
        const int next1 = bad1 + std::min(dp1, dp0 + 1);
        dp0 = next0;
        dp1 = next1;
    }
    std::printf("%d\n", std::min(dp0, dp1));
    return 0;
}
