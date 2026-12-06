#include <cstdio>
#include <vector>
#include <algorithm>
using namespace std;

struct Edge {
  int to;
  int rev;
  int cap;
};

vector<Edge> graph[70000];
int level[70000];
int ptr[70000];

void addEdge(int from, int to, int cap) {
  graph[from].push_back({to, (int)graph[to].size(), cap});
  graph[to].push_back({from, (int)graph[from].size() - 1, 0});
}

bool bfs(int s, int t) {
  for (int i = 0; i <= t; i++) level[i] = -1;
  level[s] = 0;
  int q[70000];
  int qh = 0, qt = 0;
  q[qt++] = s;
  while (qh < qt) {
    int v = q[qh++];
    for (int i = 0; i < (int)graph[v].size(); i++) {
      Edge e = graph[v][i];
      if (e.cap > 0 && level[e.to] < 0) {
        level[e.to] = level[v] + 1;
        q[qt++] = e.to;
      }
    }
  }
  return level[t] >= 0;
}

int dfs(int v, int t, int f) {
  if (v == t) return f;
  for (int i = ptr[v]; i < (int)graph[v].size(); i = ++ptr[v]) {
    Edge e = graph[v][i];
    if (e.cap > 0 && level[v] + 1 == level[e.to]) {
      int pushed = dfs(e.to, t, min(f, e.cap));
      if (pushed > 0) {
        graph[v][i].cap -= pushed;
        graph[e.to][e.rev].cap += pushed;
        return pushed;
      }
    }
  }
  return 0;
}

int maxFlow(int s, int t) {
  int flow = 0;
  while (bfs(s, t)) {
    for (int i = 0; i <= t; i++) ptr[i] = 0;
    while (true) {
      int pushed = dfs(s, t, 1000000000);
      if (pushed == 0) break;
      flow += pushed;
    }
  }
  return flow;
}

int readInt() {
  char c = 0;
  int x = 0;
  while (c <= 32) c = getchar_unlocked();
  while (c > 32) {
    x = x * 10 + (c - '0');
    c = getchar_unlocked();
  }
  return x;
}

int main() {
  int T = readInt();
  while (T--) {
    int V = readInt();
    int E = readInt();
    int source = 0;
    int sink = 2 * V + 1;
    for (int i = 0; i <= sink; i++) graph[i].clear();
    addEdge(source, 2, 2);
    addEdge(2, 2 + V, 2);
    for (int v = 1; v <= V; v++) {
      if (v == 1 || v == 2 || v == 3) continue;
      addEdge(v, v + V, 1);
    }
    for (int i = 0; i < E; i++) {
      int u = readInt();
      int v = readInt();
      if (u <= 0 || v <= 0 || u > V || v > V) continue;
      if (u != 1 && u != 3) addEdge(u + V, v, 1);
      if (v != 1 && v != 3) addEdge(v + V, u, 1);
    }
    addEdge(1, sink, 1);
    addEdge(3, sink, 1);
    int flow = maxFlow(source, sink);
    puts(flow == 2 ? "YES" : "NO");
  }
  return 0;
}