#include <algorithm>
#include <cstdio>
#include <numeric>
#include <vector>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  for (int test = 1; test <= testCount; test++) {
    int nodeCount;
    if (std::scanf("%d", &nodeCount) != 1) return 0;
    const int INF = 1000000000;
    std::vector<std::vector<int>> distance(nodeCount,
                                           std::vector<int>(nodeCount, INF));
    for (int i = 0; i < nodeCount; i++) distance[i][i] = 0;
    for (int i = 0; i < nodeCount; i++) {
      for (int j = i + 1; j < nodeCount; j++) {
        int cost;
        if (std::scanf("%d", &cost) != 1) return 0;
        if (cost >= 0) {
          distance[i][j] = cost;
          distance[j][i] = cost;
        }
      }
    }
    int rankedCount;
    if (std::scanf("%d", &rankedCount) != 1) return 0;
    std::vector<int> ranked(rankedCount);
    for (int i = 0; i < rankedCount; i++) {
      int city;
      if (std::scanf("%d", &city) != 1) return 0;
      ranked[i] = city - 1;
    }
    int queryCount;
    if (std::scanf("%d", &queryCount) != 1) return 0;
    struct Query {
      int limit;
      int source;
      int target;
      int index;
    };
    std::vector<Query> queries(queryCount);
    for (int i = 0; i < queryCount; i++) {
      int limit;
      int source;
      int target;
      if (std::scanf("%d %d %d", &limit, &source, &target) != 3) return 0;
      queries[i] = Query{limit, source - 1, target - 1, i};
    }
    std::vector<int> order(queryCount);
    std::iota(order.begin(), order.end(), 0);
    std::sort(order.begin(), order.end(), [&queries](int left, int right) {
      return queries[left].limit < queries[right].limit;
    });
    std::vector<int> answers(queryCount, -1);
    int opened = 0;
    for (int position = 0; position < queryCount; position++) {
      const Query &query = queries[order[position]];
      while (opened < query.limit) {
        int middle = ranked[opened++];
        for (int i = 0; i < nodeCount; i++) {
          if (distance[i][middle] == INF) continue;
          for (int j = 0; j < nodeCount; j++) {
            if (distance[middle][j] == INF) continue;
            int candidate = distance[i][middle] + distance[middle][j];
            if (candidate < distance[i][j]) distance[i][j] = candidate;
          }
        }
      }
      if (distance[query.source][query.target] < INF) {
        answers[query.index] = distance[query.source][query.target];
      }
    }
    std::printf("Case %d:", test);
    for (int i = 0; i < queryCount; i++) std::printf(" %d", answers[i]);
    std::printf("\n");
  }
  return 0;
}
