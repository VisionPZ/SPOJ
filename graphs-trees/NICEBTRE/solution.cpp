#include <cstdio>
#include <vector>

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    char text[10001];
    for (int i = 0; i < t; ++i) {
        if (std::scanf("%10000s", text) != 1) {
            break;
        }
        std::vector<int> pending;
        int best = 0;
        for (const char *p = text; *p != '\0'; ++p) {
            if (static_cast<int>(pending.size()) > best) {
                best = static_cast<int>(pending.size());
            }
            if (*p == 'n') {
                pending.push_back(2);
            } else {
                while (!pending.empty()) {
                    --pending.back();
                    if (pending.back() > 0) {
                        break;
                    }
                    pending.pop_back();
                }
            }
        }
        std::printf("%d\n", best);
    }
    return 0;
}
