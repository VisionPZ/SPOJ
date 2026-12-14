#include <cstdio>
#include <deque>

struct Block {
    long long pos;
    long long weight;
};

int main() {
    int cases = 0;
    if (scanf("%d", &cases) != 1) {
        return 0;
    }
    for (int c = 0; c < cases; ++c) {
        int n = 0;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        if (n <= 0) {
            continue;
        }
        long long first = 0;
        if (scanf("%lld", &first) != 1) {
            return 0;
        }
        if (n == 1) {
            printf("%lld\n", first);
            continue;
        }
        long long second = 0;
        if (scanf("%lld", &second) != 1) {
            return 0;
        }
        long long best = first + 2 * second;
        std::deque<Block> blocks;
        long long totalWeight = 0;
        long long totalMoment = 0;
        for (int i = 2; i < n; ++i) {
            long long value = 0;
            if (scanf("%lld", &value) != 1) {
                return 0;
            }
            long long time = i;
            long long peak = 1;
            long long area = 0;
            if (value > 0) {
                if (value > totalWeight) {
                    peak = time;
                    area = totalMoment - 2 * totalWeight;
                } else {
                    long long seenWeight = 0;
                    long long seenMoment = 0;
                    for (const Block &block : blocks) {
                        if (seenWeight + block.weight >= value) {
                            peak = 2 + time - block.pos;
                            area = seenMoment - block.pos * seenWeight;
                            break;
                        }
                        seenWeight += block.weight;
                        seenMoment += block.weight * block.pos;
                    }
                }
            }
            best += value + value * peak - area;
            if (value < 0) {
                Block block;
                block.pos = i + 1;
                block.weight = -value;
                blocks.push_front(block);
                totalWeight += block.weight;
                totalMoment += block.weight * block.pos;
            } else if (value > 0) {
                long long remaining = value;
                while (remaining > 0 && !blocks.empty()) {
                    Block &block = blocks.front();
                    long long take = block.weight < remaining ? block.weight : remaining;
                    block.weight -= take;
                    remaining -= take;
                    totalWeight -= take;
                    totalMoment -= take * block.pos;
                    if (block.weight == 0) {
                        blocks.pop_front();
                    }
                }
            }
        }
        printf("%lld\n", best);
    }
    return 0;
}
