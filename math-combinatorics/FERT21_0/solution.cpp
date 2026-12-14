#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

static std::string multiplyByFive(const std::string& digits) {
  std::string result;
  result.reserve(digits.size() + 1);
  int carry = 0;
  for (std::size_t index = digits.size(); index-- > 0;) {
    int value = (digits[index] - '0') * 5 + carry;
    result.push_back(static_cast<char>('0' + value % 10));
    carry = value / 10;
  }
  while (carry > 0) {
    result.push_back(static_cast<char>('0' + carry % 10));
    carry /= 10;
  }
  std::reverse(result.begin(), result.end());
  return result;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> values(static_cast<std::size_t>(caseCount));
  int maximum = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &values[static_cast<std::size_t>(index)]) != 1) return 0;
    if (values[static_cast<std::size_t>(index)] > maximum) {
      maximum = values[static_cast<std::size_t>(index)];
    }
  }
  std::vector<std::string> powers;
  powers.push_back("1");
  for (int exponent = 1; exponent < maximum; exponent++) {
    powers.push_back(multiplyByFive(powers.back()));
  }
  std::string output;
  for (int index = 0; index < caseCount; index++) {
    int n = values[static_cast<std::size_t>(index)];
    if (n == 1) {
      output += "1\n";
      continue;
    }
    const std::string& digits = powers[static_cast<std::size_t>(n - 1)];
    int padding = n - 1 - static_cast<int>(digits.size());
    output += "0.";
    output.append(static_cast<std::size_t>(padding), '0');
    output += digits;
    output += '\n';
  }
  if (!output.empty() &&
      std::fwrite(output.data(), 1, output.size(), stdout) != output.size()) {
    return 1;
  }
  return 0;
}
