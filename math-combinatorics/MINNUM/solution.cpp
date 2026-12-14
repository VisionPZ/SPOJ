#include <cstdio>
#include <cstring>

int main() {
  char token[256];
  char digits[256];
  char quotient[264];
  while (std::scanf("%255s", token) == 1) {
    if (std::strchr(token, '-') != nullptr) break;
    int length = 0;
    for (int index = 0; token[index] != '\0'; index++) {
      if (token[index] >= '0' && token[index] <= '9') digits[length++] = token[index];
    }
    if (length == 0) continue;
    int first = 0;
    while (first + 1 < length && digits[first] == '0') first++;
    int remainder = 0;
    int written = 0;
    for (int index = first; index < length; index++) {
      int current = remainder * 10 + (digits[index] - '0');
      int digit = current / 9;
      remainder = current % 9;
      if (written > 0 || digit > 0) quotient[written++] = static_cast<char>('0' + digit);
    }
    if (remainder > 0) {
      int position = written - 1;
      while (position >= 0 && quotient[position] == '9') {
        quotient[position] = '0';
        position--;
      }
      if (position >= 0) {
        quotient[position] = static_cast<char>(quotient[position] + 1);
      } else {
        std::memmove(quotient + 1, quotient, static_cast<size_t>(written));
        quotient[0] = '1';
        written++;
      }
    }
    if (written == 0) quotient[written++] = '0';
    quotient[written] = '\0';
    std::printf("%s\n", quotient);
  }
  return 0;
}
