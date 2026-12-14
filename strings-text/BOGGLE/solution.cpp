#include <cctype>
#include <cstdio>
#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace {

int points(std::size_t length) {
  if (length <= 4) return 1;
  if (length == 5) return 2;
  if (length == 6) return 3;
  if (length == 7) return 5;
  return 11;
}

std::vector<std::string> splitWords(const std::string& line) {
  std::vector<std::string> words;
  std::size_t position = 0;
  while (position < line.size()) {
    while (position < line.size() &&
           std::isspace(static_cast<unsigned char>(line[position])) != 0) {
      position++;
    }
    const std::size_t start = position;
    while (position < line.size() &&
           std::isspace(static_cast<unsigned char>(line[position])) == 0) {
      position++;
    }
    if (position > start) words.push_back(line.substr(start, position - start));
  }
  return words;
}

struct WordOwner {
  int playerCount = 0;
  int lastPlayer = -1;
};

}

int main() {
  int playerCount;
  if (std::scanf("%d", &playerCount) != 1) return 0;
  if (playerCount < 0) playerCount = 0;
  int pending;
  while ((pending = std::getchar()) != '\n' && pending != EOF) {
  }
  std::unordered_map<std::string, WordOwner> owners;
  std::vector<int> scores(static_cast<std::size_t>(playerCount), 0);
  for (int player = 0; player < playerCount; player++) {
    std::string line;
    if (!std::getline(std::cin, line)) break;
    std::unordered_set<std::string> seen;
    for (const std::string& word : splitWords(line)) {
      if (!seen.insert(word).second) continue;
      WordOwner& owner = owners[word];
      if (owner.playerCount == 0) {
        owner.playerCount = 1;
        owner.lastPlayer = player;
      } else {
        owner.playerCount = 2;
      }
    }
  }
  for (const auto& entry : owners) {
    if (entry.second.playerCount == 1) {
      scores[static_cast<std::size_t>(entry.second.lastPlayer)] +=
          points(entry.first.size());
    }
  }
  int best = 0;
  for (int score : scores) best = score > best ? score : best;
  std::printf("%d\n", best);
  return 0;
}
