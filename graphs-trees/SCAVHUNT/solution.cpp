#include <cstdio>
#include <string>
#include <unordered_map>

int main() {
  int scenarioCount;
  if (std::scanf("%d", &scenarioCount) != 1) return 0;
  for (int scenario = 1; scenario <= scenarioCount; scenario++) {
    int stepCount;
    if (std::scanf("%d", &stepCount) != 1) return 0;
    std::unordered_map<std::string, std::string> following;
    std::unordered_map<std::string, int> incoming;
    following.reserve(static_cast<size_t>(stepCount) * 2);
    incoming.reserve(static_cast<size_t>(stepCount) * 2);
    for (int pair = 0; pair < stepCount - 1; pair++) {
      char first[4096];
      char second[4096];
      if (std::scanf("%4095s %4095s", first, second) != 2) return 0;
      following[first] = second;
      incoming[second] += 1;
    }
    std::string current;
    for (const auto& entry : following) {
      if (incoming.find(entry.first) == incoming.end()) {
        current = entry.first;
        break;
      }
    }
    std::printf("Scenario #%d:\n", scenario);
    for (int step = 0; step < stepCount; step++) {
      std::printf("%s\n", current.c_str());
      const auto found = following.find(current);
      if (found != following.end()) current = found->second;
    }
    std::printf("\n");
  }
  return 0;
}
