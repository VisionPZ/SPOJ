#include <cstdio>

static char text[100005];
static char runs[100005];

int main() {
    int tests = 0;
    if (scanf("%d", &tests) != 1) return 1;
    for (int t = 0; t < tests; ++t) {
        if (scanf("%100000s", text) != 1) return 1;
        int count = 0;
        for (int i = 0; text[i] != '\0'; ++i) {
            if (i == 0 || text[i] != text[i - 1]) runs[count++] = text[i];
        }
        bool ok = true;
        for (int i = 0, j = count - 1; i < j; ++i, --j) {
            if (runs[i] != runs[j]) {
                ok = false;
                break;
            }
        }
        puts(ok ? "YES" : "NO");
    }
    return 0;
}
