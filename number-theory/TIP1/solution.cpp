#include <algorithm>
#include <cstdio>
#include <vector>

typedef unsigned long long Wide;

static bool isPermutation(unsigned first, unsigned second) {
  int counts[10] = {0};
  while (first) {
    counts[first % 10]++;
    first /= 10;
  }
  while (second) {
    counts[second % 10]--;
    second /= 10;
  }
  for (int digit = 0; digit < 10; digit++) {
    if (counts[digit] != 0) return false;
  }
  return true;
}

static void buildTotients(unsigned limit, std::vector<unsigned> &phi) {
  phi.assign(limit, 0);
  std::vector<unsigned> primes;
  std::vector<char> composite(limit, 0);
  if (limit > 1) phi[1] = 1;
  for (unsigned value = 2; value < limit; value++) {
    if (!composite[value]) {
      primes.push_back(value);
      phi[value] = value - 1;
    }
    for (unsigned prime : primes) {
      const Wide next = static_cast<Wide>(value) * prime;
      if (next >= limit) break;
      composite[static_cast<size_t>(next)] = 1;
      if (value % prime == 0) {
        phi[static_cast<size_t>(next)] = phi[value] * prime;
        break;
      }
      phi[static_cast<size_t>(next)] = phi[value] * (prime - 1);
    }
  }
}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  std::vector<unsigned> queries(testCount, 0);
  unsigned maxQuery = 0;
  for (int index = 0; index < testCount; index++) {
    if (std::scanf("%u", &queries[index]) != 1) return 0;
    if (queries[index] > maxQuery) maxQuery = queries[index];
  }
  std::vector<unsigned> phi;
  if (maxQuery > 2) buildTotients(maxQuery, phi);
  std::vector<unsigned> order(testCount);
  for (int index = 0; index < testCount; index++) order[index] = index;
  std::sort(order.begin(), order.end(), [&queries](unsigned first, unsigned second) {
    if (queries[first] != queries[second]) return queries[first] < queries[second];
    return first < second;
  });
  std::vector<unsigned> answer(testCount, 0);
  unsigned bestValue = 0;
  unsigned bestPhi = 0;
  size_t next = 0;
  for (unsigned value = 2; value < maxQuery; value++) {
    while (next < order.size() && queries[order[next]] <= value) {
      answer[order[next]] = bestValue;
      next++;
    }
    if (value % 9 != phi[value] % 9) continue;
    if (!isPermutation(value, phi[value])) continue;
    if (bestValue == 0 ||
        static_cast<Wide>(value) * bestPhi <= static_cast<Wide>(bestValue) * phi[value]) {
      bestValue = value;
      bestPhi = phi[value];
    }
  }
  while (next < order.size()) {
    answer[order[next]] = bestValue;
    next++;
  }
  for (int index = 0; index < testCount; index++) {
    if (answer[index] == 0) {
      std::printf("No solution.\n");
    } else {
      std::printf("%u\n", answer[index]);
    }
  }
  return 0;
}
