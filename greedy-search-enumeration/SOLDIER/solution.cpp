#include <algorithm>
#include <climits>
#include <cstdio>
#include <vector>

int main() {
  int itemCount = 0;
  int budget = 0;
  if (std::scanf("%d %d", &itemCount, &budget) != 2) {
    std::printf("0\n");
    return 0;
  }
  std::vector<int> types;
  std::vector<int> prices;
  std::vector<int> qualities;
  for (int index = 0; index < itemCount; index++) {
    int type = 0;
    int price = 0;
    int quality = 0;
    if (std::scanf("%d %d %d", &type, &price, &quality) != 3) break;
    if (type < 1 || type > 6) continue;
    types.push_back(type);
    prices.push_back(price);
    qualities.push_back(quality);
  }
  std::vector<int> candidates;
  for (int quality : qualities) {
    if (quality > 0) candidates.push_back(quality);
  }
  std::sort(candidates.begin(), candidates.end());
  candidates.erase(std::unique(candidates.begin(), candidates.end()), candidates.end());
  int best = 0;
  int low = 0;
  int high = static_cast<int>(candidates.size()) - 1;
  while (low <= high) {
    int middle = low + (high - low) / 2;
    int threshold = candidates[middle];
    long long cheapest[7];
    for (int type = 1; type <= 6; type++) cheapest[type] = LLONG_MAX;
    for (int index = 0; index < static_cast<int>(qualities.size()); index++) {
      if (qualities[index] < threshold) continue;
      int type = types[index];
      if (prices[index] < cheapest[type]) cheapest[type] = prices[index];
    }
    long long total = 0;
    bool complete = true;
    for (int type = 1; type <= 6; type++) {
      if (cheapest[type] == LLONG_MAX) {
        complete = false;
        break;
      }
      total += cheapest[type];
    }
    if (complete && total <= budget) {
      best = threshold;
      low = middle + 1;
    } else {
      high = middle - 1;
    }
  }
  std::printf("%d\n", best);
  return 0;
}
