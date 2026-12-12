#include <cstdio>
#include <vector>

int main() {
    int amount = 0;
    int kinds = 0;
    while (std::scanf("%d %d", &amount, &kinds) == 2) {
        std::vector<int> prefix(kinds);
        int running = 0;
        for (int index = 0; index < kinds; ++index) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 1;
            }
            running += value;
            prefix[index] = running;
        }
        std::vector<bool> reachable(static_cast<std::size_t>(amount) + 1, false);
        reachable[0] = true;
        for (int coin : prefix) {
            for (int sum = coin; sum <= amount; ++sum) {
                if (reachable[sum - coin]) {
                    reachable[sum] = true;
                }
            }
        }
        std::printf("%s\n", reachable[amount] ? "YES" : "NO");
    }
    return 0;
}
