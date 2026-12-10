#include <cstdio>
#include <cmath>

int main() {
  int testCount;
  scanf("%d", &testCount);

  while (testCount--) {
    int sideCount;
    scanf("%d", &sideCount);

    double harmonicSum = 0.0;
    for (int i = 1; i <= sideCount; ++i) {
      harmonicSum += 1.0 / i;
    }

    double expectedValue = sideCount * harmonicSum;
    expectedValue = expectedValue * 100.0 + 0.5;
    long long truncated = (long long)expectedValue;
    int integerPart = truncated / 100;
    int fractionalPart = truncated % 100;

    printf("%d.%02d\n", integerPart, fractionalPart);
  }

  return 0;
}