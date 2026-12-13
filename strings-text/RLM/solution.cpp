#include <cstdio>
#include <iostream>
#include <string>

static long long decodeRunLength(const std::string &encoded) {
  long long value = 0;
  for (std::size_t index = 0; index + 1 < encoded.size(); index += 2) {
    int repeat = encoded[index] - '0';
    int digit = encoded[index + 1] - '0';
    for (int step = 0; step < repeat; step++) {
      value = value * 10 + digit;
    }
  }
  return value;
}

static std::string encodeRunLength(long long value) {
  char digits[32];
  int length = std::snprintf(digits, sizeof(digits), "%lld", value);
  if (length <= 0 || length >= static_cast<int>(sizeof(digits))) {
    return std::string();
  }
  std::string encoded;
  int start = 0;
  while (start < length) {
    int end = start + 1;
    while (end < length && digits[end] == digits[start]) {
      end++;
    }
    int run = end - start;
    while (run > 0) {
      int chunk = run > 9 ? 9 : run;
      encoded += static_cast<char>('0' + chunk);
      encoded += digits[start];
      run -= chunk;
    }
    start = end;
  }
  return encoded;
}

int main() {
  std::string line;
  while (std::getline(std::cin, line)) {
    char first[256];
    char second[256];
    char operation = 0;
    if (std::sscanf(line.c_str(), " %255[0-9] %c %255[0-9]", first, &operation,
                    second) != 3) {
      continue;
    }
    long long left = decodeRunLength(first);
    long long right = decodeRunLength(second);
    long long result = 0;
    if (operation == '+') {
      result = left + right;
    } else if (operation == '-') {
      result = left - right;
    } else if (operation == '*') {
      result = left * right;
    } else {
      result = left / right;
    }
    std::printf("%s %c %s = %s\n", first, operation, second,
                encodeRunLength(result).c_str());
  }
  return 0;
}
