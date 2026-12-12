#include <cstdio>
#include <vector>

int main() {
  int scenarioCount;
  if (std::scanf("%d", &scenarioCount) != 1) return 0;
  for (int scenario = 1; scenario <= scenarioCount; scenario++) {
    int personCount;
    int relationCount;
    if (std::scanf("%d %d", &personCount, &relationCount) != 2) return 0;
    std::vector<char> isSpy(personCount, 0);
    std::vector<int> source(relationCount);
    std::vector<int> target(relationCount);
    for (int index = 0; index < relationCount; index++) {
      if (std::scanf("%d %d", &source[index], &target[index]) != 2) return 0;
      isSpy[source[index]] = 1;
    }
    bool exposed = false;
    for (int index = 0; index < relationCount; index++) {
      if (isSpy[target[index]]) {
        exposed = true;
        break;
      }
    }
    std::printf("Scenario #%d: %s\n", scenario, exposed ? "spied" : "spying");
  }
  return 0;
}
