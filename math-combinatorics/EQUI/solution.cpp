#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  long long n;
  while (std::scanf("%lld", &n) == 1 && n != -1) {
    int count = static_cast<int>(n);
    std::vector<long long> values(count - 1);
    for (int index = 0; index < count - 1; index++) {
      if (std::scanf("%lld", &values[index]) != 1) return 0;
    }
    std::sort(values.begin(), values.end());
    long long total = 0;
    for (long long value : values) total += value;
    int k = (count - 1) / 2;
    int answer = 0;
    long long high = n * values[k] - total;
    if (high > values[k] &&
        !std::binary_search(values.begin(), values.end(), high)) {
      answer++;
    }
    long long low = n * values[k - 1] - total;
    if (low < values[k - 1] &&
        !std::binary_search(values.begin(), values.end(), low)) {
      answer++;
    }
    if (total % (n - 1) == 0) {
      long long middle = total / (n - 1);
      if (middle > values[k - 1] && middle < values[k]) answer++;
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
