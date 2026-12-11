#include <algorithm>
#include <cstdio>
#include <string>

std::string strip(const std::string &value) {
  std::size_t index = 0;
  while (index + 1 < value.size() && value[index] == '0') ++index;
  return value.substr(index);
}

std::string subtract(const std::string &left, const std::string &right) {
  std::string result;
  int borrow = 0;
  int i = static_cast<int>(left.size()) - 1;
  int j = static_cast<int>(right.size()) - 1;
  while (i >= 0) {
    int digit = (left[i] - '0') - borrow - (j >= 0 ? right[j] - '0' : 0);
    if (digit < 0) {
      digit += 10;
      borrow = 1;
    } else {
      borrow = 0;
    }
    result.push_back(static_cast<char>('0' + digit));
    --i;
    --j;
  }
  while (result.size() > 1 && result.back() == '0') result.pop_back();
  std::reverse(result.begin(), result.end());
  return result;
}

std::string add(const std::string &left, const std::string &right) {
  std::string result;
  int carry = 0;
  int i = static_cast<int>(left.size()) - 1;
  int j = static_cast<int>(right.size()) - 1;
  while (i >= 0 || j >= 0 || carry != 0) {
    int sum = carry;
    if (i >= 0) sum += left[i] - '0';
    if (j >= 0) sum += right[j] - '0';
    result.push_back(static_cast<char>('0' + sum % 10));
    carry = sum / 10;
    --i;
    --j;
  }
  std::reverse(result.begin(), result.end());
  return result;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char bBuffer[512];
  char cBuffer[512];
  char dBuffer[512];
  for (int index = 0; index < caseCount; ++index) {
    if (std::scanf("%511s %511s %511s", bBuffer, cBuffer, dBuffer) != 3) return 0;
    const std::string b = strip(bBuffer);
    const std::string c = strip(cBuffer);
    const std::string d = strip(dBuffer);
    const std::string answer = add(subtract(c, b), subtract(c, d));
    std::printf("%s\n", answer.c_str());
  }
  return 0;
}
