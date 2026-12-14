#include <cmath>
#include <cstdio>
#include <vector>

using U64 = unsigned long long;

static int sieveLimit = 0;
static std::vector<U64> totientPrefix;
static U64 queryN = 0;
static int root = 0;
static std::vector<U64> memo;
static std::vector<unsigned char> ready;

static void buildTotients(int limit) {
  sieveLimit = limit;
  std::vector<U64> values(static_cast<size_t>(limit) + 1);
  for (int value = 0; value <= limit; value++) values[value] = static_cast<U64>(value);
  for (int prime = 2; prime <= limit; prime++) {
    if (values[prime] != static_cast<U64>(prime)) continue;
    for (int multiple = prime; multiple <= limit; multiple += prime) {
      values[multiple] -= values[multiple] / static_cast<U64>(prime);
    }
  }
  values[0] = 0;
  U64 running = 0;
  for (int value = 1; value <= limit; value++) {
    running += values[value];
    values[value] = running;
  }
  totientPrefix.swap(values);
}

static U64 triangular(U64 value) {
  if (value & 1ULL) return value * ((value + 1) / 2);
  return (value / 2) * (value + 1);
}

static int slot(U64 value) {
  if (value <= static_cast<U64>(root)) return static_cast<int>(value);
  return root + static_cast<int>(queryN / value);
}

static U64 totientSum(U64 value) {
  if (value <= static_cast<U64>(sieveLimit)) return totientPrefix[static_cast<size_t>(value)];
  int index = slot(value);
  if (ready[static_cast<size_t>(index)]) return memo[static_cast<size_t>(index)];
  U64 result = triangular(value);
  for (U64 left = 2, right; left <= value; left = right + 1) {
    U64 quotient = value / left;
    right = value / quotient;
    result -= (right - left + 1) * totientSum(quotient);
  }
  ready[static_cast<size_t>(index)] = 1;
  memo[static_cast<size_t>(index)] = result;
  return result;
}

static U64 solve(U64 n) {
  queryN = n;
  int estimate = static_cast<int>(std::sqrt(static_cast<double>(n)));
  while (static_cast<U64>(estimate + 1) * static_cast<U64>(estimate + 1) <= n) estimate++;
  while (estimate > 0 && static_cast<U64>(estimate) * static_cast<U64>(estimate) > n) estimate--;
  root = estimate;
  memo.assign(static_cast<size_t>(2 * root) + 2, 0);
  ready.assign(static_cast<size_t>(2 * root) + 2, 0);
  U64 answer = 0;
  for (U64 left = 1, right; left <= n; left = right + 1) {
    U64 quotient = n / left;
    right = n / quotient;
    U64 count = right - left + 1;
    U64 boundaries = left + right;
    U64 indexSum;
    if (boundaries & 1ULL) indexSum = boundaries * (count / 2);
    else indexSum = (boundaries / 2) * count;
    answer += indexSum * (totientSum(quotient) - 1);
  }
  return answer;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<U64> queries(static_cast<size_t>(caseCount));
  U64 maximum = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%llu", &queries[static_cast<size_t>(index)]) != 1) return 0;
    if (queries[static_cast<size_t>(index)] > maximum) maximum = queries[static_cast<size_t>(index)];
  }
  if (maximum == 0) return 0;
  const U64 sieveCap = 10000000ULL;
  int limit = maximum < sieveCap ? static_cast<int>(maximum) : static_cast<int>(sieveCap);
  if (limit < 1) limit = 1;
  buildTotients(limit);
  for (int index = 0; index < caseCount; index++) {
    std::printf("%llu\n", solve(queries[static_cast<size_t>(index)]));
  }
  return 0;
}
