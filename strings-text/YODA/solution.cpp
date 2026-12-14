#include <cstddef>
#include <iostream>
#include <string>
#include <vector>

class Big {
 public:
  Big() : limbs_(1, 1) {}

  void multiply(unsigned long long factor) {
    unsigned long long carry = 0;
    for (std::size_t index = 0; index < limbs_.size(); index++) {
      unsigned long long current = limbs_[index] * factor + carry;
      limbs_[index] = static_cast<unsigned int>(current % base);
      carry = current / base;
    }
    while (carry > 0) {
      limbs_.push_back(static_cast<unsigned int>(carry % base));
      carry /= base;
    }
  }

  void divide(unsigned long long divisor) {
    unsigned long long remainder = 0;
    for (std::size_t index = limbs_.size(); index-- > 0;) {
      unsigned long long current = remainder * base + limbs_[index];
      limbs_[index] = static_cast<unsigned int>(current / divisor);
      remainder = current % divisor;
    }
    while (limbs_.size() > 1 && limbs_.back() == 0) limbs_.pop_back();
  }

  std::string value() const {
    std::string text = std::to_string(limbs_.back());
    for (std::size_t index = limbs_.size(); index-- > 1;) {
      std::string part = std::to_string(limbs_[index - 1]);
      text += std::string(9 - part.size(), '0') + part;
    }
    return text;
  }

 private:
  static constexpr unsigned long long base = 1000000000;
  std::vector<unsigned int> limbs_;
};

int main() {
  std::ios::sync_with_stdio(false);
  std::string line;
  while (std::getline(std::cin, line)) {
    long long counts[26] = {0};
    for (char character : line) {
      if (character >= 'a' && character <= 'z') {
        counts[character - 'a']++;
      } else if (character >= 'A' && character <= 'Z') {
        counts[character - 'A']++;
      }
    }
    long long total = 0;
    int odd = 0;
    for (int index = 0; index < 26; index++) {
      total += counts[index];
      if (counts[index] % 2 != 0) odd++;
    }
    if (odd > 1) {
      std::cout << 0 << '\n';
      continue;
    }
    long long remaining = total / 2;
    Big result;
    for (int index = 0; index < 26; index++) {
      long long half = counts[index] / 2;
      if (half == 0) continue;
      long long choose = half < remaining - half ? half : remaining - half;
      for (long long step = 1; step <= choose; step++) {
        result.multiply(static_cast<unsigned long long>(remaining - choose + step));
        result.divide(static_cast<unsigned long long>(step));
      }
      remaining -= half;
    }
    std::cout << result.value() << '\n';
  }
  return 0;
}
