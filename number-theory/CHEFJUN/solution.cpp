#include <bits/stdc++.h>
using namespace std;
using u64 = unsigned long long;
using u128 = unsigned __int128;

const int flushBlockBytes = 1 << 16;

u64 multiplyMod(u64 left, u64 right, u64 modulus) {
    return (u64)((u128)left * right % modulus);
}

u64 powerMod(u64 base, u64 exponent, u64 modulus) {
    u64 result = 1 % modulus;
    base %= modulus;
    while (exponent > 0) {
        if (exponent & 1) result = multiplyMod(result, base, modulus);
        base = multiplyMod(base, base, modulus);
        exponent >>= 1;
    }
    return result;
}

bool isPrime(u64 value) {
    if (value < 2) return false;
    static const u64 smallPrimes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 prime : smallPrimes) {
        if (value % prime == 0) return value == prime;
    }
    u64 oddPart = value - 1;
    int powerOfTwo = 0;
    while ((oddPart & 1) == 0) {
        oddPart >>= 1;
        ++powerOfTwo;
    }
    static const u64 witnesses[] = {2, 3, 5, 7, 11, 13, 17};
    for (u64 witness : witnesses) {
        if (witness % value == 0) continue;
        u64 residue = powerMod(witness, oddPart, value);
        if (residue == 1 || residue == value - 1) continue;
        bool composite = true;
        for (int step = 1; step < powerOfTwo; ++step) {
            residue = multiplyMod(residue, residue, value);
            if (residue == value - 1) {
                composite = false;
                break;
            }
        }
        if (composite) return false;
    }
    return true;
}

long long squareNumber(long long x, long long y) {
    long long ring = max(llabs(x), llabs(y));
    if (ring == 0) return 0;
    long long sideSquared = 4 * ring * ring;
    if (x == ring && y != -ring) return (2 * ring - 1) * (2 * ring - 1) + (y + ring - 1);
    if (y == ring) return sideSquared - ring - x;
    if (x == -ring) return sideSquared + (ring - y);
    return sideSquared + 3 * ring + x;
}

long long nearestBlackDistance(long long x, long long y) {
    if (isPrime((u64)squareNumber(x, y))) return 0;
    for (long long distance = 1;; ++distance) {
        for (long long dx = -distance; dx <= distance; ++dx) {
            long long remainder = distance - llabs(dx);
            if (isPrime((u64)squareNumber(x + dx, y + remainder))) return distance;
            if (remainder != 0 && isPrime((u64)squareNumber(x + dx, y - remainder))) return distance;
        }
    }
}

int main() {
    string inputData;
    char chunk[flushBlockBytes];
    size_t got;
    while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) inputData.append(chunk, got);

    size_t scanPos = 0;
    auto nextInt = [&]() -> long long {
        while (scanPos < inputData.size() && inputData[scanPos] != '-' &&
               (inputData[scanPos] < '0' || inputData[scanPos] > '9')) ++scanPos;
        bool negative = false;
        if (scanPos < inputData.size() && inputData[scanPos] == '-') {
            negative = true;
            ++scanPos;
        }
        long long value = 0;
        while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return negative ? -value : value;
    };

    string outputBuffer;
    auto appendOutput = [&](long long value) {
        outputBuffer.append(to_string(value));
        outputBuffer.push_back('\n');
        if ((int)outputBuffer.size() >= flushBlockBytes) {
            fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
            outputBuffer.clear();
        }
    };

    long long caseCount = nextInt();
    for (long long index = 0; index < caseCount; ++index) {
        long long x = nextInt();
        long long y = nextInt();
        appendOutput(nearestBlackDistance(x, y));
    }
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
