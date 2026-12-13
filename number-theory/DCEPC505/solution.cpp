#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> queries(caseCount);
  int maxK = 0;
  for (int i = 0; i < caseCount; i++) {
    if (std::scanf("%d", &queries[i]) != 1) return 0;
    if (queries[i] > maxK) maxK = queries[i];
  }
  std::vector<int> answers;
  if (maxK > 0) {
    answers.reserve(maxK);
    long long start = 6LL * maxK;
    int limit = start < 1000 ? 1000 : (start > 100000000LL ? 100000000 : static_cast<int>(start));
    while (static_cast<int>(answers.size()) < maxK) {
      std::vector<unsigned char> omega(limit + 1, 0);
      for (int p = 2; p <= limit; p++) {
        if (omega[p] != 0) continue;
        for (int m = p; m <= limit; m += p) {
          if (omega[m] != 255) omega[m]++;
        }
        long long square = 1LL * p * p;
        for (long long m = square; m <= limit; m += square) {
          omega[static_cast<size_t>(m)] = 255;
        }
      }
      answers.clear();
      for (int n = 2; n <= limit && static_cast<int>(answers.size()) < maxK; n++) {
        if (omega[n] == 2) answers.push_back(n);
      }
      if (static_cast<int>(answers.size()) < maxK) limit *= 2;
    }
  }
  for (int i = 0; i < caseCount; i++) {
    std::printf("%d\n", answers[queries[i] - 1]);
  }
  return 0;
}
