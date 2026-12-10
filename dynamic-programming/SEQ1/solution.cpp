#include <cstdio>
#include <vector>

struct Edge {
  int from;
  int to;
  int weight;
};

int main() {
  int values[7];
  while (std::scanf("%d", &values[0]) == 1) {
    bool complete = true;
    for (int index = 1; index < 7; index++) {
      if (std::scanf("%d", &values[index]) != 1) {
        complete = false;
        break;
      }
    }
    if (!complete) return 0;
    const int length = values[0];
    const int minimumZeros = values[1];
    const int maximumZeros = values[2];
    const int zeroWindow = values[3];
    const int minimumOnes = values[4];
    const int maximumOnes = values[5];
    const int oneWindow = values[6];
    std::vector<Edge> edges;
    edges.reserve(6 * length);
    for (int position = 0; position < length; position++) {
      edges.push_back({position, position + 1, 1});
      edges.push_back({position + 1, position, 0});
    }
    for (int start = 0; start + zeroWindow <= length; start++) {
      edges.push_back({start, start + zeroWindow, maximumZeros});
      edges.push_back({start + zeroWindow, start, -minimumZeros});
    }
    for (int start = 0; start + oneWindow <= length; start++) {
      edges.push_back({start, start + oneWindow, oneWindow - minimumOnes});
      edges.push_back({start + oneWindow, start, maximumOnes - oneWindow});
    }
    const int infinite = 1000000000;
    std::vector<int> distance(length + 1, infinite);
    distance[0] = 0;
    bool negativeCycle = false;
    for (int round = 0; round <= length; round++) {
      bool changed = false;
      for (const Edge &edge : edges) {
        if (distance[edge.from] == infinite) continue;
        const int candidate = distance[edge.from] + edge.weight;
        if (candidate < distance[edge.to]) {
          distance[edge.to] = candidate;
          changed = true;
        }
      }
      if (!changed) break;
      if (round == length) negativeCycle = true;
    }
    if (negativeCycle) {
      std::printf("-1\n");
      continue;
    }
    for (int position = 0; position < length; position++) {
      std::printf("%c", distance[position + 1] - distance[position] == 1 ? '0' : '1');
    }
    std::printf("\n");
  }
  return 0;
}
