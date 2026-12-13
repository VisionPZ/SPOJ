#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  const int limit = 1000000;
  std::vector<int> answer(limit + 1, 0);
  int a = 2;
  long double logFactorial = 0.0L;
  long double compensation = 0.0L;
  for (long long n = 1; a <= limit; n++) {
    long double term = std::log((long double)n) - compensation;
    long double updated = logFactorial + term;
    compensation = (updated - logFactorial) - term;
    logFactorial = updated;
    while (a <= limit && logFactorial > (long double)n * std::log((long double)a)) {
      answer[a] = (int)n;
      a++;
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::string output;
  output.reserve((size_t)caseCount * 8);
  while (caseCount-- > 0) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    output += std::to_string(answer[value]);
    output += '\n';
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
