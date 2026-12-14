#include <algorithm>
#include <cstdio>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

int main() {
  std::vector<std::string> label;
  std::vector<long long> priority;
  std::vector<int> leftChild;
  std::vector<int> rightChild;
  std::vector<int> order;
  std::vector<int> spine;
  std::vector<std::pair<int, int>> pending;
  std::string out;
  int nodeCount;
  while (std::scanf("%d", &nodeCount) == 1 && nodeCount != 0) {
    label.assign(nodeCount, std::string());
    priority.assign(nodeCount, 0);
    for (int i = 0; i < nodeCount; i++) {
      char buffer[64];
      if (std::scanf(" %63[a-z]", buffer) != 1) return 0;
      label[i] = buffer;
      if (std::scanf(" / %lld", &priority[i]) != 1) return 0;
    }
    order.resize(nodeCount);
    std::iota(order.begin(), order.end(), 0);
    std::sort(order.begin(), order.end(), [&](int first, int second) {
      return label[first] < label[second];
    });
    leftChild.assign(nodeCount, -1);
    rightChild.assign(nodeCount, -1);
    spine.clear();
    for (int position = 0; position < nodeCount; position++) {
      int current = order[position];
      int last = -1;
      while (!spine.empty() && priority[spine.back()] < priority[current]) {
        last = spine.back();
        spine.pop_back();
      }
      leftChild[current] = last;
      if (!spine.empty()) rightChild[spine.back()] = current;
      spine.push_back(current);
    }
    int root = spine.front();
    out.clear();
    out.reserve(static_cast<std::size_t>(nodeCount) * 12);
    pending.clear();
    pending.push_back({root, 0});
    while (!pending.empty()) {
      std::pair<int, int> task = pending.back();
      pending.pop_back();
      int node = task.first;
      if (node < 0) continue;
      if (task.second == 0) {
        out += '(';
        pending.push_back({node, 1});
        pending.push_back({leftChild[node], 0});
      } else if (task.second == 1) {
        out += label[node];
        out += '/';
        out += std::to_string(priority[node]);
        pending.push_back({node, 2});
        pending.push_back({rightChild[node], 0});
      } else {
        out += ')';
      }
    }
    out += '\n';
    std::fwrite(out.data(), 1, out.size(), stdout);
  }
  return 0;
}
