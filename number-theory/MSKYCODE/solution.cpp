#include <cstdio>
#include <cstring>

const int LIMIT = 10000;
int mu[LIMIT + 1];

static void buildMu() {
  static int primes[LIMIT + 1];
  static bool composite[LIMIT + 1];
  int primeCount = 0;
  mu[1] = 1;
  for (int value = 2; value <= LIMIT; value++) {
    if (!composite[value]) {
      primes[primeCount++] = value;
      mu[value] = -1;
    }
    for (int index = 0; index < primeCount; index++) {
      int prime = primes[index];
      int next = value * prime;
      if (next > LIMIT) break;
      composite[next] = true;
      if (value % prime == 0) {
        mu[next] = 0;
        break;
      }
      mu[next] = -mu[value];
    }
  }
}

static long long chooseFour(long long count) {
  if (count < 4) return 0;
  return count * (count - 1) * (count - 2) * (count - 3) / 24;
}

int main() {
  buildMu();
  static int frequency[LIMIT + 1];
  int starCount;
  while (std::scanf("%d", &starCount) == 1) {
    std::memset(frequency, 0, sizeof frequency);
    int largest = 0;
    for (int index = 0; index < starCount; index++) {
      int id;
      if (std::scanf("%d", &id) != 1) return 0;
      frequency[id]++;
      if (id > largest) largest = id;
    }
    long long answer = 0;
    for (int divisor = 1; divisor <= largest; divisor++) {
      if (mu[divisor] == 0) continue;
      long long divisible = 0;
      for (int multiple = divisor; multiple <= largest; multiple += divisor) {
        divisible += frequency[multiple];
      }
      answer += static_cast<long long>(mu[divisor]) * chooseFour(divisible);
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
