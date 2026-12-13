#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n;
  int caseNumber = 0;
  while (std::scanf("%d", &n) == 1 && n != 0) {
    std::vector<int> values(n);
    for (int index = 0; index < n; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    std::vector<int> order(values);
    std::sort(order.begin(), order.end());
    std::vector<int> rank(n);
    for (int index = 0; index < n; index++) {
      rank[index] = static_cast<int>(
          std::lower_bound(order.begin(), order.end(), values[index]) -
          order.begin());
    }
    const int globalMinimum = order[0];
    std::vector<char> seen(n, 0);
    long long total = 0;
    for (int start = 0; start < n; start++) {
      if (seen[start]) continue;
      int current = start;
      int length = 0;
      long long cycleSum = 0;
      int smallest = values[start];
      while (!seen[current]) {
        seen[current] = 1;
        length++;
        cycleSum += values[current];
        smallest = std::min(smallest, values[current]);
        current = rank[current];
      }
      if (length > 1) {
        long long localCost =
            cycleSum + static_cast<long long>(length - 2) * smallest;
        long long borrowedCost = cycleSum + smallest +
                                 static_cast<long long>(length + 1) *
                                     globalMinimum;
        total += std::min(localCost, borrowedCost);
      }
    }
    caseNumber++;
    std::printf("Case %d: %lld\n\n", caseNumber, total);
  }
  return 0;
}
