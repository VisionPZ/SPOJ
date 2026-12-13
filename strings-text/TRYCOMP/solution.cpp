#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

namespace {

std::pair<int, int> better(const std::pair<int, int>& a, const std::pair<int, int>& b) {
    if (a.first != b.first) {
        return a.first > b.first ? a : b;
    }
    return a.second < b.second ? a : b;
}

}

int main() {
    int n = 0;
    if (std::scanf("%d", &n) != 1) {
        return 0;
    }
    char buffer[64];
    std::vector<std::string> words;
    words.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i) {
        if (std::scanf("%63s", buffer) != 1) {
            return 0;
        }
        words.emplace_back(buffer);
    }
    std::sort(words.begin(), words.end());
    std::vector<std::string> unique;
    std::vector<int> counts;
    unique.reserve(words.size());
    counts.reserve(words.size());
    for (std::size_t i = 0; i < words.size();) {
        std::size_t j = i + 1;
        while (j < words.size() && words[j] == words[i]) {
            ++j;
        }
        unique.push_back(words[i]);
        counts.push_back(static_cast<int>(j - i));
        i = j;
    }
    const int total = static_cast<int>(unique.size());
    int size = 1;
    while (size < total) {
        size *= 2;
    }
    std::vector<std::pair<int, int>> tree(
        static_cast<std::size_t>(2 * size), std::pair<int, int>(-1, 0));
    for (int i = 0; i < total; ++i) {
        tree[static_cast<std::size_t>(size + i)] =
            std::pair<int, int>(counts[static_cast<std::size_t>(i)], i);
    }
    for (int i = size - 1; i >= 1; --i) {
        tree[static_cast<std::size_t>(i)] =
            better(tree[static_cast<std::size_t>(2 * i)],
                   tree[static_cast<std::size_t>(2 * i + 1)]);
    }
    int q = 0;
    if (std::scanf("%d", &q) != 1) {
        return 0;
    }
    for (int i = 0; i < q; ++i) {
        if (std::scanf("%63s", buffer) != 1) {
            return 0;
        }
        const std::string prefix(buffer);
        std::string upper = prefix;
        upper.back() = static_cast<char>(upper.back() + 1);
        const int left = static_cast<int>(
            std::lower_bound(unique.begin(), unique.end(), prefix) - unique.begin());
        const int right = static_cast<int>(
            std::lower_bound(unique.begin(), unique.end(), upper) - unique.begin());
        if (left >= right) {
            std::printf("-1\n");
            continue;
        }
        std::pair<int, int> best(-1, 0);
        int low = left + size;
        int high = right + size;
        while (low < high) {
            if ((low & 1) != 0) {
                best = better(best, tree[static_cast<std::size_t>(low)]);
                ++low;
            }
            if ((high & 1) != 0) {
                --high;
                best = better(best, tree[static_cast<std::size_t>(high)]);
            }
            low /= 2;
            high /= 2;
        }
        std::printf("%s %d\n", unique[static_cast<std::size_t>(best.second)].c_str(),
                    best.first);
    }
    return 0;
}
