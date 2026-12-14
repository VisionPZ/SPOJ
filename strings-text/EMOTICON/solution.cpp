#include <algorithm>
#include <cstdio>
#include <cstring>

static const int MAX_NODES = 100 * 15 + 5;
static const int ALPHABET = 256;
static const int INF = 1 << 29;

static int goTo[MAX_NODES][ALPHABET];
static int failLink[MAX_NODES];
static bool terminal[MAX_NODES];
static int nodeCount;

static void resetAutomaton() {
  nodeCount = 1;
  std::memset(goTo[0], -1, sizeof goTo[0]);
  failLink[0] = 0;
  terminal[0] = false;
}

static void insertEmoticon(const char* word) {
  int node = 0;
  for (const char* cursor = word; *cursor != '\0'; ++cursor) {
    unsigned char symbol = static_cast<unsigned char>(*cursor);
    if (goTo[node][symbol] < 0) {
      goTo[node][symbol] = nodeCount;
      std::memset(goTo[nodeCount], -1, sizeof goTo[nodeCount]);
      failLink[nodeCount] = 0;
      terminal[nodeCount] = false;
      ++nodeCount;
    }
    node = goTo[node][symbol];
  }
  terminal[node] = true;
}

static void buildAutomaton() {
  int queue[MAX_NODES];
  int head = 0;
  int tail = 0;
  for (int symbol = 0; symbol < ALPHABET; ++symbol) {
    int child = goTo[0][symbol];
    if (child < 0) {
      goTo[0][symbol] = 0;
    } else {
      failLink[child] = 0;
      queue[tail++] = child;
    }
  }
  while (head < tail) {
    int node = queue[head++];
    terminal[node] = terminal[node] || terminal[failLink[node]];
    for (int symbol = 0; symbol < ALPHABET; ++symbol) {
      int child = goTo[node][symbol];
      if (child < 0) {
        goTo[node][symbol] = goTo[failLink[node]][symbol];
      } else {
        failLink[child] = goTo[failLink[node]][symbol];
        queue[tail++] = child;
      }
    }
  }
}

static int solveLine(const char* text, int length) {
  static int cost[MAX_NODES];
  static int nextCost[MAX_NODES];
  static int active[MAX_NODES];
  static int nextActive[MAX_NODES];
  for (int node = 0; node < nodeCount; ++node) {
    cost[node] = INF;
    nextCost[node] = INF;
  }
  cost[0] = 0;
  active[0] = 0;
  int activeCount = 1;
  for (int position = 0; position < length; ++position) {
    unsigned char symbol = static_cast<unsigned char>(text[position]);
    int nextCount = 0;
    for (int index = 0; index < activeCount; ++index) {
      int state = active[index];
      int current = cost[state];
      int target = goTo[state][symbol];
      if (!terminal[target]) {
        if (nextCost[target] == INF) {
          nextCost[target] = current;
          nextActive[nextCount++] = target;
        } else if (current < nextCost[target]) {
          nextCost[target] = current;
        }
      }
      if (nextCost[0] == INF) {
        nextCost[0] = current + 1;
        nextActive[nextCount++] = 0;
      } else if (current + 1 < nextCost[0]) {
        nextCost[0] = current + 1;
      }
    }
    for (int index = 0; index < activeCount; ++index) {
      cost[active[index]] = INF;
    }
    for (int index = 0; index < nextCount; ++index) {
      int state = nextActive[index];
      cost[state] = nextCost[state];
      nextCost[state] = INF;
      active[index] = state;
    }
    activeCount = nextCount;
  }
  int best = INF;
  for (int index = 0; index < activeCount; ++index) {
    best = std::min(best, cost[active[index]]);
    cost[active[index]] = INF;
  }
  return best;
}

int main() {
  char line[512];
  while (std::fgets(line, sizeof line, stdin) != nullptr) {
    int emoticonCount = 0;
    int lineCount = 0;
    if (std::sscanf(line, "%d %d", &emoticonCount, &lineCount) != 2) {
      continue;
    }
    if (emoticonCount == 0 && lineCount == 0) {
      break;
    }
    resetAutomaton();
    for (int index = 0; index < emoticonCount; ++index) {
      if (std::fgets(line, sizeof line, stdin) == nullptr) {
        return 0;
      }
      int length = static_cast<int>(std::strlen(line));
      while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r')) {
        line[--length] = '\0';
      }
      const char* start = line;
      while (*start == ' ' || *start == '\t') {
        ++start;
      }
      insertEmoticon(start);
    }
    buildAutomaton();
    int total = 0;
    for (int index = 0; index < lineCount; ++index) {
      if (std::fgets(line, sizeof line, stdin) == nullptr) {
        return 0;
      }
      int length = static_cast<int>(std::strlen(line));
      while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r')) {
        --length;
      }
      total += solveLine(line, length);
    }
    std::printf("%d\n", total);
  }
  return 0;
}
