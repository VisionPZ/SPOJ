#include <cstdio>
#include <vector>
#include <queue>
#include <climits>
#include <cstring>
#include <algorithm>

int main() {
  static char buf[1 << 23];
  size_t len = fread(buf, 1, sizeof buf, stdin);
  int pos = 0;
  auto nextInt = [&]() {
    while (pos < (int)len && buf[pos] <= 32) pos++;
    int v = 0;
    while (pos < (int)len && buf[pos] > 32) {
      v = v * 10 + (buf[pos] - 48);
      pos++;
    }
    return v;
  };

  static char obuf[1 << 20];
  int opos = 0;
  auto flush = [&]() { fwrite(obuf, 1, opos, stdout); opos = 0; };
  auto putLong = [&](long long v) {
    static char d[22];
    int p = 21;
    d[21] = 0;
    if (v == 0) { d[--p] = '0'; }
    else { while (v) { d[--p] = (v % 10) + 48; v /= 10; } }
    int l = 21 - p;
    if (opos + l > (int)sizeof obuf - 1) flush();
    memcpy(obuf + opos, d + p, l);
    opos += l;
  };

  int testCases = nextInt();
  while (testCases--) {
    int workerCount = nextInt();
    int taskCount = nextInt();
    int sourceNode = 0;
    int sinkNode = workerCount + taskCount + 1;
    int nodeCount = sinkNode + 1;

    std::vector<long long> workerSupply(workerCount);
    long long totalFlow = 0;
    for (int i = 0; i < workerCount; i++) {
      workerSupply[i] = nextInt();
      totalFlow += workerSupply[i];
    }

    std::vector<long long> taskDemand(taskCount);
    for (int j = 0; j < taskCount; j++) {
      taskDemand[j] = nextInt();
    }

    std::vector<std::vector<long long>> unitCost(workerCount, std::vector<long long>(taskCount));
    for (int i = 0; i < workerCount; i++) {
      for (int j = 0; j < taskCount; j++) {
        unitCost[i][j] = nextInt();
      }
    }

    struct Edge {
      int dest;
      long long cost;
      int revEdgeIndex;
      long long capacity;
    };
    std::vector<std::vector<Edge>> graph(nodeCount);
    auto addEdge = [&](int from, int to, long long cap, long long cost) {
      graph[from].push_back({to, cost, (int)graph[to].size(), cap});
      graph[to].push_back({from, -cost, (int)graph[from].size() - 1, 0});
    };

    for (int i = 0; i < workerCount; i++) {
      addEdge(sourceNode, 1 + i, workerSupply[i], 0);
    }
    for (int i = 0; i < workerCount; i++) {
      for (int j = 0; j < taskCount; j++) {
        addEdge(1 + i, 1 + workerCount + j, LLONG_MAX / 4, unitCost[i][j]);
      }
    }
    for (int j = 0; j < taskCount; j++) {
      addEdge(1 + workerCount + j, sinkNode, taskDemand[j], 0);
    }

    std::vector<long long> pot(nodeCount, 0);
    long long flowSent = 0;

    while (flowSent < totalFlow) {
      using Pair = std::pair<long long, int>;
      std::priority_queue<Pair, std::vector<Pair>, std::greater<Pair>> pq;
      std::vector<long long> dist(nodeCount, LLONG_MAX / 4);
      std::vector<int> parentNode(nodeCount, -1);
      std::vector<int> parentEdge(nodeCount, -1);
      dist[sourceNode] = 0;
      pq.push({0, sourceNode});

      while (!pq.empty()) {
        auto top = pq.top(); pq.pop();
        int u = top.second;
        if (top.first != dist[u]) continue;
        for (size_t ei = 0; ei < graph[u].size(); ei++) {
          auto& e = graph[u][ei];
          if (e.capacity <= 0) continue;
          long long nd = dist[u] + e.cost + pot[u] - pot[e.dest];
          if (nd < dist[e.dest]) {
            dist[e.dest] = nd;
            parentNode[e.dest] = u;
            parentEdge[e.dest] = (int)ei;
            pq.push({nd, e.dest});
          }
        }
      }

      if (dist[sinkNode] == LLONG_MAX / 4) break;

      for (int v = 0; v < nodeCount; v++) {
        if (dist[v] < LLONG_MAX / 4) {
          pot[v] += dist[v];
        }
      }

      long long bottleneck = LLONG_MAX / 4;
      int cur = sinkNode;
      while (cur != sourceNode) {
        int from = parentNode[cur];
        int ei = parentEdge[cur];
        bottleneck = std::min(bottleneck, graph[from][ei].capacity);
        cur = from;
      }

      cur = sinkNode;
      while (cur != sourceNode) {
        int from = parentNode[cur];
        int ei = parentEdge[cur];
        graph[from][ei].capacity -= bottleneck;
        int revEi = graph[from][ei].revEdgeIndex;
        graph[cur][revEi].capacity += bottleneck;
        cur = from;
      }

      flowSent += bottleneck;
    }

    long long totalCost = 0;
    for (int u = 0; u < nodeCount; u++) {
      for (auto& e : graph[u]) {
        int revEi = e.revEdgeIndex;
        long long flow = graph[e.dest][revEi].capacity;
        if (flow > 0 && e.cost > 0) {
          totalCost += flow * e.cost;
        }
      }
    }
    putLong(totalCost);
    obuf[opos++] = '\n';
    if (opos > (int)sizeof obuf - 100) flush();
  }
  flush();
  return 0;
}