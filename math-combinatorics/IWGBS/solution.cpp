#include <algorithm>
#include <cstdio>
#include <vector>

typedef std::vector<int> Big;

static Big add(const Big &first, const Big &second) {
  Big result;
  int carry = 0;
  const std::size_t length = std::max(first.size(), second.size());
  for (std::size_t index = 0; index < length || carry; index++) {
    int total = carry;
    if (index < first.size()) total += first[index];
    if (index < second.size()) total += second[index];
    result.push_back(total % 1000000000);
    carry = total / 1000000000;
  }
  return result;
}

static void print(const Big &value) {
  std::printf("%d", value.back());
  for (int index = static_cast<int>(value.size()) - 2; index >= 0; index--) {
    std::printf("%09d", value[index]);
  }
  std::printf("\n");
}

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  Big first = {1};
  Big second = {2};
  for (int index = 1; index < n; index++) {
    Big following = add(first, second);
    first = second;
    second = following;
  }
  print(second);
  return 0;
}
