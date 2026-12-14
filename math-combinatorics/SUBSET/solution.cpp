#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  long long value[20];
  for (int index = 0; index < n; index++) {
    if (std::scanf("%lld", &value[index]) != 1) return 0;
  }
  const int firstHalf = n / 2;
  const int secondHalf = n - firstHalf;
  std::vector<std::pair<long long, int>> left;
  std::vector<std::pair<long long, int>> right;
  left.reserve(59049);
  right.reserve(59049);
  for (int side = 0; side < 2; side++) {
    const int begin = side == 0 ? 0 : firstHalf;
    const int size = side == 0 ? firstHalf : secondHalf;
    std::vector<std::pair<long long, int>> &entries = side == 0 ? left : right;
    int codeCount = 1;
    for (int index = 0; index < size; index++) codeCount *= 3;
    for (int code = 0; code < codeCount; code++) {
      int rest = code;
      long long difference = 0;
      int mask = 0;
      for (int index = 0; index < size; index++) {
        const int digit = rest % 3;
        rest /= 3;
        if (digit == 0) continue;
        mask |= 1 << index;
        difference += digit == 1 ? value[begin + index] : -value[begin + index];
      }
      entries.push_back(std::make_pair(difference, mask));
    }
    std::sort(entries.begin(), entries.end());
    entries.erase(std::unique(entries.begin(), entries.end()), entries.end());
  }
  std::vector<unsigned char> seen(static_cast<std::size_t>(1) << n, 0);
  for (std::size_t position = 0; position < left.size();) {
    std::size_t end = position;
    while (end < left.size() && left[end].first == left[position].first) end++;
    const long long wanted = -left[position].first;
    const std::vector<std::pair<long long, int>>::iterator begin =
        std::lower_bound(right.begin(), right.end(), std::make_pair(wanted, -1));
    const std::vector<std::pair<long long, int>>::iterator finish =
        std::upper_bound(begin, right.end(), std::make_pair(wanted, 1 << 20));
    for (std::size_t index = position; index < end; index++) {
      for (std::vector<std::pair<long long, int>>::const_iterator entry = begin;
           entry != finish; ++entry) {
        seen[static_cast<std::size_t>(left[index].second) |
             (static_cast<std::size_t>(entry->second) << firstHalf)] = 1;
      }
    }
    position = end;
  }
  long long answer = 0;
  for (std::size_t mask = 1; mask < seen.size(); mask++) {
    answer += seen[mask];
  }
  std::printf("%lld\n", answer);
  return 0;
}
