#include <cstdio>

int main() {
  char chambers[102];
  if (std::scanf("%101s", chambers) != 1) return 0;
  int length = 0;
  while (chambers[length] != '\0') length++;
  int empty = 0;
  int loaded = 0;
  for (int index = 0; index < length; index++) {
    if (chambers[index] == '0') empty++;
    else loaded++;
  }
  int loadedAfterEmpty = 0;
  for (int index = 0; index < length; index++) {
    if (chambers[index] == '0' && chambers[(index + 1) % length] == '1') loadedAfterEmpty++;
  }
  long long immediate = static_cast<long long>(loadedAfterEmpty) * length;
  long long rotated = static_cast<long long>(loaded) * empty;
  if (immediate < rotated) std::printf("SHOOT\n");
  else if (immediate > rotated) std::printf("ROTATE\n");
  else std::printf("EQUAL\n");
  return 0;
}
