#include <algorithm>
#include <climits>
#include <cstdio>
#include <vector>

int main() {
    int coinCount;
    while (std::scanf("%d", &coinCount) == 1) {
        std::vector<int> coins(coinCount);
        bool complete = true;
        for (int index = 0; index < coinCount; ++index) {
            if (std::scanf("%d", &coins[index]) != 1) {
                complete = false;
                break;
            }
        }
        if (!complete) {
            return 1;
        }
        std::vector<int> suffix(coinCount + 1, 0);
        for (int index = coinCount - 1; index >= 0; --index) {
            suffix[index] = suffix[index + 1] + coins[index];
        }
        int width = coinCount + 1;
        std::vector<int> best(width * width, 0);
        for (int taken = coinCount - 1; taken >= 0; --taken) {
            int lowest = INT_MAX;
            int available = coinCount - taken;
            for (int previous = 1; previous <= coinCount; ++previous) {
                int take = 2 * previous - 1;
                if (take <= available) {
                    lowest = std::min(lowest, best[(taken + take) * width + take]);
                }
                take = 2 * previous;
                if (take <= available) {
                    lowest = std::min(lowest, best[(taken + take) * width + take]);
                }
                best[taken * width + previous] = suffix[taken] - lowest;
            }
        }
        std::printf("%d\n", best[1]);
    }
    return 0;
}
