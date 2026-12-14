#include <bitset>
#include <cstddef>
#include <iostream>
#include <string>
#include <unordered_map>
#include <utility>

namespace {

constexpr int MAX_GOSSIPERS = 2100;

using GossipSet = std::bitset<MAX_GOSSIPERS>;

GossipSet knownGossips[MAX_GOSSIPERS];

}

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);

  std::unordered_map<std::string, int> indexOfName;
  int gossiperCount = 0;
  int meetingCount = 0;
  while (std::cin >> gossiperCount >> meetingCount) {
    if (gossiperCount == 0 && meetingCount == 0) break;
    if (gossiperCount > MAX_GOSSIPERS) return 0;
    indexOfName.clear();
    indexOfName.reserve(static_cast<std::size_t>(gossiperCount) * 2);
    for (int person = 0; person < gossiperCount; person++) {
      std::string name;
      if (!(std::cin >> name)) return 0;
      indexOfName.emplace(std::move(name), person);
      knownGossips[person].reset();
      knownGossips[person].set(person);
    }
    for (int meeting = 0; meeting < meetingCount; meeting++) {
      std::string firstName;
      std::string secondName;
      if (!(std::cin >> firstName >> secondName)) return 0;
      const auto firstIt = indexOfName.find(firstName);
      const auto secondIt = indexOfName.find(secondName);
      if (firstIt == indexOfName.end() || secondIt == indexOfName.end()) continue;
      const int first = firstIt->second;
      const int second = secondIt->second;
      knownGossips[first] |= knownGossips[second];
      knownGossips[second] |= knownGossips[first];
    }
    GossipSet allGossips;
    for (int person = 0; person < gossiperCount; person++) allGossips.set(person);
    bool everyoneKnowsAll = true;
    for (int person = 0; person < gossiperCount; person++) {
      if (knownGossips[person] != allGossips) {
        everyoneKnowsAll = false;
        break;
      }
    }
    std::cout << (everyoneKnowsAll ? "YES" : "NO") << '\n';
  }
  return 0;
}
