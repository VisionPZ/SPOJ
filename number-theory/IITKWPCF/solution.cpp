#include <algorithm>
#include <cstdio>

namespace {

const int sieveLimit = 707107;

bool composite[sieveLimit + 1];
int primes[60000];
int primeCount = 0;
long long divisors[16384];
char outputBuffer[1 << 20];
int outputLength = 0;

void buildPrimes() {
  for (int value = 2; value <= sieveLimit; value++) {
    if (!composite[value]) {
      primes[primeCount++] = value;
      if ((long long)value * value <= sieveLimit) {
        for (int multiple = value * value; multiple <= sieveLimit; multiple += value) {
          composite[multiple] = true;
        }
      }
    }
  }
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void writeChar(char symbol) {
  if (outputLength == (int)sizeof(outputBuffer)) flushOutput();
  outputBuffer[outputLength++] = symbol;
}

void writeNumber(long long value) {
  char digits[20];
  int length = 0;
  do {
    digits[length++] = char('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (length > 0) writeChar(digits[--length]);
}

}

int main() {
  buildPrimes();
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long n;
    if (std::scanf("%lld", &n) != 1) return 0;
    if (n <= 0 || n % 2 != 0) {
      writeChar('0');
      writeChar('\n');
      continue;
    }
    long long m = n / 2;
    long long factorPrime[16];
    int factorExponent[16];
    int factorCount = 0;
    long long remaining = m;
    for (int index = 0; index < primeCount && (long long)primes[index] * primes[index] <= remaining; index++) {
      if (remaining % primes[index] == 0) {
        int exponent = 0;
        while (remaining % primes[index] == 0) {
          remaining /= primes[index];
          exponent++;
        }
        factorPrime[factorCount] = primes[index];
        factorExponent[factorCount] = exponent;
        factorCount++;
      }
    }
    if (remaining > 1) {
      factorPrime[factorCount] = remaining;
      factorExponent[factorCount] = 1;
      factorCount++;
    }
    int divisorCount = 1;
    divisors[0] = 1;
    for (int index = 0; index < factorCount; index++) {
      int previousCount = divisorCount;
      long long power = 1;
      for (int exponent = 1; exponent <= factorExponent[index]; exponent++) {
        power *= factorPrime[index];
        for (int position = 0; position < previousCount; position++) {
          divisors[divisorCount++] = divisors[position] * power;
        }
      }
    }
    std::sort(divisors, divisors + divisorCount);
    int answerCount = 0;
    for (int index = 0; index < divisorCount; index++) {
      bool isPrime = false;
      for (int factor = 0; factor < factorCount; factor++) {
        if (factorPrime[factor] == divisors[index]) {
          isPrime = true;
          break;
        }
      }
      if (!isPrime) answerCount++;
    }
    if (answerCount == 0) {
      writeChar('0');
      writeChar('\n');
    } else {
      writeNumber(answerCount);
      for (int index = 0; index < divisorCount; index++) {
        bool isPrime = false;
        for (int factor = 0; factor < factorCount; factor++) {
          if (factorPrime[factor] == divisors[index]) {
            isPrime = true;
            break;
          }
        }
        if (!isPrime) {
          writeChar(' ');
          writeNumber(divisors[index]);
        }
      }
      writeChar('\n');
    }
  }
  flushOutput();
  return 0;
}
