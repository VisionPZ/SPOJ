#include <cstdio>

int main() {
  long long tenCount = 0;
  long long fiveCount = 0;
  while (std::scanf("%lld %lld", &tenCount, &fiveCount) == 2) {
    if (tenCount == 0 && fiveCount == 0) break;
    if (tenCount > fiveCount) {
      std::printf("%.6f\n", 0.0);
    } else {
      double change = static_cast<double>(fiveCount - tenCount + 1);
      double total = static_cast<double>(fiveCount + 1);
      std::printf("%.6f\n", change / total);
    }
  }
  return 0;
}
