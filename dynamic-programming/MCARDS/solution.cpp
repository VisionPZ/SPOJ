#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int colors = 0;
    int perColor = 0;
    if (std::scanf("%d %d", &colors, &perColor) != 2) {
        return 0;
    }
    const int total = colors * perColor;
    std::vector<int> cardColor(total);
    std::vector<int> cardValue(total);
    for (int i = 0; i < total; ++i) {
        if (std::scanf("%d %d", &cardColor[i], &cardValue[i]) != 2) {
            return 0;
        }
    }
    std::vector<int> order(colors);
    for (int i = 0; i < colors; ++i) {
        order[i] = i;
    }
    int fixed = 0;
    do {
        std::vector<int> position(colors + 1);
        for (int i = 0; i < colors; ++i) {
            position[order[i] + 1] = i;
        }
        std::vector<int> tails;
        tails.reserve(total);
        for (int i = 0; i < total; ++i) {
            int key = position[cardColor[i]] * perColor + cardValue[i];
            std::vector<int>::iterator slot =
                std::lower_bound(tails.begin(), tails.end(), key);
            if (slot == tails.end()) {
                tails.push_back(key);
            } else {
                *slot = key;
            }
        }
        if (static_cast<int>(tails.size()) > fixed) {
            fixed = static_cast<int>(tails.size());
        }
    } while (std::next_permutation(order.begin(), order.end()));
    std::printf("%d\n", total - fixed);
    return 0;
}
