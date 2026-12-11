#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

struct Command {
  char kind;
  long long parameter;
};

static std::vector<int> tree;
static int treeSize;
static int highestPower;

static void add(int position, int delta) {
  while (position <= treeSize) {
    tree[position] += delta;
    position += position & -position;
  }
}

static int prefix(int position) {
  int total = 0;
  while (position > 0) {
    total += tree[position];
    position -= position & -position;
  }
  return total;
}

static int kth(int rank) {
  int position = 0;
  for (int step = highestPower; step > 0; step >>= 1) {
    if (position + step <= treeSize && tree[position + step] < rank) {
      position += step;
      rank -= tree[position];
    }
  }
  return position + 1;
}

int main() {
  int commandCount;
  if (std::scanf("%d", &commandCount) != 1) return 0;
  std::vector<Command> commands(commandCount);
  std::vector<int> universe;
  for (int index = 0; index < commandCount; index++) {
    char kind;
    long long parameter;
    if (std::scanf(" %c %lld", &kind, &parameter) != 2) return 0;
    commands[index] = {kind, parameter};
    if (kind == 'I' || kind == 'D' || kind == 'C') {
      universe.push_back(static_cast<int>(parameter));
    }
  }
  std::sort(universe.begin(), universe.end());
  universe.erase(std::unique(universe.begin(), universe.end()), universe.end());
  treeSize = static_cast<int>(universe.size());
  tree.assign(treeSize + 1, 0);
  highestPower = 1;
  while (highestPower * 2 <= treeSize) highestPower *= 2;
  std::vector<char> present(treeSize + 1, 0);
  int total = 0;
  for (const Command &command : commands) {
    if (command.kind == 'I') {
      const int position = static_cast<int>(
          std::lower_bound(universe.begin(), universe.end(), command.parameter) - universe.begin()) + 1;
      if (present[position]) continue;
      present[position] = 1;
      add(position, 1);
      total++;
    } else if (command.kind == 'D') {
      const int position = static_cast<int>(
          std::lower_bound(universe.begin(), universe.end(), command.parameter) - universe.begin()) + 1;
      if (!present[position]) continue;
      present[position] = 0;
      add(position, -1);
      total--;
    } else if (command.kind == 'C') {
      const int position = static_cast<int>(
          std::lower_bound(universe.begin(), universe.end(), command.parameter) - universe.begin());
      std::printf("%d\n", prefix(position));
    } else {
      if (command.parameter > total) {
        std::printf("invalid\n");
      } else {
        std::printf("%d\n", universe[kth(static_cast<int>(command.parameter)) - 1]);
      }
    }
  }
  return 0;
}
