#include <cstdio>
#include <utility>
#include <vector>

namespace {

constexpr int LIMIT = 1000000;
int smallest[LIMIT];

void buildSieve() {
    for (int value = 2; value < LIMIT; ++value) {
        smallest[value] = value;
    }
    for (int prime = 2; prime * prime < LIMIT; ++prime) {
        if (smallest[prime] != prime) {
            continue;
        }
        for (int multiple = prime * prime; multiple < LIMIT; multiple += prime) {
            if (smallest[multiple] == multiple) {
                smallest[multiple] = prime;
            }
        }
    }
}

std::vector<std::pair<int, int>> factorize(int value) {
    std::vector<std::pair<int, int>> factors;
    while (value > 1) {
        const int prime = smallest[value];
        int exponent = 0;
        while (value % prime == 0) {
            value /= prime;
            ++exponent;
        }
        factors.push_back(std::make_pair(prime, exponent));
    }
    return factors;
}

void solve(int first, int second, int index) {
    const std::vector<std::pair<int, int>> left = factorize(first);
    const std::vector<std::pair<int, int>> right = factorize(second);
    std::size_t i = 0;
    std::size_t j = 0;
    int ordinal = 0;
    int distance = 0;
    while (i < left.size() || j < right.size()) {
        ++ordinal;
        if (j == right.size() || (i < left.size() && left[i].first < right[j].first)) {
            distance += left[i].second;
            ++i;
        } else if (i == left.size() || right[j].first < left[i].first) {
            distance += right[j].second;
            ++j;
        } else {
            const int difference = left[i].second - right[j].second;
            distance += difference < 0 ? -difference : difference;
            ++i;
            ++j;
        }
    }
    std::printf("%d. %d:%d\n", index, ordinal, distance);
}

}

int main() {
    buildSieve();
    int first = 0;
    int second = 0;
    int index = 0;
    while (std::scanf("%d %d", &first, &second) == 2) {
        if (first == 0 && second == 0) {
            break;
        }
        ++index;
        solve(first, second, index);
    }
    return 0;
}
