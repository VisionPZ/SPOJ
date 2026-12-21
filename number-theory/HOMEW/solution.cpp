#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <vector>

using namespace std;
using U64 = uint64_t;

static U64 multiplyMod(U64 left, U64 right, U64 modulus) {
    return (U64)((__uint128_t)left * right % modulus);
}

static U64 powerMod(U64 base, U64 exponent, U64 modulus) {
    U64 result = 1;
    base %= modulus;
    while (exponent > 0) {
        if (exponent & 1) result = multiplyMod(result, base, modulus);
        base = multiplyMod(base, base, modulus);
        exponent >>= 1;
    }
    return result;
}

static bool isPrime(U64 value) {
    if (value < 2) return false;
    static const U64 smallPrimes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (U64 prime : smallPrimes) {
        if (value % prime == 0) return value == prime;
    }
    U64 oddPart = value - 1;
    int shift = 0;
    while ((oddPart & 1) == 0) {
        oddPart >>= 1;
        ++shift;
    }
    static const U64 bases[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
    for (U64 base : bases) {
        if (base % value == 0) continue;
        U64 witness = powerMod(base, oddPart, value);
        if (witness == 1 || witness == value - 1) continue;
        bool composite = true;
        for (int round = 1; round < shift; ++round) {
            witness = multiplyMod(witness, witness, value);
            if (witness == value - 1) {
                composite = false;
                break;
            }
        }
        if (composite) return false;
    }
    return true;
}

static U64 pollardRho(U64 value) {
    if (value % 2 == 0) return 2;
    if (value % 3 == 0) return 3;
    U64 constant = 1;
    while (true) {
        U64 slow = 2;
        U64 fast = 2;
        U64 divisor = 1;
        while (divisor == 1) {
            slow = (multiplyMod(slow, slow, value) + constant) % value;
            fast = (multiplyMod(fast, fast, value) + constant) % value;
            fast = (multiplyMod(fast, fast, value) + constant) % value;
            divisor = gcd(slow > fast ? slow - fast : fast - slow, value);
        }
        if (divisor != value) return divisor;
        ++constant;
    }
}

static void factor(U64 value, vector<U64>& primes) {
    if (value == 1) return;
    if (isPrime(value)) {
        primes.push_back(value);
        return;
    }
    U64 divisor = pollardRho(value);
    factor(divisor, primes);
    factor(value / divisor, primes);
}

int main() {
    while (true) {
        long long input = 0;
        if (scanf("%lld", &input) != 1) return 0;
        if (input == -1) break;
        U64 value = (U64)input;
        vector<U64> primes;
        factor(value, primes);
        sort(primes.begin(), primes.end());
        U64 integerPart = 1;
        size_t index = 0;
        while (index < primes.size()) {
            size_t end = index;
            while (end < primes.size() && primes[end] == primes[index]) ++end;
            U64 exponent = U64(end - index);
            for (U64 step = 0; step < exponent / 2; ++step) integerPart *= primes[index];
            index = end;
        }
        U64 rootPart = value / (integerPart * integerPart);
        printf("%llu %llu\n", (unsigned long long)integerPart, (unsigned long long)rootPart);
    }
    return 0;
}
