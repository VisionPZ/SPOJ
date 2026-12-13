#include <cstdio>
#include <vector>

int main() {
    int n = 0;
    if (scanf("%d", &n) != 1) {
        return 0;
    }
    std::vector<long long> prefix(static_cast<size_t>(n) + 1, 0);
    for (int index = 1; index <= n; ++index) {
        int people = 0;
        if (scanf("%d", &people) != 1) {
            return 1;
        }
        prefix[index] = prefix[index - 1] + people;
    }
    int queries = 0;
    if (scanf("%d", &queries) != 1) {
        return 1;
    }
    for (int index = 0; index < queries; ++index) {
        int first = 0;
        int last = 0;
        if (scanf("%d %d", &first, &last) != 2) {
            return 1;
        }
        printf("%lld\n", prefix[last] - prefix[first - 1]);
    }
    return 0;
}
