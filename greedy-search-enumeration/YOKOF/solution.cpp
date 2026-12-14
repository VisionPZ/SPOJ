#include <algorithm>
#include <cstdio>
#include <cstring>

namespace {

const int MAX_N = 1000;

int target;
int chain[32];
int answer[MAX_N + 1];

bool search(int depth, int limit, int maximum) {
    if (chain[depth] == target) return true;
    if (depth == limit) return false;
    int remaining = limit - depth;
    if (static_cast<long long>(maximum) << remaining < target) return false;
    for (int i = depth; i >= 0; --i) {
        int next = chain[depth] + chain[i];
        chain[depth + 1] = next;
        if (search(depth + 1, limit, std::max(maximum, next))) return true;
        next = chain[depth] - chain[i];
        if (next < 0) next = -next;
        if (next > 0) {
            chain[depth + 1] = next;
            if (search(depth + 1, limit, std::max(maximum, next))) return true;
        }
    }
    return false;
}

int solve(int value) {
    if (value == 1) return 0;
    target = value;
    int lower = 0;
    while ((1 << lower) < value) ++lower;
    for (int limit = lower; limit <= 20; ++limit) {
        chain[0] = 1;
        if (search(0, limit, 1)) return limit;
    }
    return -1;
}

}

int main() {
    std::memset(answer, -1, sizeof(answer));
    int value;
    while (std::scanf("%d", &value) == 1) {
        if (value == 0) break;
        if (answer[value] < 0) answer[value] = solve(value);
        std::printf("%d\n", answer[value]);
    }
    return 0;
}
