#include <algorithm>
#include <cstdio>
#include <unordered_map>

std::unordered_map<long long, int> memo;

int survival(int health, int armor, int last) {
    long long key = ((static_cast<long long>(health) << 32) |
                     (static_cast<long long>(armor) << 2)) + last + 1;
    auto it = memo.find(key);
    if (it != memo.end()) {
        return it->second;
    }
    int best = 0;
    for (int place = 0; place < 3; ++place) {
        if (place == last) {
            continue;
        }
        int next_health = health;
        int next_armor = armor;
        if (place == 0) {
            next_health += 3;
            next_armor += 2;
        } else if (place == 1) {
            next_health -= 5;
            next_armor -= 10;
        } else {
            next_health -= 20;
            next_armor += 5;
        }
        if (next_health > 0 && next_armor > 0) {
            best = std::max(best, 1 + survival(next_health, next_armor, place));
        }
    }
    memo[key] = best;
    return best;
}

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        int health;
        int armor;
        if (scanf("%d %d", &health, &armor) != 2) {
            return 0;
        }
        printf("%d\n", survival(health, armor, -1));
    }
    return 0;
}
