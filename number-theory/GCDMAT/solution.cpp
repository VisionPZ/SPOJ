#include <algorithm>
#include <cstdio>

const int MOD = 1000000007;
const int MAXV = 50000;

int phi[MAXV + 1];
int phiSum[MAXV + 1];
int primes[MAXV + 1];
bool composite[MAXV + 1];
int primeCount;

void buildPhi(int limit) {
  phi[1] = 1;
  for (int value = 2; value <= limit; value++) {
    if (!composite[value]) {
      primes[primeCount++] = value;
      phi[value] = value - 1;
    }
    for (int index = 0; index < primeCount && primes[index] <= limit / value; index++) {
      int prime = primes[index];
      composite[prime * value] = true;
      if (value % prime == 0) {
        phi[prime * value] = phi[value] * prime;
        break;
      }
      phi[prime * value] = phi[value] * (prime - 1);
    }
  }
  phiSum[0] = 0;
  for (int value = 1; value <= limit; value++) {
    phiSum[value] = phiSum[value - 1] + phi[value];
    if (phiSum[value] >= MOD) phiSum[value] -= MOD;
  }
}

long long prefixSum(int rows, int cols) {
  if (rows <= 0 || cols <= 0) return 0;
  if (rows > cols) std::swap(rows, cols);
  long long total = 0;
  for (int divisor = 1; divisor <= rows;) {
    int rowQuotient = rows / divisor;
    int colQuotient = cols / divisor;
    int last = std::min(rows / rowQuotient, cols / colQuotient);
    long long window = phiSum[last] - phiSum[divisor - 1];
    if (window < 0) window += MOD;
    total = (total + window * rowQuotient % MOD * colQuotient) % MOD;
    divisor = last + 1;
  }
  return total;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  int rows, cols;
  if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
  int limit = std::max(rows, cols);
  if (limit < 1) limit = 1;
  buildPhi(limit);
  while (caseCount-- > 0) {
    int rowLow, colLow, rowHigh, colHigh;
    if (std::scanf("%d %d %d %d", &rowLow, &colLow, &rowHigh, &colHigh) != 4) return 0;
    long long answer = prefixSum(rowHigh, colHigh) - prefixSum(rowLow - 1, colHigh) -
                       prefixSum(rowHigh, colLow - 1) + prefixSum(rowLow - 1, colLow - 1);
    answer %= MOD;
    if (answer < 0) answer += MOD;
    std::printf("%lld\n", answer);
  }
  return 0;
}
