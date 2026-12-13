#include <array>
#include <cstdio>
#include <iostream>
#include <string>

int main() {
  std::string firstLine;
  if (!std::getline(std::cin, firstLine)) return 0;
  int caseCount = 0;
  if (std::sscanf(firstLine.c_str(), "%d", &caseCount) != 1) return 0;
  std::string line;
  for (int index = 0; index < caseCount; index++) {
    if (!std::getline(std::cin, line)) return 0;
    if (!line.empty() && line.back() == '\r') line.pop_back();
    std::array<int, 26> counts{};
    for (char symbol : line) {
      if (symbol >= 'A' && symbol <= 'Z') counts[symbol - 'A']++;
    }
    int best = 0;
    for (int letter = 0; letter < 26; letter++) {
      if (counts[letter] > best) best = counts[letter];
    }
    int winners = 0;
    int winner = 0;
    for (int letter = 0; letter < 26; letter++) {
      if (counts[letter] == best) {
        winners++;
        winner = letter;
      }
    }
    if (winners != 1) {
      std::printf("NOT POSSIBLE\n");
      continue;
    }
    const int shift = (winner - ('E' - 'A') + 26) % 26;
    std::printf("%d ", shift);
    for (char symbol : line) {
      if (symbol >= 'A' && symbol <= 'Z') {
        std::putchar('A' + (symbol - 'A' - shift + 26) % 26);
      } else {
        std::putchar(symbol);
      }
    }
    std::putchar('\n');
  }
  return 0;
}
