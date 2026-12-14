#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

int main() {
  int n = 0;
  if (std::scanf("%d", &n) != 1 || n <= 0) {
    std::printf("0\n");
    return 0;
  }
  std::vector<char> text(static_cast<std::size_t>(n) + 1, '\0');
  if (std::scanf("%s", text.data()) != 1) {
    std::printf("0\n");
    return 0;
  }
  std::vector<unsigned char> flipped(static_cast<std::size_t>(n), 0);
  for (int i = 0; i < n; ++i) {
    unsigned char digit =
        static_cast<unsigned char>(text[static_cast<std::size_t>(i)] - '0');
    flipped[static_cast<std::size_t>(i)] =
        static_cast<unsigned char>(digit ^ (i & 1));
  }
  std::vector<int> radius(static_cast<std::size_t>(n), 0);
  int left = 0;
  int right = -1;
  long long answer = 0;
  for (int center = 0; center < n; ++center) {
    int reach = 0;
    if (center <= right) {
      reach = std::min(radius[static_cast<std::size_t>(left + right - center + 1)],
                       right - center + 1);
    }
    while (center + reach < n && center - reach - 1 >= 0 &&
           flipped[static_cast<std::size_t>(center + reach)] ==
               flipped[static_cast<std::size_t>(center - reach - 1)]) {
      ++reach;
    }
    radius[static_cast<std::size_t>(center)] = reach;
    answer += reach;
    if (center + reach - 1 > right) {
      left = center - reach;
      right = center + reach - 1;
    }
  }
  std::printf("%lld\n", answer);
  return 0;
}
