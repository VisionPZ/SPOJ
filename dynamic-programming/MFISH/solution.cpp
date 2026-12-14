#include <algorithm>
#include <cstdio>
#include <iterator>
#include <map>
#include <utility>
#include <vector>

namespace {

const long long kNegative = -(1LL << 60);

}

int main() {
  int fieldCount;
  if (std::scanf("%d", &fieldCount) != 1) return 0;
  std::vector<long long> prefix(fieldCount + 1, 0);
  for (int index = 1; index <= fieldCount; index++) {
    long long fish;
    if (std::scanf("%lld", &fish) != 1) return 0;
    prefix[index] = prefix[index - 1] + fish;
  }
  int shipCount;
  if (std::scanf("%d", &shipCount) != 1) return 0;
  std::vector<std::pair<int, int>> ships;
  ships.reserve(shipCount);
  for (int index = 0; index < shipCount; index++) {
    int anchor;
    int length;
    if (std::scanf("%d %d", &anchor, &length) != 2) return 0;
    ships.emplace_back(anchor, length);
  }
  std::sort(ships.begin(), ships.end());

  std::map<int, long long> state;
  state[0] = 0;
  state[fieldCount + 1] = 0;

  auto split = [&state](int position) {
    auto it = state.lower_bound(position);
    if (it == state.end() || it->first != position) {
      long long value = std::prev(it)->second;
      it = state.emplace_hint(it, position, value);
    }
    return it;
  };
  auto query = [&state](int position) {
    return std::prev(state.upper_bound(position))->second;
  };
  auto assign = [&split, &state](int from, int to, long long value) {
    if (from > to) return;
    auto first = split(from);
    auto last = split(to + 1);
    state.erase(first, last);
    state.emplace_hint(last, from, value);
  };

  for (const auto& ship : ships) {
    int anchor = ship.first;
    int length = ship.second;
    int firstEnd = std::max(anchor, length);
    int lastEnd = std::min(fieldCount, anchor + length - 1);
    long long best = kNegative;
    for (int end = firstEnd; end <= lastEnd; end++) {
      long long previous = query(end - length);
      if (previous > kNegative / 2) {
        long long window = prefix[end] - prefix[end - length];
        best = std::max(best, previous + window);
      }
      assign(end, end, best);
    }
    assign(0, firstEnd - 1, kNegative);
    assign(lastEnd + 1, fieldCount, best);
  }
  std::printf("%lld\n", query(fieldCount));
  return 0;
}
