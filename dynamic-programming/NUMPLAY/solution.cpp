#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

const std::uint32_t kBase = 1000000000u;

struct Big {
  std::vector<std::uint32_t> limbs;
};

Big add(const Big& left, const Big& right) {
  Big result;
  std::size_t size = left.limbs.size() > right.limbs.size()
                         ? left.limbs.size()
                         : right.limbs.size();
  result.limbs.assign(size, 0);
  std::uint32_t carry = 0;
  for (std::size_t index = 0; index < size; index++) {
    std::uint64_t sum = carry;
    if (index < left.limbs.size()) sum += left.limbs[index];
    if (index < right.limbs.size()) sum += right.limbs[index];
    result.limbs[index] = static_cast<std::uint32_t>(sum % kBase);
    carry = static_cast<std::uint32_t>(sum / kBase);
  }
  if (carry != 0) result.limbs.push_back(carry);
  return result;
}

std::string toText(const Big& value) {
  if (value.limbs.empty()) return "0";
  std::string text = std::to_string(value.limbs.back());
  for (std::size_t index = value.limbs.size() - 1; index > 0; index--) {
    std::string part = std::to_string(value.limbs[index - 1]);
    text.append(9 - part.size(), '0');
    text += part;
  }
  return text;
}

int main() {
  int testCount = 0;
  if (std::scanf("%d", &testCount) != 1) return 0;
  std::vector<int> queries;
  int maximum = 0;
  for (int index = 0; index < testCount; index++) {
    int length = 0;
    if (std::scanf("%d", &length) != 1) return 0;
    queries.push_back(length);
    if (length > maximum) maximum = length;
  }
  std::vector<char> needed(static_cast<std::size_t>(maximum) + 1, 0);
  for (int length : queries) needed[static_cast<std::size_t>(length)] = 1;
  std::vector<std::string> answers(static_cast<std::size_t>(maximum) + 1);
  answers[0] = "0";
  if (maximum >= 1) answers[1] = "4";
  Big ending1;
  ending1.limbs.push_back(1);
  Big ending3 = ending1;
  Big ending5 = ending1;
  Big ending7 = ending1;
  for (int length = 2; length <= maximum; length++) {
    Big next1 = ending3;
    Big next3 = add(ending1, ending7);
    Big next5 = add(ending3, ending7);
    Big next7 = ending5;
    ending1 = next1;
    ending3 = next3;
    ending5 = next5;
    ending7 = next7;
    if (needed[static_cast<std::size_t>(length)]) {
      answers[static_cast<std::size_t>(length)] =
          toText(add(add(ending1, ending3), add(ending5, ending7)));
    }
  }
  for (int length : queries) {
    std::printf("%s\n", answers[static_cast<std::size_t>(length)].c_str());
  }
  return 0;
}
