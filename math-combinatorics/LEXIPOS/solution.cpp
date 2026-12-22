#include <algorithm>
#include <cctype>
#include <iostream>
#include <string>

using namespace std;

static string normalizeNumber(const string &text) {
  size_t firstSignificant = 0;
  while (firstSignificant + 1 < text.size() && text[firstSignificant] == '0') {
    ++firstSignificant;
  }
  return text.substr(firstSignificant);
}

static string addDecimal(const string &left, const string &right) {
  string result;
  int leftIndex = static_cast<int>(left.size()) - 1;
  int rightIndex = static_cast<int>(right.size()) - 1;
  int carry = 0;
  while (leftIndex >= 0 || rightIndex >= 0 || carry > 0) {
    int digitSum = carry;
    if (leftIndex >= 0) {
      digitSum += left[leftIndex] - '0';
      --leftIndex;
    }
    if (rightIndex >= 0) {
      digitSum += right[rightIndex] - '0';
      --rightIndex;
    }
    result.push_back(static_cast<char>('0' + digitSum % 10));
    carry = digitSum / 10;
  }
  reverse(result.begin(), result.end());
  size_t firstNonZero = 0;
  while (firstNonZero + 1 < result.size() && result[firstNonZero] == '0') {
    ++firstNonZero;
  }
  return result.substr(firstNonZero);
}

static string repunit(int length) {
  if (length <= 0) {
    return "0";
  }
  return string(length, '1');
}

static void addRepeatedRepunit(string &total, int length, int times) {
  if (length <= 0 || times <= 0) {
    return;
  }
  string term(length, static_cast<char>('0' + times));
  total = addDecimal(total, term);
}

static string lexicographicPosition(const string &upper, const string &value) {
  int upperLength = static_cast<int>(upper.size());
  int valueLength = static_cast<int>(value.size());
  string total = "0";
  int baseCompare = 0;
  for (int level = 1; level <= valueLength; ++level) {
    int digit = value[level - 1] - '0';
    int lowestDigit = (level == 1) ? 1 : 0;
    int siblingCount = digit - lowestDigit;
    if (siblingCount > 0) {
      if (baseCompare < 0) {
        addRepeatedRepunit(total, upperLength - level + 1, siblingCount);
      } else if (baseCompare > 0) {
        addRepeatedRepunit(total, upperLength - level, siblingCount);
      } else {
        int upperDigit = upper[level - 1] - '0';
        int lessCount = min(digit, upperDigit) - lowestDigit;
        if (lessCount < 0) {
          lessCount = 0;
        }
        int equalCount = (upperDigit >= lowestDigit && upperDigit < digit) ? 1 : 0;
        int greaterLow = max(lowestDigit, upperDigit + 1);
        int greaterCount = digit - greaterLow;
        if (greaterCount < 0) {
          greaterCount = 0;
        }
        addRepeatedRepunit(total, upperLength - level + 1, lessCount);
        if (equalCount) {
          int suffixLength = upperLength - level;
          string term = repunit(suffixLength);
          if (suffixLength > 0) {
            term = addDecimal(term, normalizeNumber(upper.substr(upperLength - suffixLength)));
          }
          term = addDecimal(term, "1");
          total = addDecimal(total, term);
        }
        addRepeatedRepunit(total, upperLength - level, greaterCount);
      }
    }
    if (baseCompare == 0) {
      if (value[level - 1] < upper[level - 1]) {
        baseCompare = -1;
      } else if (value[level - 1] > upper[level - 1]) {
        baseCompare = 1;
      }
    }
  }
  total = addDecimal(total, to_string(valueLength));
  return total;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  string inputData;
  char inputChar;
  while (cin.get(inputChar)) {
    inputData.push_back(inputChar);
  }
  size_t scanPos = 0;
  auto nextToken = [&]() -> string {
    while (scanPos < inputData.size() &&
           !isdigit(static_cast<unsigned char>(inputData[scanPos]))) {
      ++scanPos;
    }
    string token;
    while (scanPos < inputData.size() &&
           isdigit(static_cast<unsigned char>(inputData[scanPos]))) {
      token.push_back(inputData[scanPos]);
      ++scanPos;
    }
    return token;
  };
  string caseToken = nextToken();
  if (caseToken.empty()) {
    return 0;
  }
  int caseCount = stoi(caseToken);
  string outputBuffer;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    string upper = normalizeNumber(nextToken());
    string value = normalizeNumber(nextToken());
    outputBuffer += lexicographicPosition(upper, value);
    outputBuffer.push_back('\n');
  }
  cout << outputBuffer;
  return 0;
}
