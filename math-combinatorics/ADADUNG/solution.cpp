#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

class Input {
 public:
  bool read(std::uint32_t &value) {
    int character = next();
    while (character >= 0 && (character < '0' || character > '9')) character = next();
    if (character < 0) return false;
    std::uint32_t result = 0;
    while (character >= '0' && character <= '9') {
      result = result * 10 + static_cast<std::uint32_t>(character - '0');
      character = next();
    }
    value = result;
    return true;
  }

 private:
  int next() {
    if (position == length && !refill()) return -1;
    return static_cast<unsigned char>(buffer[position++]);
  }

  bool refill() {
    length = std::fread(buffer, 1, sizeof(buffer), stdin);
    position = 0;
    return length > 0;
  }

  char buffer[1 << 16];
  std::size_t position = 0;
  std::size_t length = 0;
};

}

int main() {
  static const std::uint32_t kMod = 1000000007u;
  Input input;
  std::uint32_t caseCountValue;
  if (!input.read(caseCountValue)) return 0;
  int caseCount = static_cast<int>(caseCountValue);
  std::vector<std::uint32_t> values(static_cast<std::size_t>(caseCount));
  std::uint32_t largest = 0;
  for (int index = 0; index < caseCount; index++) {
    if (!input.read(values[index])) return 0;
    if (values[index] > largest) largest = values[index];
  }
  std::vector<std::uint32_t> derangement(static_cast<std::size_t>(largest) + 1);
  derangement[0] = 1;
  if (largest >= 1) derangement[1] = 0;
  for (std::uint32_t n = 2; n <= largest; n++) {
    std::uint64_t sum = static_cast<std::uint64_t>(derangement[n - 1]) + derangement[n - 2];
    derangement[n] = static_cast<std::uint32_t>(sum * (n - 1) % kMod);
  }
  char output[1 << 16];
  std::size_t outputLength = 0;
  for (int index = 0; index < caseCount; index++) {
    std::uint32_t value = derangement[values[index]];
    char digits[10];
    int digitCount = 0;
    do {
      digits[digitCount++] = static_cast<char>('0' + value % 10);
      value /= 10;
    } while (value != 0);
    if (outputLength + 11 > sizeof(output)) {
      std::fwrite(output, 1, outputLength, stdout);
      outputLength = 0;
    }
    while (digitCount > 0) output[outputLength++] = digits[--digitCount];
    output[outputLength++] = '\n';
  }
  std::fwrite(output, 1, outputLength, stdout);
  return 0;
}
