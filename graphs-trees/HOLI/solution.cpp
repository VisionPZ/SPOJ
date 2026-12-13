#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

std::vector<char> g_data;
long long g_size = 0;
long long g_position = 0;

void loadInput() {
  const std::size_t chunk = 1 << 20;
  std::size_t used = 0;
  g_data.resize(chunk);
  while (true) {
    if (used == g_data.size()) g_data.resize(g_data.size() * 2);
    const std::size_t read = std::fread(g_data.data() + used, 1, g_data.size() - used, stdin);
    used += read;
    if (read == 0) break;
  }
  g_data.resize(used);
  g_size = static_cast<long long>(used);
}

bool nextInt(int& value) {
  while (g_position < g_size && (g_data[g_position] < '0' || g_data[g_position] > '9') &&
         g_data[g_position] != '-') {
    g_position++;
  }
  if (g_position == g_size) return false;
  const bool negative = g_data[g_position] == '-';
  if (negative) g_position++;
  long long parsed = 0;
  while (g_position < g_size && g_data[g_position] >= '0' && g_data[g_position] <= '9') {
    parsed = parsed * 10 + (g_data[g_position] - '0');
    g_position++;
  }
  value = static_cast<int>(negative ? -parsed : parsed);
  return true;
}

}

int main() {
  loadInput();
  int caseCount = 0;
  if (!nextInt(caseCount)) return 0;
  std::vector<int> head;
  std::vector<int> target;
  std::vector<int> next;
  std::vector<int> weight;
  std::vector<int> parent;
  std::vector<int> parentWeight;
  std::vector<int> order;
  std::vector<int> size;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int nodeCount = 0;
    if (!nextInt(nodeCount) || nodeCount < 1) return 0;
    const int edgeSlots = 2 * (nodeCount - 1);
    head.assign(nodeCount + 1, -1);
    target.assign(edgeSlots, 0);
    next.assign(edgeSlots, 0);
    weight.assign(edgeSlots, 0);
    int edgeCount = 0;
    for (int index = 0; index < nodeCount - 1; index++) {
      int first = 0;
      int second = 0;
      int length = 0;
      if (!nextInt(first) || !nextInt(second) || !nextInt(length)) return 0;
      target[edgeCount] = second;
      weight[edgeCount] = length;
      next[edgeCount] = head[first];
      head[first] = edgeCount;
      edgeCount++;
      target[edgeCount] = first;
      weight[edgeCount] = length;
      next[edgeCount] = head[second];
      head[second] = edgeCount;
      edgeCount++;
    }
    parent.assign(nodeCount + 1, 0);
    parentWeight.assign(nodeCount + 1, 0);
    order.assign(1, 1);
    parent[1] = -1;
    for (std::size_t position = 0; position < order.size(); position++) {
      const int node = order[position];
      for (int edge = head[node]; edge != -1; edge = next[edge]) {
        const int neighbor = target[edge];
        if (neighbor == parent[node]) continue;
        parent[neighbor] = node;
        parentWeight[neighbor] = weight[edge];
        order.push_back(neighbor);
      }
    }
    size.assign(nodeCount + 1, 1);
    long long total = 0;
    for (int position = nodeCount - 1; position >= 1; position--) {
      const int node = order[position];
      total += 2LL * std::min(size[node], nodeCount - size[node]) * parentWeight[node];
      size[parent[node]] += size[node];
    }
    std::printf("Case #%d: %lld\n", caseIndex, total);
  }
  return 0;
}
