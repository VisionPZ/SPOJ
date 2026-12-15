#include <cstdio>

namespace {

constexpr int MAX_EXPONENT = 60;
constexpr unsigned long long MAX_ROOT = 1000000001ULL;

unsigned long long phiTable[MAX_EXPONENT + 1];

void buildPhiTable() {
    for (int index = 0; index <= MAX_EXPONENT; ++index) {
        phiTable[index] = static_cast<unsigned long long>(index);
    }
    for (int prime = 2; prime <= MAX_EXPONENT; ++prime) {
        if (phiTable[prime] == static_cast<unsigned long long>(prime)) {
            for (int multiple = prime; multiple <= MAX_EXPONENT; multiple += prime) {
                phiTable[multiple] -= phiTable[multiple] / static_cast<unsigned long long>(prime);
            }
        }
    }
}

unsigned long long powerCapped(unsigned long long base, int exponent, unsigned long long cap) {
    unsigned long long result = 1;
    for (int step = 0; step < exponent; ++step) {
        if (result > cap / base) {
            return cap + 1;
        }
        result *= base;
    }
    return result;
}

unsigned long long integerRoot(unsigned long long value, int exponent) {
    if (exponent == 1) {
        return value;
    }
    unsigned long long low = 1;
    unsigned long long high = 2;
    while (high <= MAX_ROOT && powerCapped(high, exponent, value) <= value) {
        low = high;
        high *= 2;
    }
    if (high > MAX_ROOT) {
        high = MAX_ROOT;
    }
    while (low < high) {
        unsigned long long middle = low + (high - low + 1) / 2;
        if (powerCapped(middle, exponent, value) <= value) {
            low = middle;
        } else {
            high = middle - 1;
        }
    }
    return low;
}

unsigned long long prefixSum(unsigned long long limit) {
    if (limit < 2) {
        return 0;
    }
    unsigned long long total = 0;
    for (int exponent = 1; exponent <= MAX_EXPONENT; ++exponent) {
        unsigned long long root = integerRoot(limit, exponent);
        if (root < 2) {
            break;
        }
        total += phiTable[exponent] * (root - 1);
    }
    return total;
}

}

int main() {
    buildPhiTable();
    unsigned long long first = 0;
    unsigned long long last = 0;
    while (std::scanf("%llu %llu", &first, &last) == 2) {
        if (first == 0 && last == 0) {
            break;
        }
        unsigned long long before = first > 0 ? first - 1 : 0;
        std::printf("%llu\n", prefixSum(last) - prefixSum(before));
    }
    return 0;
}
