#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr uint32_t LimbBase = 1000000000;
constexpr uint32_t AnswerModulus = 1000000;
constexpr int MaxBuildings = 1000;

struct BigNumber {
  std::vector<uint32_t> limbs{1};

  void multiply(uint32_t factor) {
    uint64_t carry = 0;
    for (uint32_t &limb : limbs) {
      uint64_t current = static_cast<uint64_t>(limb) * factor + carry;
      limb = static_cast<uint32_t>(current % LimbBase);
      carry = current / LimbBase;
    }
    while (carry != 0) {
      limbs.push_back(static_cast<uint32_t>(carry % LimbBase));
      carry /= LimbBase;
    }
  }

  uint32_t divide(uint32_t divisor) {
    uint64_t remainder = 0;
    for (std::size_t index = limbs.size(); index-- > 0;) {
      uint64_t current = remainder * LimbBase + limbs[index];
      limbs[index] = static_cast<uint32_t>(current / divisor);
      remainder = current % divisor;
    }
    while (limbs.size() > 1 && limbs.back() == 0) {
      limbs.pop_back();
    }
    return static_cast<uint32_t>(remainder);
  }

  uint32_t remainder() const { return limbs.front() % AnswerModulus; }
};

}

int main() {
  std::vector<int> answers(MaxBuildings + 1);
  answers[0] = 1;
  BigNumber catalan;
  for (int length = 0; length < MaxBuildings; length++) {
    catalan.multiply(static_cast<uint32_t>(4 * length + 2));
    if (catalan.divide(static_cast<uint32_t>(length + 2)) != 0) return 1;
    answers[length + 1] = static_cast<int>(catalan.remainder());
  }
  int buildings;
  while (std::scanf("%d", &buildings) == 1 && buildings != 0) {
    std::printf("%d\n", answers[buildings]);
  }
  return 0;
}
