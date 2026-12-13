#include <cstdio>
#include <string>
#include <vector>

int main() {
  int patternRows = 0;
  int patternCols = 0;
  if (std::scanf("%d %d", &patternRows, &patternCols) != 2) return 0;
  char buffer[2005];
  std::vector<std::string> pattern(static_cast<std::size_t>(patternRows));
  for (int row = 0; row < patternRows; row++) {
    if (std::scanf("%2004s", buffer) != 1) return 0;
    pattern[static_cast<std::size_t>(row)] = buffer;
  }
  int textRows = 0;
  int textCols = 0;
  if (std::scanf("%d %d", &textRows, &textCols) != 2) return 0;
  std::vector<std::string> text(static_cast<std::size_t>(textRows));
  for (int row = 0; row < textRows; row++) {
    if (std::scanf("%2004s", buffer) != 1) return 0;
    text[static_cast<std::size_t>(row)] = buffer;
  }
  bool found = false;
  for (int startRow = 0; startRow + patternRows <= textRows; startRow++) {
    for (int startCol = 0; startCol + patternCols <= textCols; startCol++) {
      bool matches = true;
      for (int row = 0; row < patternRows && matches; row++) {
        for (int col = 0; col < patternCols; col++) {
          if (text[static_cast<std::size_t>(startRow + row)]
                  [static_cast<std::size_t>(startCol + col)] !=
              pattern[static_cast<std::size_t>(row)]
                     [static_cast<std::size_t>(col)]) {
            matches = false;
            break;
          }
        }
      }
      if (matches) {
        std::printf("(%d,%d)\n", startRow + 1, startCol + 1);
        found = true;
      }
    }
  }
  if (!found) std::printf("NO MATCH FOUND...\n");
  return 0;
}
