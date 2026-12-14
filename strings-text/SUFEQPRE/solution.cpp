#include <cstdio>
#include <vector>

int main() {
  std::vector<char> input;
  input.reserve(64u << 20);
  char block[1 << 16];
  size_t got;
  while ((got = std::fread(block, 1, sizeof block, stdin)) > 0) {
    input.insert(input.end(), block, block + got);
  }
  size_t size = input.size();
  size_t pos = 0;
  while (pos < size && (input[pos] < '0' || input[pos] > '9')) pos++;
  long caseCount = 0;
  while (pos < size && input[pos] >= '0' && input[pos] <= '9') {
    caseCount = caseCount * 10 + (input[pos] - '0');
    pos++;
  }
  std::vector<int> prefix;
  for (long caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    while (pos < size && (input[pos] < 'a' || input[pos] > 'z')) pos++;
    size_t start = pos;
    while (pos < size && input[pos] >= 'a' && input[pos] <= 'z') pos++;
    size_t length = pos - start;
    const char* text = input.data() + start;
    prefix.assign(length, 0);
    for (size_t index = 1; index < length; index++) {
      int matched = prefix[index - 1];
      while (matched > 0 && text[index] != text[matched]) matched = prefix[matched - 1];
      if (text[index] == text[matched]) matched++;
      prefix[index] = matched;
    }
    long borders = 0;
    for (int borderLength = prefix[length - 1]; borderLength > 0;
         borderLength = prefix[borderLength - 1]) {
      borders++;
    }
    std::printf("Case %ld: %ld\n", caseIndex, borders);
  }
  return 0;
}
