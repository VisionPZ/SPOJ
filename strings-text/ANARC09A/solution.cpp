#include <cstdio>
#include <cstring>

int main() {
  char line[4096];
  int caseNumber = 0;
  while (std::fgets(line, sizeof(line), stdin)) {
    int length = static_cast<int>(std::strlen(line));
    while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r')) {
      line[--length] = 0;
    }
    if (length == 0) continue;
    if (line[0] == '-') break;
    int open = 0;
    int changes = 0;
    for (int position = 0; position < length; position++) {
      if (line[position] == '{') {
        open++;
      } else if (open > 0) {
        open--;
      } else {
        changes++;
        open++;
      }
    }
    changes += (open + 1) / 2;
    std::printf("%d. %d\n", ++caseNumber, changes);
  }
  return 0;
}
