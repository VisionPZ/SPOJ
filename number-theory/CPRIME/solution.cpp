#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
  std::vector<int> queries;
  int value;
  while (std::scanf("%d", &value) == 1 && value != 0) {
    queries.push_back(value);
  }
  if (queries.empty()) {
    return 0;
  }
  const int limit = *std::max_element(queries.begin(), queries.end());
  const int oddCount = (limit + 1) / 2;
  std::vector<std::uint64_t> composite((oddCount + 63) / 64, 0);
  const auto isComposite = [&composite](int index) {
    return (composite[index >> 6] >> (index & 63)) & 1ULL;
  };
  const auto mark = [&composite](int index) {
    composite[index >> 6] |= 1ULL << (index & 63);
  };
  for (int prime = 3; prime * prime <= limit; prime += 2) {
    if (isComposite(prime / 2)) {
      continue;
    }
    for (long long multiple = 1LL * prime * prime; multiple <= limit;
         multiple += 2LL * prime) {
      mark(static_cast<int>(multiple / 2));
    }
  }
  std::vector<int> order(queries.size());
  for (int index = 0; index < static_cast<int>(order.size()); index++) {
    order[index] = index;
  }
  std::sort(order.begin(), order.end(), [&queries](int first, int second) {
    return queries[first] < queries[second];
  });
  std::vector<int> primesAt(queries.size(), 0);
  int oddPrimes = 0;
  int scanned = 0;
  for (int position : order) {
    while (2 * scanned + 1 <= queries[position]) {
      if (scanned >= 1 && !isComposite(scanned)) {
        oddPrimes++;
      }
      scanned++;
    }
    primesAt[position] = oddPrimes + 1;
  }
  for (int index = 0; index < static_cast<int>(queries.size()); index++) {
    const double estimate =
        queries[index] / std::log(static_cast<double>(queries[index]));
    const double error =
        std::fabs(primesAt[index] - estimate) / primesAt[index] * 100.0;
    std::printf("%.1f\n", error);
  }
  return 0;
}
