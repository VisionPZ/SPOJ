#include <cctype>
#include <cstdio>
#include <cstring>

int main() {
  char line[1400];
  while (std::fgets(line, sizeof(line), stdin)) {
    int length = static_cast<int>(std::strlen(line));
    while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r')) {
      line[--length] = 0;
    }
    while (length > 0 && line[length - 1] == ' ') length--;
    if (length == 0) continue;
    int start = 0;
    while (start < length && line[start] == ' ') start++;
    if (start == length) continue;
    if (line[start] == '*' && start == length - 1) break;
    bool tautogram = true;
    bool firstWord = true;
    char target = 0;
    int position = 0;
    while (position < length) {
      while (position < length && line[position] == ' ') position++;
      if (position == length) break;
      const char letter = static_cast<char>(std::tolower(static_cast<unsigned char>(line[position])));
      if (firstWord) {
        target = letter;
        firstWord = false;
      } else if (letter != target) {
        tautogram = false;
        break;
      }
      while (position < length && line[position] != ' ') position++;
    }
    std::printf("%c\n", tautogram ? 'Y' : 'N');
  }
  return 0;
}
