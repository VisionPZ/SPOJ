#include <cstdint>
#include <cstdio>
#include <vector>

struct BigInt {
  static constexpr std::uint32_t kBase = 1000000000u;
  std::vector<std::uint32_t> limbs{1};

  void multiply(std::uint32_t factor) {
    std::uint64_t carry = 0;
    for (std::uint32_t &limb : limbs) {
      std::uint64_t value = static_cast<std::uint64_t>(limb) * factor + carry;
      limb = static_cast<std::uint32_t>(value % kBase);
      carry = value / kBase;
    }
    while (carry != 0) {
      limbs.push_back(static_cast<std::uint32_t>(carry % kBase));
      carry /= kBase;
    }
  }

  void add(const BigInt &other) {
    if (other.limbs.size() > limbs.size()) {
      limbs.resize(other.limbs.size(), 0);
    }
    std::uint64_t carry = 0;
    for (std::size_t index = 0; index < limbs.size(); index++) {
      std::uint64_t value = carry + limbs[index];
      if (index < other.limbs.size()) {
        value += other.limbs[index];
      }
      limbs[index] = static_cast<std::uint32_t>(value % kBase);
      carry = value / kBase;
    }
    while (carry != 0) {
      limbs.push_back(static_cast<std::uint32_t>(carry % kBase));
      carry /= kBase;
    }
  }

  void print() const {
    std::printf("%u", limbs.back());
    for (std::size_t index = limbs.size() - 1; index-- > 0;) {
      std::printf("%09u", limbs[index]);
    }
    std::printf("\n");
  }
};

int main() {
  char pattern[10005];
  if (std::scanf("%10004s", pattern) != 1) {
    return 0;
  }
  BigInt count;
  BigInt total;
  for (int index = 0; pattern[index] != '\0'; index++) {
    switch (pattern[index]) {
      case 'L':
        total.multiply(2);
        break;
      case 'R':
        total.multiply(2);
        total.add(count);
        break;
      case 'P':
        break;
      default:
        total.multiply(5);
        total.add(count);
        count.multiply(3);
        break;
    }
  }
  total.print();
  return 0;
}
