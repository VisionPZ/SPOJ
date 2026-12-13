#include <cstdio>
#include <string>
#include <vector>

using std::string;

static string normalize(const char* text) {
  string value(text);
  size_t index = 0;
  while (index + 1 < value.size() && value[index] == '0') index++;
  return value.substr(index);
}

static int compareBig(const string& first, const string& second) {
  if (first.size() != second.size()) return first.size() < second.size() ? -1 : 1;
  if (first == second) return 0;
  return first < second ? -1 : 1;
}

static string addOne(const string& value) {
  string result = value;
  int carry = 1;
  for (int index = static_cast<int>(result.size()) - 1; index >= 0 && carry != 0;
       index--) {
    int digit = (result[index] - '0') + carry;
    result[index] = static_cast<char>('0' + digit % 10);
    carry = digit / 10;
  }
  if (carry != 0) result.insert(result.begin(), '1');
  return result;
}

static string halfCeil(const string& value) {
  string working = addOne(value);
  string result;
  int carry = 0;
  for (size_t index = 0; index < working.size(); index++) {
    int current = carry * 10 + (working[index] - '0');
    int digit = current / 2;
    carry = current % 2;
    if (!result.empty() || digit != 0) result.push_back(static_cast<char>('0' + digit));
  }
  if (result.empty()) result = "0";
  return result;
}

static string multiplyBig(const string& first, const string& second) {
  if (first == "0" || second == "0") return "0";
  std::vector<int> buffer(first.size() + second.size(), 0);
  for (size_t i = 0; i < first.size(); i++) {
    for (size_t j = 0; j < second.size(); j++) {
      buffer[i + j + 1] += (first[i] - '0') * (second[j] - '0');
    }
  }
  for (int index = static_cast<int>(buffer.size()) - 1; index > 0; index--) {
    buffer[index - 1] += buffer[index] / 10;
    buffer[index] %= 10;
  }
  size_t start = 0;
  while (start + 1 < buffer.size() && buffer[start] == 0) start++;
  string result;
  for (size_t index = start; index < buffer.size(); index++) {
    result.push_back(static_cast<char>('0' + buffer[index]));
  }
  return result;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char firstToken[64];
  char secondToken[64];
  while (caseCount-- > 0) {
    if (std::scanf("%63s %63s", firstToken, secondToken) != 2) return 0;
    string shortSide = normalize(firstToken);
    string longSide = normalize(secondToken);
    if (compareBig(shortSide, longSide) > 0) {
      string temporary = shortSide;
      shortSide = longSide;
      longSide = temporary;
    }
    string byLongSide = multiplyBig(halfCeil(shortSide), longSide);
    string byShortSide = multiplyBig(shortSide, halfCeil(longSide));
    string answer = compareBig(byLongSide, byShortSide) >= 0 ? byLongSide : byShortSide;
    std::printf("%s\n", answer.c_str());
  }
  return 0;
}
