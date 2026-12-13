#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {

constexpr long long kInfinity = 1000000000000000000LL;

long long assignment_cost(const int n, const int baby[], const int valid[]) {
    std::vector<long long> row_potential(n + 1, 0);
    std::vector<long long> column_potential(n + 1, 0);
    std::vector<int> matched_row(n + 1, 0);
    std::vector<int> previous_column(n + 1, 0);
    for (int row = 1; row <= n; ++row) {
        matched_row[0] = row;
        int column = 0;
        std::vector<long long> best(n + 1, kInfinity);
        std::vector<char> used(n + 1, 0);
        do {
            used[column] = 1;
            const int current_row = matched_row[column];
            int next_column = -1;
            long long delta = kInfinity;
            for (int candidate = 1; candidate <= n; ++candidate) {
                if (used[candidate]) {
                    continue;
                }
                const long long reduced =
                    std::abs(current_row - candidate) +
                    std::abs(baby[current_row - 1] - valid[candidate - 1]) -
                    row_potential[current_row] - column_potential[candidate];
                if (reduced < best[candidate]) {
                    best[candidate] = reduced;
                    previous_column[candidate] = column;
                }
                if (best[candidate] < delta) {
                    delta = best[candidate];
                    next_column = candidate;
                }
            }
            for (int candidate = 0; candidate <= n; ++candidate) {
                if (used[candidate]) {
                    row_potential[matched_row[candidate]] += delta;
                    column_potential[candidate] -= delta;
                } else {
                    best[candidate] -= delta;
                }
            }
            column = next_column;
        } while (matched_row[column] != 0);
        while (column != 0) {
            const int prior = previous_column[column];
            matched_row[column] = matched_row[prior];
            column = prior;
        }
    }
    return -column_potential[0];
}

}

int main() {
    int n = 0;
    while (std::scanf("%d", &n) == 1 && n != 0) {
        int baby[16] = {0};
        int valid[16] = {0};
        for (int index = 0; index < n; ++index) {
            if (std::scanf("%d", &baby[index]) != 1) {
                return 0;
            }
        }
        for (int index = 0; index < n; ++index) {
            if (std::scanf("%d", &valid[index]) != 1) {
                return 0;
            }
        }
        std::printf("%lld\n", assignment_cost(n, baby, valid));
    }
    return 0;
}
