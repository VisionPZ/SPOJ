#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <map>
#include <vector>

static const int maxValue = 100000;
static const int maxWidth = 11;
static const int64_t modulus = 1000000001LL;

static std::vector<int> allowedMasks[maxWidth + 1];
static std::map<std::vector<int>, int> shapeIds;
static std::vector<int64_t> shapeCounts;
static std::vector<int64_t> shapeUsage;
static std::vector<std::vector<int>> rowsOfCore(maxValue + 1);

static int64_t powerMod(int64_t base, int64_t exponent) {
  int64_t result = 1;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % modulus;
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}

static int64_t countShape(const std::vector<int>& rows) {
  if (rows.empty()) return 1;
  static std::vector<int64_t> current, following;
  current.assign(1 << rows[0], 0);
  for (int mask : allowedMasks[rows[0]]) current[mask] = 1;
  for (size_t rowIndex = 1; rowIndex < rows.size(); rowIndex++) {
    int width = rows[rowIndex];
    following.assign(1 << width, 0);
    for (int mask : allowedMasks[width]) {
      int64_t total = 0;
      for (int previous : allowedMasks[rows[rowIndex - 1]]) {
        if (previous & mask) continue;
        total += current[previous];
      }
      following[mask] = total % modulus;
    }
    current.swap(following);
  }
  int64_t total = 0;
  for (size_t index = 0; index < current.size(); index++) total += current[index];
  return total % modulus;
}

static int shapeId(const std::vector<int>& rows) {
  std::map<std::vector<int>, int>::iterator found = shapeIds.find(rows);
  if (found != shapeIds.end()) return found->second;
  int id = (int)shapeIds.size();
  shapeIds[rows] = id;
  shapeCounts.push_back(countShape(rows));
  shapeUsage.push_back(0);
  return id;
}

int main() {
  for (int width = 0; width <= maxWidth; width++) {
    for (int mask = 0; mask < (1 << width); mask++) {
      if ((mask & (mask << 1)) == 0) allowedMasks[width].push_back(mask);
    }
  }

  int caseCount = 0;
  if (scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> inputValues;
  for (int index = 0; index < caseCount; index++) {
    int value;
    if (scanf("%d", &value) != 1) break;
    inputValues.push_back(value);
  }
  int maxInput = 0;
  for (int query : inputValues) if (query > maxInput) maxInput = query;

  std::vector<int> sortedQueries(inputValues);
  std::sort(sortedQueries.begin(), sortedQueries.end());
  sortedQueries.erase(std::unique(sortedQueries.begin(), sortedQueries.end()), sortedQueries.end());

  shapeId(std::vector<int>());
  shapeUsage[0] = (int64_t)maxInput - maxInput / 2 - maxInput / 3 + maxInput / 6;
  std::vector<int64_t> answers(maxInput + 1, 0);
  size_t nextQuery = 0;

  for (int number = 1; number <= maxInput; number++) {
    int core = number;
    int row = 0, column = 0;
    while (core % 2 == 0) { core /= 2; row++; }
    while (core % 3 == 0) { core /= 3; column++; }
    std::vector<int>& rows = rowsOfCore[core];
    std::vector<int> before(rows);
    int oldId = shapeId(before);
    while ((int)rows.size() <= row) rows.push_back(0);
    rows[row] = column + 1;
    int newId = shapeId(rows);
    shapeUsage[oldId] -= 1;
    shapeUsage[newId] += 1;
    if (nextQuery < sortedQueries.size() && number == sortedQueries[nextQuery]) {
      int64_t product = 1;
      for (size_t id = 0; id < shapeUsage.size(); id++) {
        if (shapeUsage[id] > 0) {
          product = product * powerMod(shapeCounts[id], shapeUsage[id]) % modulus;
        }
      }
      answers[number] = product;
      nextQuery++;
    }
  }

  for (int query : inputValues) printf("%lld\n", (long long)answers[query]);
  return 0;
}
