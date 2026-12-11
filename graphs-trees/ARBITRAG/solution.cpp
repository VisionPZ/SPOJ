#include <cstdio>
#include <cstring>

int main() {
  int currencyCount;
  int caseIndex = 0;
  while (std::scanf("%d", &currencyCount) == 1 && currencyCount != 0) {
    char names[30][256];
    for (int index = 0; index < currencyCount; index++) {
      if (std::scanf("%255s", names[index]) != 1) return 0;
    }
    long double best[30][30];
    for (int from = 0; from < currencyCount; from++) {
      for (int to = 0; to < currencyCount; to++) {
        best[from][to] = from == to ? 1.0L : 0.0L;
      }
    }
    int edgeCount;
    if (std::scanf("%d", &edgeCount) != 1) return 0;
    for (int edge = 0; edge < edgeCount; edge++) {
      char source[256];
      char target[256];
      double rate;
      if (std::scanf("%255s %lf %255s", source, &rate, target) != 3) return 0;
      int from = -1;
      int to = -1;
      for (int index = 0; index < currencyCount; index++) {
        if (std::strcmp(names[index], source) == 0) from = index;
        if (std::strcmp(names[index], target) == 0) to = index;
      }
      if (from >= 0 && to >= 0 && static_cast<long double>(rate) > best[from][to]) {
        best[from][to] = rate;
      }
    }
    for (int middle = 0; middle < currencyCount; middle++) {
      for (int from = 0; from < currencyCount; from++) {
        if (best[from][middle] <= 0.0L) continue;
        for (int to = 0; to < currencyCount; to++) {
          if (best[middle][to] <= 0.0L) continue;
          long double candidate = best[from][middle] * best[middle][to];
          if (candidate > best[from][to]) best[from][to] = candidate;
        }
      }
    }
    bool possible = false;
    for (int index = 0; index < currencyCount; index++) {
      if (best[index][index] > 1.0L + 1e-12L) possible = true;
    }
    caseIndex++;
    std::printf("Case %d: %s\n", caseIndex, possible ? "Yes" : "No");
  }
  return 0;
}
