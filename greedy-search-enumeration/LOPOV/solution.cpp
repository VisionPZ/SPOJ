#include <cstdio>
#include <vector>
#include <queue>
#include <algorithm>

int main() {
    static char input_buffer[1 << 24];
    setvbuf(stdin, input_buffer, _IOFBF, sizeof(input_buffer));
    int n, k;
    if (scanf("%d %d", &n, &k) != 2) return 1;
    std::vector<std::pair<int, int>> pieces(n);
    for (int i = 0; i < n; ++i) {
        if (scanf("%d %d", &pieces[i].first, &pieces[i].second) != 2) return 1;
    }
    std::vector<int> bags(k);
    for (int i = 0; i < k; ++i) {
        if (scanf("%d", &bags[i]) != 1) return 1;
    }
    std::sort(pieces.begin(), pieces.end());
    std::sort(bags.begin(), bags.end());
    std::priority_queue<int> heap;
    long long total = 0;
    int next = 0;
    for (int i = 0; i < k; ++i) {
        while (next < n && pieces[next].first <= bags[i]) {
            heap.push(pieces[next].second);
            ++next;
        }
        if (!heap.empty()) {
            total += heap.top();
            heap.pop();
        }
    }
    printf("%lld\n", total);
    return 0;
}
