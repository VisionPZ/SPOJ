#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long capacity = 0;
    int length = 0;
    if (std::scanf("%lld %d", &capacity, &length) != 2) return 0;
    if (length < 0) length = 0;
    std::vector<long long> weights(static_cast<std::size_t>(length));
    std::vector<long long> values(static_cast<std::size_t>(length));
    for (int i = 0; i < length; i++) {
      if (std::scanf("%lld", &weights[static_cast<std::size_t>(i)]) != 1) return 0;
    }
    for (int i = 0; i < length; i++) {
      if (std::scanf("%lld", &values[static_cast<std::size_t>(i)]) != 1) return 0;
    }
    if (capacity < 0) capacity = 0;
    std::vector<std::pair<long long, long long>> items;
    for (int i = 0; i < length; i++) {
      long long weight = weights[static_cast<std::size_t>(i)];
      long long value = values[static_cast<std::size_t>(i)];
      if (weight <= 0 || weight > capacity) continue;
      items.push_back(std::make_pair(weight, value));
    }
    std::sort(items.begin(), items.end());
    std::vector<std::pair<long long, long long>> unique;
    for (std::size_t i = 0; i < items.size(); i++) {
      if (!unique.empty() && unique.back().first == items[i].first) {
        if (items[i].second > unique.back().second) unique.back().second = items[i].second;
      } else {
        unique.push_back(items[i]);
      }
    }
    std::vector<std::pair<long long, long long>> front;
    long long bestValue = -1;
    for (std::size_t i = 0; i < unique.size(); i++) {
      if (unique[i].second > bestValue) {
        front.push_back(unique[i]);
        bestValue = unique[i].second;
      }
    }
    if (front.empty()) {
      std::printf("0\n");
      continue;
    }
    long long maxWeight = front.back().first;
    long long ratioWeight = front[0].first;
    long long ratioValue = front[0].second;
    for (std::size_t i = 1; i < front.size(); i++) {
      long long weight = front[i].first;
      long long value = front[i].second;
      long long left = value * ratioWeight;
      long long right = ratioValue * weight;
      if (left > right || (left == right && weight < ratioWeight)) {
        ratioWeight = weight;
        ratioValue = value;
      }
    }
    long long bound = ratioWeight + (ratioWeight - 1) * maxWeight;
    long long limit = capacity;
    if (capacity >= bound) {
      long long extra = bound + ratioWeight - 1;
      if (extra < limit) limit = extra;
    }
    std::vector<long long> dp(static_cast<std::size_t>(limit) + 1, 0);
    for (std::size_t i = 0; i < front.size(); i++) {
      long long weight = front[i].first;
      long long value = front[i].second;
      for (long long c = weight; c <= limit; c++) {
        long long candidate = dp[static_cast<std::size_t>(c - weight)] + value;
        if (candidate > dp[static_cast<std::size_t>(c)]) {
          dp[static_cast<std::size_t>(c)] = candidate;
        }
      }
    }
    long long answer;
    if (capacity >= bound) {
      long long index = bound + (capacity - bound) % ratioWeight;
      answer = dp[static_cast<std::size_t>(index)] +
               ((capacity - index) / ratioWeight) * ratioValue;
    } else {
      answer = dp[static_cast<std::size_t>(capacity)];
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
