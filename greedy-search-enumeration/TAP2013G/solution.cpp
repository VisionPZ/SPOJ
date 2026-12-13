#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  std::vector<char> input;
  char chunk[1 << 16];
  std::size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    input.insert(input.end(), chunk, chunk + got);
  }
  if (input.empty()) return 0;
  const char* cursor = input.data();
  const char* end = cursor + input.size();
  auto readInt = [&cursor, end]() {
    while (cursor < end && (*cursor < '0' || *cursor > '9')) cursor++;
    int value = 0;
    while (cursor < end && *cursor >= '0' && *cursor <= '9') {
      value = value * 10 + (*cursor - '0');
      cursor++;
    }
    return value;
  };
  int soldierCount = readInt();
  std::vector<int> quadradonia(soldierCount);
  std::vector<int> nlogonia(soldierCount);
  for (int index = 0; index < soldierCount; index++) {
    quadradonia[index] = readInt();
  }
  for (int index = 0; index < soldierCount; index++) {
    nlogonia[index] = readInt();
  }
  std::sort(quadradonia.begin(), quadradonia.end());
  std::sort(nlogonia.begin(), nlogonia.end());
  int wins = 0;
  int opponent = 0;
  for (int index = 0; index < soldierCount; index++) {
    if (nlogonia[index] > quadradonia[opponent]) {
      wins++;
      opponent++;
    }
  }
  std::printf("%d\n", wins);
  return 0;
}
