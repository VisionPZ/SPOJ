#include <cstdint>
#include <cstdio>

namespace {

constexpr int maxValue = 10000000;
constexpr int inputBufferBytes = 1 << 24;
constexpr int outputBufferBytes = 1 << 12;
constexpr int primeCapacity = 664580;
constexpr int markedPrimeCapacity = 1 << 20;

char inputData[inputBufferBytes];
int inputLength;
int inputPosition;

std::uint16_t smallestOddFactor[(maxValue >> 1) + 1];
int primeList[primeCapacity];
int primeCount;

std::uint8_t forbiddenPrime[maxValue + 1];
int markedPrimeList[markedPrimeCapacity];
int markedPrimeCount;

char outputData[outputBufferBytes];
int outputLength;

int readInt() {
    while (inputPosition < inputLength &&
           (inputData[inputPosition] < '0' || inputData[inputPosition] > '9')) {
        ++inputPosition;
    }
    int value = 0;
    while (inputPosition < inputLength &&
           inputData[inputPosition] >= '0' && inputData[inputPosition] <= '9') {
        value = value * 10 + (inputData[inputPosition] - '0');
        ++inputPosition;
    }
    return value;
}

void appendInt(int value) {
    char digits[12];
    int digitCount = 0;
    do {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value > 0);
    while (digitCount > 0) {
        outputData[outputLength++] = digits[--digitCount];
    }
    outputData[outputLength++] = '\n';
}

void buildPrimeTable() {
    for (int value = 3; value <= maxValue; value += 2) {
        int slot = value >> 1;
        if (smallestOddFactor[slot] == 0) {
            primeList[primeCount++] = value;
        }
        for (int index = 0; index < primeCount; ++index) {
            int prime = primeList[index];
            long long composite = static_cast<long long>(prime) * value;
            if (composite > maxValue) {
                break;
            }
            smallestOddFactor[composite >> 1] = static_cast<std::uint16_t>(prime);
            if (prime == value) {
                break;
            }
            if (smallestOddFactor[slot] != 0 && prime == smallestOddFactor[slot]) {
                break;
            }
        }
    }
}

void markFactor(int factor) {
    if (!forbiddenPrime[factor]) {
        forbiddenPrime[factor] = 1;
        markedPrimeList[markedPrimeCount++] = factor;
    }
}

void markPrimeFactors(int value) {
    if ((value & 1) == 0) {
        markFactor(2);
        do {
            value >>= 1;
        } while ((value & 1) == 0);
    }
    while (value > 1) {
        int factor = smallestOddFactor[value >> 1];
        if (factor == 0) {
            factor = value;
        }
        markFactor(factor);
        while (value % factor == 0) {
            value /= factor;
        }
    }
}

int nextPrime(int candidate) {
    if ((candidate & 1) == 0) {
        ++candidate;
    }
    for (; ; candidate += 2) {
        bool isPrime = true;
        for (int index = 0; index < primeCount; ++index) {
            long long prime = primeList[index];
            if (prime * prime > candidate) {
                break;
            }
            if (candidate % prime == 0) {
                isPrime = false;
                break;
            }
        }
        if (isPrime) {
            return candidate;
        }
    }
}

}

int main() {
    inputLength = static_cast<int>(fread(inputData, 1, inputBufferBytes, stdin));
    buildPrimeTable();
    int testCount = readInt();
    for (int test = 0; test < testCount; ++test) {
        markedPrimeCount = 0;
        int valueCount = readInt();
        for (int index = 0; index < valueCount; ++index) {
            markPrimeFactors(readInt());
        }
        int answer = 0;
        if (!forbiddenPrime[2]) {
            answer = 2;
        } else {
            for (int index = 0; index < primeCount; ++index) {
                int prime = primeList[index];
                if (!forbiddenPrime[prime]) {
                    answer = prime;
                    break;
                }
            }
        }
        if (answer == 0) {
            answer = nextPrime(maxValue + 1);
        }
        appendInt(answer);
        for (int index = 0; index < markedPrimeCount; ++index) {
            forbiddenPrime[markedPrimeList[index]] = 0;
        }
    }
    fwrite(outputData, 1, static_cast<size_t>(outputLength), stdout);
    return 0;
}
