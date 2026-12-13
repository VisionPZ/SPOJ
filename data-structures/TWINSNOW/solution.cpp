#include <algorithm>
#include <array>
#include <cstdio>
#include <vector>

int main() {
  int snowflakeCount;
  while (std::scanf("%d", &snowflakeCount) == 1) {
    if (snowflakeCount <= 0) break;
    std::vector<std::array<int, 6>> keys;
    keys.reserve(static_cast<std::size_t>(snowflakeCount));
    for (int index = 0; index < snowflakeCount; index++) {
      std::array<int, 6> arms{};
      for (int arm = 0; arm < 6; arm++) {
        if (std::scanf("%d", &arms[arm]) != 1) return 0;
      }
      std::array<int, 6> best = arms;
      for (int direction = 0; direction < 2; direction++) {
        std::array<int, 6> sequence = arms;
        if (direction == 1) std::reverse(sequence.begin(), sequence.end());
        for (int shift = 0; shift < 6; shift++) {
          std::array<int, 6> rotated{};
          for (int arm = 0; arm < 6; arm++) {
            rotated[arm] = sequence[(arm + shift) % 6];
          }
          if (rotated < best) best = rotated;
        }
      }
      keys.push_back(best);
    }
    std::sort(keys.begin(), keys.end());
    bool twin = false;
    for (std::size_t index = 1; index < keys.size() && !twin; index++) {
      if (keys[index] == keys[index - 1]) twin = true;
    }
    std::printf(twin ? "Twin snowflakes found.\n" : "No two snowflakes are alike.\n");
  }
  return 0;
}
