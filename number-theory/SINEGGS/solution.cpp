#include <cmath>
#include <cstdio>

int main() {
    int testCount = 0;
    if (std::scanf("%d", &testCount) != 1) {
        return 1;
    }
    for (int index = 0; index < testCount; ++index) {
        long long value = 0;
        if (std::scanf("%lld", &value) != 1) {
            return 1;
        }
        long long root = static_cast<long long>(std::sqrt(static_cast<long double>(value)));
        while ((root + 1) * (root + 1) <= value) {
            ++root;
        }
        while (root * root > value) {
            --root;
        }
        std::printf("%s\n", root * root == value ? "YES" : "NO");
    }
    return 0;
}
