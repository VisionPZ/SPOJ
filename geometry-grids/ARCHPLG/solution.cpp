#include <cstdio>
#include <cstring>
#include <cmath>
#include <queue>
#include <vector>
#include <algorithm>
#include <utility>
using namespace std;

struct Scanner {
  char buf[1<<20];
  int pos, len;
  Scanner() { pos = len = 0; refill(); }
  void refill() { len = fread(buf, 1, sizeof(buf), stdin); pos = 0; }
  int nextInt() {
    while (pos < len && buf[pos] <= 32) pos++;
    if (pos >= len) refill();
    while (pos < len && buf[pos] <= 32) pos++;
    int v = 0, sgn = 1;
    if (buf[pos] == '-') { sgn = -1; pos++; }
    while (pos < len && buf[pos] >= '0') { v = v * 10 + (buf[pos] - 48); pos++; }
    return v * sgn;
  }
  void nextWord(char *out) {
    while (pos < len && buf[pos] <= 32) pos++;
    if (pos >= len) refill();
    while (pos < len && buf[pos] <= 32) pos++;
    int idx = 0;
    while (pos < len && buf[pos] > 32) out[idx++] = buf[pos++];
    out[idx] = 0;
  }
};

const double INF = 1e18;
const double EPS = 1e-9;
const int MAX_TERMS = 10005;
const int MAX_ISLANDS = 1005;

struct TerminalData {
  char name[16];
  int islandId;
  int x, y;
};

struct IslandData {
  char name[16];
  int w, h;
  int terminalCount;
  int terminalIds[10];
  int obstacleCount;
  int xl[20], yd[20], xr[20], yu[20];
};

struct Point {
  int x, y;
};

struct Edge {
  int to;
  double w;
};

struct DijkstraState {
  int node;
  double dist;
  bool operator<(const DijkstraState &o) const { return dist > o.dist; }
};

Scanner sc;
IslandData islands[MAX_ISLANDS];
int islandCount;
TerminalData terms[MAX_TERMS];
int termCount;
vector<Edge> graph[MAX_TERMS];
int startTerminal, goalTerminal;
int caseNumber;

double dijkstraDist[MAX_TERMS];
int dijkstraPrev[MAX_TERMS];

double dist2(int x1, int y1, int x2, int y2) {
  double dx = x1 - x2;
  double dy = y1 - y2;
  return dx * dx + dy * dy;
}

double euclid(int x1, int y1, int x2, int y2) {
  return sqrt(dist2(x1, y1, x2, y2));
}

bool intersectInterior(int x1, int y1, int x2, int y2, int xl, int yd, int xr, int yu) {
  if (xl >= xr || yd >= yu) return false;
  double dx = x2 - x1;
  double dy = y2 - y1;
  double tmin = 0.0, tmax = 1.0;
  if (fabs(dx) < EPS) {
    if (x1 <= xl || x1 >= xr) return false;
  } else {
    double t1 = (xl - x1) / dx;
    double t2 = (xr - x1) / dx;
    if (t1 > t2) swap(t1, t2);
    if (t1 > tmin) tmin = t1;
    if (t2 < tmax) tmax = t2;
  }
  if (fabs(dy) < EPS) {
    if (y1 <= yd || y1 >= yu) return false;
  } else {
    double t1 = (yd - y1) / dy;
    double t2 = (yu - y1) / dy;
    if (t1 > t2) swap(t1, t2);
    if (t1 > tmin) tmin = t1;
    if (t2 < tmax) tmax = t2;
  }
  if (tmin < tmax && tmax > 0 && tmin < 1) {
    double t = (tmin + tmax) / 2;
    if (t > 0 && t < 1) {
      double px = x1 + dx * t;
      double py = y1 + dy * t;
      if (px > xl + EPS && px < xr - EPS && py > yd + EPS && py < yu - EPS) {
        return true;
      }
    }
  }
  return false;
}

bool segmentOk(int x1, int y1, int x2, int y2, int islandId) {
  IslandData &is = islands[islandId];
  for (int i = 0; i < is.obstacleCount; i++) {
    if (intersectInterior(x1, y1, x2, y2, is.xl[i], is.yd[i], is.xr[i], is.yu[i])) {
      return false;
    }
  }
  return true;
}

int roundUp(double val) {
  int r = (int)floor(val);
  if (val - r > EPS) return r + 1;
  return r;
}

void addIslandEdges(int islandId) {
  IslandData &is = islands[islandId];
  if (is.terminalCount < 2) return;
  vector<Point> nodes;
  vector<int> termNodes(is.terminalCount);
  for (int i = 0; i < is.terminalCount; i++) {
    int tid = is.terminalIds[i];
    termNodes[i] = (int)nodes.size();
    nodes.push_back({terms[tid].x, terms[tid].y});
  }
  for (int i = 0; i < is.obstacleCount; i++) {
    int xl = is.xl[i], yd = is.yd[i], xr = is.xr[i], yu = is.yu[i];
    nodes.push_back({xl, yd});
    nodes.push_back({xl, yu});
    nodes.push_back({xr, yd});
    nodes.push_back({xr, yu});
  }
  int nodeCount = (int)nodes.size();
  vector<vector<pair<int,int>>> paths(nodeCount);
  vector<double> pathDist(nodeCount, INF);
  vector<bool> vis(nodeCount, false);
  for (int s = 0; s < is.terminalCount; s++) {
    int sid = termNodes[s];
    int tid = is.terminalIds[s];
    for (int i = 0; i < nodeCount; i++) {
      pathDist[i] = INF;
      vis[i] = false;
      paths[i].clear();
    }
    pathDist[sid] = 0;
    paths[sid].push_back({terms[tid].x, terms[tid].y});
    for (int iter = 0; iter < nodeCount; iter++) {
      int u = -1;
      double best = INF;
      for (int i = 0; i < nodeCount; i++) {
        if (!vis[i] && pathDist[i] < best - EPS) {
          best = pathDist[i];
          u = i;
        }
      }
      if (u < 0) break;
      vis[u] = true;
      Point &pu = nodes[u];
      for (int v = 0; v < nodeCount; v++) {
        if (vis[v]) continue;
        Point &pv = nodes[v];
        if (!segmentOk(pu.x, pu.y, pv.x, pv.y, islandId)) continue;
        double nd = pathDist[u] + euclid(pu.x, pu.y, pv.x, pv.y);
        if (nd < pathDist[v] - EPS) {
          pathDist[v] = nd;
          paths[v] = paths[u];
          paths[v].push_back({pv.x, pv.y});
        }
      }
    }
    for (int t = 0; t < is.terminalCount; t++) {
      if (s == t) continue;
      int targetNode = termNodes[t];
      if (pathDist[targetNode] >= INF / 2) continue;
      double walkDist = pathDist[targetNode];
      int roundedTime = roundUp(walkDist);
      int fromTerm = is.terminalIds[s];
      int toTerm = is.terminalIds[t];
      graph[fromTerm].push_back({toTerm, (double)roundedTime});
    }
  }
}

void addFerryEdges() {
  int m = sc.nextInt();
  for (int i = 0; i < m; i++) {
    char nb1[16], nw1[16], nb2[16], nw2[16];
    sc.nextWord(nb1); sc.nextWord(nw1);
    sc.nextWord(nb2); sc.nextWord(nw2);
    int time = sc.nextInt();
    int t1 = -1, t2 = -1;
    for (int j = 0; j < termCount; j++) {
      if (strcmp(terms[j].name, nb1) == 0 && strcmp(islands[terms[j].islandId].name, nw1) == 0) t1 = j;
      if (strcmp(terms[j].name, nb2) == 0 && strcmp(islands[terms[j].islandId].name, nw2) == 0) t2 = j;
    }
    if (t1 >= 0 && t2 >= 0) {
      graph[t1].push_back({t2, (double)time});
      graph[t2].push_back({t1, (double)time});
    }
  }
}

void runDijkstra(int start) {
  for (int i = 0; i < termCount; i++) {
    dijkstraDist[i] = INF;
    dijkstraPrev[i] = -1;
  }
  priority_queue<DijkstraState> pq;
  dijkstraDist[start] = 0;
  pq.push({start, 0});
  while (!pq.empty()) {
    DijkstraState cur = pq.top(); pq.pop();
    if (fabs(cur.dist - dijkstraDist[cur.node]) > EPS) continue;
    for (Edge &e : graph[cur.node]) {
      double nd = cur.dist + e.w;
      if (nd < dijkstraDist[e.to] - EPS) {
        dijkstraDist[e.to] = nd;
        dijkstraPrev[e.to] = cur.node;
        pq.push({e.to, nd});
      }
    }
  }
}

void getWaypoints(int fromTerm, int toTerm, int islandId, vector<pair<int,int>> &waypoints) {
  IslandData &is = islands[islandId];
  TerminalData &ft = terms[fromTerm];
  TerminalData &tt = terms[toTerm];
  vector<Point> nodes;
  int sourceNode = -1, targetNode = -1;
  nodes.push_back({ft.x, ft.y}); sourceNode = 0;
  nodes.push_back({tt.x, tt.y}); targetNode = 1;
  int terminalIdx = 2;
  for (int i = 0; i < is.obstacleCount; i++) {
    int xl = is.xl[i], yd = is.yd[i], xr = is.xr[i], yu = is.yu[i];
    nodes.push_back({xl, yd});
    nodes.push_back({xl, yu});
    nodes.push_back({xr, yd});
    nodes.push_back({xr, yu});
  }
  int nodeCount = (int)nodes.size();
  vector<double> pathDist(nodeCount, INF);
  vector<int> pathPrev(nodeCount, -1);
  vector<bool> vis(nodeCount, false);
  pathDist[sourceNode] = 0;
  for (int iter = 0; iter < nodeCount; iter++) {
    int u = -1;
    double best = INF;
    for (int i = 0; i < nodeCount; i++) {
      if (!vis[i] && pathDist[i] < best - EPS) {
        best = pathDist[i];
        u = i;
      }
    }
    if (u < 0) break;
    vis[u] = true;
    Point &pu = nodes[u];
    for (int v = 0; v < nodeCount; v++) {
      if (vis[v]) continue;
      Point &pv = nodes[v];
      if (!segmentOk(pu.x, pu.y, pv.x, pv.y, islandId)) continue;
      double nd = pathDist[u] + euclid(pu.x, pu.y, pv.x, pv.y);
      if (nd < pathDist[v] - EPS) {
        pathDist[v] = nd;
        pathPrev[v] = u;
      }
    }
  }
  vector<int> path;
  int cur = targetNode;
  while (cur >= 0) {
    path.push_back(cur);
    cur = pathPrev[cur];
  }
  reverse(path.begin(), path.end());
  for (size_t i = 1; i + 1 < path.size(); i++) {
    int idx = path[i];
    if (idx != sourceNode && idx != targetNode) {
      int x = nodes[idx].x;
      int y = nodes[idx].y;
      int px = nodes[path[i-1]].x;
      int py = nodes[path[i-1]].y;
      int nx = nodes[path[i+1]].x;
      int ny = nodes[path[i+1]].y;
      bool isNeeded = true;
      if (i > 0 && i + 1 < path.size()) {
        if (px == x && nx == x) isNeeded = false;
        if (py == y && ny == y) isNeeded = false;
      }
      if (isNeeded) {
        waypoints.push_back({x, y});
      }
    }
  }
}

void solveCase() {
  islandCount = sc.nextInt();
  termCount = 0;
  for (int i = 0; i < MAX_TERMS; i++) graph[i].clear();
  for (int i = 0; i < islandCount; i++) {
    IslandData &is = islands[i];
    sc.nextWord(is.name);
    is.w = sc.nextInt();
    is.h = sc.nextInt();
    is.terminalCount = sc.nextInt();
    for (int j = 0; j < is.terminalCount; j++) {
      int tid = termCount;
      is.terminalIds[j] = tid;
      TerminalData &t = terms[tid];
      sc.nextWord(t.name);
      t.x = sc.nextInt();
      t.y = sc.nextInt();
      t.islandId = i;
      termCount++;
    }
    is.obstacleCount = sc.nextInt();
    for (int j = 0; j < is.obstacleCount; j++) {
      is.xl[j] = sc.nextInt();
      is.yd[j] = sc.nextInt();
      is.xr[j] = sc.nextInt();
      is.yu[j] = sc.nextInt();
    }
  }
  addFerryEdges();
  for (int i = 0; i < islandCount; i++) {
    addIslandEdges(i);
  }
  char startName[16], startIsland[16], goalName[16], goalIsland[16];
  sc.nextWord(startName); sc.nextWord(startIsland);
  sc.nextWord(goalName); sc.nextWord(goalIsland);
  startTerminal = goalTerminal = -1;
  for (int i = 0; i < termCount; i++) {
    if (strcmp(terms[i].name, startName) == 0 && strcmp(islands[terms[i].islandId].name, startIsland) == 0) startTerminal = i;
    if (strcmp(terms[i].name, goalName) == 0 && strcmp(islands[terms[i].islandId].name, goalIsland) == 0) goalTerminal = i;
  }
  runDijkstra(startTerminal);
  double totalDist = dijkstraDist[goalTerminal];
  caseNumber++;
  if (totalDist >= INF / 2) {
    printf("case %d N\n", caseNumber);
    printf("\n");
    return;
  }
  int totalTime = roundUp(totalDist);
  printf("case %d Y\n", caseNumber);
  printf("%d\n", totalTime);
  vector<int> pathNodes;
  int cur = goalTerminal;
  while (cur >= 0) {
    pathNodes.push_back(cur);
    cur = dijkstraPrev[cur];
  }
  reverse(pathNodes.begin(), pathNodes.end());
  TerminalData &startT = terms[pathNodes[0]];
  printf("%s %s\n", startT.name, islands[startT.islandId].name);
  for (size_t i = 0; i + 1 < pathNodes.size(); i++) {
    int u = pathNodes[i];
    int v = pathNodes[i+1];
    if (terms[u].islandId == terms[v].islandId) {
      vector<pair<int,int>> waypoints;
      getWaypoints(u, v, terms[u].islandId, waypoints);
      for (auto &wp : waypoints) {
        printf("%d %d\n", wp.first, wp.second);
      }
    }
    TerminalData &vt = terms[v];
    printf("%s %s\n", vt.name, islands[vt.islandId].name);
  }
  printf("\n");
}

int main() {
  int testCount = sc.nextInt();
  for (int t = 0; t < testCount; t++) solveCase();
  return 0;
}