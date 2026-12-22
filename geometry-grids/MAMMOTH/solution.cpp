#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>
using namespace std;
const int FLUSH_BLOCK_BYTES = 1 << 18;
const int MAX_OUTPUT_RESERVE = FLUSH_BLOCK_BYTES + 4096;
struct FastInput {
 vector<char> inputData;
 size_t scanPos;
 FastInput() : scanPos(0) {
  char chunk[65536];
  size_t bytesRead;
  while ((bytesRead = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
   inputData.insert(inputData.end(), chunk, chunk + bytesRead);
  }
 }
 bool readInt(int &value) {
  size_t total = inputData.size();
  while (scanPos < total && inputData[scanPos] <= ' ') scanPos++;
  if (scanPos >= total) return false;
  int sign = 1;
  if (inputData[scanPos] == '-') {
   sign = -1;
   scanPos++;
  } else if (inputData[scanPos] == '+') {
   scanPos++;
  }
  int parsed = 0;
  while (scanPos < total && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
   parsed = parsed * 10 + (inputData[scanPos] - '0');
   scanPos++;
  }
  value = parsed * sign;
  return true;
 }
};
struct FastOutput {
 char outputBuffer[MAX_OUTPUT_RESERVE];
 int bufferPos;
 FastOutput() : bufferPos(0) {}
 ~FastOutput() { flush(); }
 void flush() {
  if (bufferPos > 0) {
   fwrite(outputBuffer, 1, (size_t)bufferPos, stdout);
   bufferPos = 0;
  }
 }
 void ensureSpace(int needed) {
  if (bufferPos + needed > FLUSH_BLOCK_BYTES) flush();
 }
 void writeChar(char ch) {
  ensureSpace(1);
  outputBuffer[bufferPos++] = ch;
 }
 void writeLiteral(const char *text, int length) {
  ensureSpace(length);
  memcpy(outputBuffer + bufferPos, text, (size_t)length);
  bufferPos += length;
 }
 void writeInt(int value) {
  ensureSpace(16);
  if (value == 0) {
   outputBuffer[bufferPos++] = '0';
   return;
  }
  char digits[16];
  int digitCount = 0;
  unsigned int mag;
  if (value < 0) {
   outputBuffer[bufferPos++] = '-';
   mag = (unsigned int)(-(value + 1)) + 1U;
  } else {
   mag = (unsigned int)value;
  }
  while (mag > 0U) {
   digits[digitCount++] = (char)('0' + (mag % 10U));
   mag /= 10U;
  }
  while (digitCount > 0) outputBuffer[bufferPos++] = digits[--digitCount];
 }
};
struct RngState {
 unsigned int seed;
 explicit RngState(unsigned int initial) : seed(initial == 0U ? 2463534242U : initial) {}
 unsigned int nextU32() {
  unsigned int value = seed;
  value ^= value << 13;
  value ^= value >> 17;
  value ^= value << 5;
  seed = value;
  return value;
 }
 int nextInt(int bound) {
  return (int)(nextU32() % (unsigned int)bound);
 }
};
struct Rope {
 int length;
 int firstNode;
 int midNode;
 int lastNode;
};
struct RawEdge {
 int firstNode;
 int secondNode;
};
struct PairSet {
 vector<int> keys;
 vector<int> stamps;
 int currentStamp;
 int mask;
 int stride;
 PairSet() : currentStamp(1), mask(0), stride(1) {}
 void init(int vertexCount, int expectedItems) {
  stride = vertexCount + 2;
  int capacity = 64;
  while (capacity < expectedItems * 4 + 32) capacity <<= 1;
  if ((int)keys.size() < capacity) {
   keys.assign(capacity, 0);
   stamps.assign(capacity, 0);
   mask = capacity - 1;
   currentStamp = 1;
  } else {
   mask = capacity - 1;
   reset();
  }
 }
 void reset() {
  currentStamp++;
  if (currentStamp == 0) {
   fill(stamps.begin(), stamps.end(), 0);
   currentStamp = 1;
  }
 }
 int encode(int firstNode, int secondNode) const {
  if (firstNode > secondNode) {
   int swapVal = firstNode;
   firstNode = secondNode;
   secondNode = swapVal;
  }
  return firstNode * stride + secondNode;
 }
 bool contains(int firstNode, int secondNode) const {
  int key = encode(firstNode, secondNode);
  int slot = (int)(((unsigned int)key * 2654435761U) & (unsigned int)mask);
  while (stamps[slot] == currentStamp) {
   if (keys[slot] == key) return true;
   slot = (slot + 1) & mask;
  }
  return false;
 }
 bool insert(int firstNode, int secondNode) {
  int key = encode(firstNode, secondNode);
  int slot = (int)(((unsigned int)key * 2654435761U) & (unsigned int)mask);
  while (stamps[slot] == currentStamp) {
   if (keys[slot] == key) return false;
   slot = (slot + 1) & mask;
  }
  stamps[slot] = currentStamp;
  keys[slot] = key;
  return true;
 }
};
struct BlossomMatcher {
 int nodeCount;
 vector<vector<int> > adj;
 vector<int> match;
 vector<int> parent;
 vector<int> base;
 vector<int> state;
 vector<int> blossomMark;
 vector<int> lcaMark;
 int lcaStamp;
 vector<int> bfsQueue;
 BlossomMatcher() : nodeCount(0), lcaStamp(0) {}
 void init(int totalNodes) {
  nodeCount = totalNodes;
  adj.assign(nodeCount, vector<int>());
  match.assign(nodeCount, -1);
  parent.assign(nodeCount, -1);
  base.assign(nodeCount, 0);
  state.assign(nodeCount, 0);
  blossomMark.assign(nodeCount, 0);
  lcaMark.assign(nodeCount, 0);
  lcaStamp = 0;
 }
 void addEdge(int firstNode, int secondNode) {
  if (firstNode == secondNode) return;
  adj[firstNode].push_back(secondNode);
  adj[secondNode].push_back(firstNode);
 }
 int findLca(int firstNode, int secondNode) {
  lcaStamp++;
  for (;;) {
   firstNode = base[firstNode];
   lcaMark[firstNode] = lcaStamp;
   if (match[firstNode] == -1) break;
   firstNode = parent[match[firstNode]];
  }
  for (;;) {
   secondNode = base[secondNode];
   if (lcaMark[secondNode] == lcaStamp) return secondNode;
   secondNode = parent[match[secondNode]];
  }
 }
 void markBlossom(int node, int lcaNode, int partner) {
  while (base[node] != lcaNode) {
   int matchedNode = match[node];
   blossomMark[base[node]] = 1;
   blossomMark[base[matchedNode]] = 1;
   parent[node] = partner;
   partner = matchedNode;
   node = parent[matchedNode];
  }
 }
 bool augment(int startNode) {
  for (int i = 0; i < nodeCount; i++) {
   parent[i] = -1;
   base[i] = i;
   state[i] = 0;
  }
  bfsQueue.clear();
  state[startNode] = 1;
  bfsQueue.push_back(startNode);
  int head = 0;
  while (head < (int)bfsQueue.size()) {
   int cur = bfsQueue[head++];
   for (size_t i = 0; i < adj[cur].size(); i++) {
    int nbr = adj[cur][i];
    if (base[cur] == base[nbr] || match[cur] == nbr) continue;
    if (state[nbr] == 0) {
     parent[nbr] = cur;
     if (match[nbr] == -1) {
      int node = nbr;
      while (node != -1) {
       int prev = parent[node];
       int next = match[prev];
       match[node] = prev;
       match[prev] = node;
       node = next;
      }
      return true;
     }
     state[nbr] = 2;
     state[match[nbr]] = 1;
     bfsQueue.push_back(match[nbr]);
    } else if (state[nbr] == 1) {
     int lcaNode = findLca(cur, nbr);
     fill(blossomMark.begin(), blossomMark.end(), 0);
     markBlossom(cur, lcaNode, nbr);
     markBlossom(nbr, lcaNode, cur);
     for (int v = 0; v < nodeCount; v++) {
      if (blossomMark[base[v]]) {
       base[v] = lcaNode;
       if (state[v] != 1) {
        state[v] = 1;
        bfsQueue.push_back(v);
       }
      }
     }
    }
   }
  }
  return false;
 }
 int solvePerfect() {
  for (int i = 0; i < nodeCount; i++) match[i] = -1;
  int matched = 0;
  for (int u = 0; u < nodeCount; u++) {
   if (match[u] != -1) continue;
   for (size_t i = 0; i < adj[u].size(); i++) {
    int v = adj[u][i];
    if (match[v] == -1) {
     match[u] = v;
     match[v] = u;
     matched += 2;
     break;
    }
   }
  }
  for (int u = 0; u < nodeCount; u++) {
   if (match[u] == -1) {
    if (augment(u)) matched += 2;
    else return matched / 2;
   }
  }
  return matched / 2;
 }
};
struct CompSolver {
 int nodeCount;
 int edgeCount;
 int targetDeg;
 vector<int> edgeU;
 vector<int> edgeV;
 vector<vector<int> > incEdges;
 vector<int> deg;
 vector<int> maxMid;
 vector<int> edgeState;
 vector<int> endDeg;
 vector<int> midDeg;
 vector<int> defectPos;
 vector<int> defectList;
 vector<int> simpleL1Edge;
 vector<int> prevToken;
 vector<int> prevEdge;
 vector<int> prevFlip;
 vector<int> visitStamp;
 int curStamp;
 vector<int> bfsQ;
 vector<int> usedEdgeStamp;
 int curEdgeStamp;
 PairSet pairSet;
 BlossomMatcher matcher;
 vector<int> lastConflicts;
 CompSolver(int totalNodes, int kValue, const vector<RawEdge> &edges)
   : nodeCount(totalNodes), edgeCount((int)edges.size()), targetDeg(kValue),
    curStamp(0), curEdgeStamp(0) {
  edgeU.resize(edgeCount);
  edgeV.resize(edgeCount);
  incEdges.assign(nodeCount, vector<int>());
  deg.assign(nodeCount, 0);
  for (int i = 0; i < edgeCount; i++) {
   edgeU[i] = edges[i].firstNode;
   edgeV[i] = edges[i].secondNode;
   incEdges[edgeU[i]].push_back(i);
   incEdges[edgeV[i]].push_back(i);
   deg[edgeU[i]]++;
   deg[edgeV[i]]++;
  }
  maxMid.assign(nodeCount, 0);
  for (int v = 0; v < nodeCount; v++) {
   int slack = deg[v] - targetDeg;
   maxMid[v] = (slack >= 2) ? (slack - (slack & 1)) : 0;
  }
  edgeState.assign(edgeCount, 0);
  endDeg.assign(nodeCount, 0);
  midDeg.assign(nodeCount, 0);
  defectPos.assign(nodeCount, -1);
  simpleL1Edge.assign(edgeCount, 0);
  pairSet.init(nodeCount, edgeCount);
  for (int i = 0; i < edgeCount; i++) {
   if (pairSet.insert(edgeU[i], edgeV[i])) simpleL1Edge[i] = 1;
  }
  prevToken.assign(nodeCount * 3, -1);
  prevEdge.assign(nodeCount * 3, -1);
  prevFlip.assign(nodeCount * 3, -1);
  visitStamp.assign(nodeCount * 3, 0);
  usedEdgeStamp.assign(edgeCount, 0);
  bfsQ.reserve(nodeCount * 3);
 }
 int otherNode(int edgeId, int node) const {
  return (edgeU[edgeId] == node) ? edgeV[edgeId] : edgeU[edgeId];
 }
 void addContrib(int edgeId, int stateVal, int sign) {
  if (stateVal == 0) return;
  int u = edgeU[edgeId];
  int v = edgeV[edgeId];
  if (stateVal == 1) {
   endDeg[u] += sign;
   endDeg[v] += sign;
  } else if (stateVal == 2) {
   endDeg[u] += sign;
   midDeg[v] += sign;
  } else {
   midDeg[u] += sign;
   endDeg[v] += sign;
  }
 }
 bool isDefect(int node) const {
  return endDeg[node] != targetDeg || (midDeg[node] & 1) != 0;
 }
 void syncDefect(int node) {
  bool want = isDefect(node);
  int pos = defectPos[node];
  if (want && pos == -1) {
   defectPos[node] = (int)defectList.size();
   defectList.push_back(node);
  } else if (!want && pos != -1) {
   int lastNode = defectList.back();
   defectList[pos] = lastNode;
   defectPos[lastNode] = pos;
   defectList.pop_back();
   defectPos[node] = -1;
  }
 }
 void setEdgeState(int edgeId, int newState) {
  int oldState = edgeState[edgeId];
  if (oldState == newState) return;
  addContrib(edgeId, oldState, -1);
  edgeState[edgeId] = newState;
  addContrib(edgeId, newState, 1);
  syncDefect(edgeU[edgeId]);
  syncDefect(edgeV[edgeId]);
 }
 void clearState() {
  fill(edgeState.begin(), edgeState.end(), 0);
  fill(endDeg.begin(), endDeg.end(), 0);
  fill(midDeg.begin(), midDeg.end(), 0);
  fill(defectPos.begin(), defectPos.end(), -1);
  defectList.clear();
  for (int v = 0; v < nodeCount; v++) syncDefect(v);
 }
 int vertexPenalty(int node) const {
  int diff = endDeg[node] - targetDeg;
  if (diff < 0) diff = -diff;
  int pen = diff * 4 + (midDeg[node] & 1) * 3;
  if (midDeg[node] > maxMid[node]) pen += (midDeg[node] - maxMid[node]) * 2;
  return pen;
 }
 int totalPenalty() const {
  int total = 0;
  for (int v = 0; v < nodeCount; v++) total += vertexPenalty(v);
  return total;
 }
 int deltaPenalty(int edgeId, int newState) {
  int oldState = edgeState[edgeId];
  if (oldState == newState) return 0;
  int u = edgeU[edgeId];
  int v = edgeV[edgeId];
  int before = vertexPenalty(u) + vertexPenalty(v);
  addContrib(edgeId, oldState, -1);
  addContrib(edgeId, newState, 1);
  int after = vertexPenalty(u) + vertexPenalty(v);
  addContrib(edgeId, newState, -1);
  addContrib(edgeId, oldState, 1);
  return after - before;
 }
 bool allowedState(int edgeId, int stateVal) const {
  if (stateVal == 2 && maxMid[edgeV[edgeId]] < 2) return false;
  if (stateVal == 3 && maxMid[edgeU[edgeId]] < 2) return false;
  return true;
 }
 bool hasDistanceTwoBound() const {
  vector<int> mark(nodeCount, 0);
  int stamp = 0;
  for (int start = 0; start < nodeCount; start++) {
   if (deg[start] < targetDeg) return false;
   stamp++;
   mark[start] = stamp;
   int reach = 0;
   for (size_t i = 0; i < incEdges[start].size() && reach < targetDeg; i++) {
    int mid = otherNode(incEdges[start][i], start);
    if (mark[mid] != stamp) {
     mark[mid] = stamp;
     reach++;
    }
    for (size_t j = 0; j < incEdges[mid].size() && reach < targetDeg; j++) {
     int end = otherNode(incEdges[mid][j], mid);
     if (mark[end] != stamp) {
      mark[end] = stamp;
      reach++;
     }
    }
   }
   if (reach < targetDeg) return false;
  }
  return true;
 }
 bool verifyLocalRopes(const vector<Rope> &ropes) const {
  int expected = (targetDeg * nodeCount) / 2;
  if ((int)ropes.size() != expected) return false;
  vector<int> endCount(nodeCount, 0);
  vector<int> edgeUsed(edgeCount, 0);
  PairSet seen;
  seen.init(nodeCount, expected);
  vector<vector<pair<int, int> > > adjLookup(nodeCount);
  for (int i = 0; i < edgeCount; i++) {
   adjLookup[edgeU[i]].push_back(make_pair(edgeV[i], i));
   adjLookup[edgeV[i]].push_back(make_pair(edgeU[i], i));
  }
  for (int i = 0; i < expected; i++) {
   const Rope &rope = ropes[i];
   if (rope.length == 1) {
    int u = rope.firstNode;
    int v = rope.lastNode;
    if (u < 0 || u >= nodeCount || v < 0 || v >= nodeCount || u == v) return false;
    if (!seen.insert(u, v)) return false;
    bool found = false;
    for (size_t j = 0; j < adjLookup[u].size(); j++) {
     if (adjLookup[u][j].first == v && !edgeUsed[adjLookup[u][j].second]) {
      edgeUsed[adjLookup[u][j].second] = 1;
      found = true;
      break;
     }
    }
    if (!found) return false;
    endCount[u]++;
    endCount[v]++;
   } else if (rope.length == 2) {
    int u = rope.firstNode;
    int w = rope.midNode;
    int v = rope.lastNode;
    if (u < 0 || u >= nodeCount || w < 0 || w >= nodeCount || v < 0 || v >= nodeCount) return false;
    if (u == v || u == w || v == w) return false;
    if (!seen.insert(u, v)) return false;
    bool foundFirst = false;
    for (size_t j = 0; j < adjLookup[u].size(); j++) {
     if (adjLookup[u][j].first == w && !edgeUsed[adjLookup[u][j].second]) {
      edgeUsed[adjLookup[u][j].second] = 1;
      foundFirst = true;
      break;
     }
    }
    bool foundSecond = false;
    for (size_t j = 0; j < adjLookup[v].size(); j++) {
     if (adjLookup[v][j].first == w && !edgeUsed[adjLookup[v][j].second]) {
      edgeUsed[adjLookup[v][j].second] = 1;
      foundSecond = true;
      break;
     }
    }
    if (!foundFirst || !foundSecond) return false;
    endCount[u]++;
    endCount[v]++;
   } else {
    return false;
   }
  }
  for (int v = 0; v < nodeCount; v++) {
   if (endCount[v] != targetDeg) return false;
  }
  return true;
 }
 bool solveK1(vector<Rope> &outRopes) {
  vector<int> parent(nodeCount, -1);
  vector<int> order;
  order.reserve(nodeCount);
  parent[0] = 0;
  order.push_back(0);
  size_t head = 0;
  while (head < order.size()) {
   int cur = order[head++];
   for (size_t i = 0; i < incEdges[cur].size(); i++) {
    int nxt = otherNode(incEdges[cur][i], cur);
    if (parent[nxt] == -1) {
     parent[nxt] = cur;
     order.push_back(nxt);
    }
   }
  }
  vector<vector<int> > children(nodeCount);
  for (int v = 1; v < nodeCount; v++) children[parent[v]].push_back(v);
  vector<int> unpaired(nodeCount, 1);
  outRopes.clear();
  for (int i = nodeCount - 1; i >= 0; i--) {
   int node = order[i];
   vector<int> pending;
   for (size_t j = 0; j < children[node].size(); j++) {
    int child = children[node][j];
    if (unpaired[child]) pending.push_back(child);
   }
   size_t idx = 0;
   while (idx + 1 < pending.size()) {
    Rope rope;
    rope.length = 2;
    rope.firstNode = pending[idx];
    rope.midNode = node;
    rope.lastNode = pending[idx + 1];
    outRopes.push_back(rope);
    unpaired[pending[idx]] = 0;
    unpaired[pending[idx + 1]] = 0;
    idx += 2;
   }
   if (idx < pending.size()) {
    Rope rope;
    rope.length = 1;
    rope.firstNode = pending[idx];
    rope.midNode = -1;
    rope.lastNode = node;
    outRopes.push_back(rope);
    unpaired[pending[idx]] = 0;
    unpaired[node] = 0;
   }
  }
  return unpaired[0] == 0;
 }
 bool solveNoMidExact(vector<Rope> &outRopes) {
  vector<int> active(edgeCount, 1);
  vector<int> inSub(nodeCount, 0);
  vector<int> subIdx(nodeCount, -1);
  vector<int> subNodes;
  for (int v = 0; v < nodeCount; v++) {
   if (deg[v] == targetDeg + 1) inSub[v] = 1;
  }
  vector<pair<long long, int> > sortedEdges(edgeCount);
  for (int i = 0; i < edgeCount; i++) {
   int u = edgeU[i];
   int v = edgeV[i];
   if (u > v) {
    int t = u;
    u = v;
    v = t;
   }
   sortedEdges[i] = make_pair((long long)u * (nodeCount + 1) + v, i);
  }
  sort(sortedEdges.begin(), sortedEdges.end());
  vector<int> matchedOut(nodeCount, 0);
  vector<int> simpleEdge(edgeCount, 1);
  int pos = 0;
  while (pos < edgeCount) {
   int endPos = pos + 1;
   while (endPos < edgeCount && sortedEdges[endPos].first == sortedEdges[pos].first) endPos++;
   int mult = endPos - pos;
   if (mult >= 3) return false;
   if (mult == 2) {
    int e1 = sortedEdges[pos].second;
    int e2 = sortedEdges[pos + 1].second;
    int u = edgeU[e1];
    int v = edgeV[e1];
    if (!inSub[u] || !inSub[v] || matchedOut[u] || matchedOut[v]) return false;
    active[e1] = 0;
    simpleEdge[e1] = 0;
    simpleEdge[e2] = 0;
    matchedOut[u] = 1;
    matchedOut[v] = 1;
   }
   pos = endPos;
  }
  for (int v = 0; v < nodeCount; v++) {
   if (inSub[v] && !matchedOut[v]) {
    subIdx[v] = (int)subNodes.size();
    subNodes.push_back(v);
   }
  }
  if ((subNodes.size() & 1U) != 0U) return false;
  if (!subNodes.empty()) {
   matcher.init((int)subNodes.size());
   for (int i = 0; i < edgeCount; i++) {
    if (!active[i] || !simpleEdge[i]) continue;
    int u = edgeU[i];
    int v = edgeV[i];
    if (subIdx[u] != -1 && subIdx[v] != -1) matcher.addEdge(subIdx[u], subIdx[v]);
   }
   if (matcher.solvePerfect() * 2 != (int)subNodes.size()) return false;
   for (size_t i = 0; i < subNodes.size(); i++) {
    int partner = matcher.match[i];
    if (partner > (int)i) {
     int u = subNodes[i];
     int v = subNodes[partner];
     for (size_t j = 0; j < incEdges[u].size(); j++) {
      int eid = incEdges[u][j];
      if (active[eid] && simpleEdge[eid] && otherNode(eid, u) == v) {
       active[eid] = 0;
       break;
      }
     }
    }
   }
  }
  outRopes.clear();
  for (int i = 0; i < edgeCount; i++) {
   if (active[i]) {
    Rope rope;
    rope.length = 1;
    rope.firstNode = edgeU[i];
    rope.midNode = -1;
    rope.lastNode = edgeV[i];
    outRopes.push_back(rope);
   }
  }
  return verifyLocalRopes(outRopes);
 }
 void extractL1Ropes(vector<Rope> &outRopes) {
  outRopes.clear();
  outRopes.reserve((targetDeg * nodeCount) / 2);
  for (int i = 0; i < edgeCount; i++) {
   if (edgeState[i] == 1) {
    Rope rope;
    rope.length = 1;
    rope.firstNode = edgeU[i];
    rope.midNode = -1;
    rope.lastNode = edgeV[i];
    outRopes.push_back(rope);
   }
  }
 }
 bool tryL1Augment(int startNode) {
  curStamp++;
  if (curStamp == 0) {
   fill(visitStamp.begin(), visitStamp.end(), 0);
   curStamp = 1;
  }
  bfsQ.clear();
  int startTok = (startNode << 1) | 1;
  visitStamp[startTok] = curStamp;
  prevToken[startTok] = -2;
  bfsQ.push_back(startTok);
  int head = 0;
  int endTok = -1;
  while (head < (int)bfsQ.size() && endTok == -1) {
   int curTok = bfsQ[head++];
   int u = curTok >> 1;
   int wantOn = curTok & 1;
   for (size_t i = 0; i < incEdges[u].size(); i++) {
    int eid = incEdges[u][i];
    if (!simpleL1Edge[eid]) continue;
    if (wantOn && edgeState[eid] == 0) {
     int v = otherNode(eid, u);
     if ((v != startNode && endDeg[v] < targetDeg) || (v == startNode && endDeg[v] + 2 <= targetDeg)) {
      int nxtTok = (v << 1) | 0;
      prevToken[nxtTok] = curTok;
      prevEdge[nxtTok] = eid;
      prevFlip[nxtTok] = 1;
      endTok = nxtTok;
      break;
     }
     int nxtTok = (v << 1) | 0;
     if (visitStamp[nxtTok] != curStamp) {
      visitStamp[nxtTok] = curStamp;
      prevToken[nxtTok] = curTok;
      prevEdge[nxtTok] = eid;
      prevFlip[nxtTok] = 1;
      bfsQ.push_back(nxtTok);
     }
    } else if (!wantOn && edgeState[eid] == 1) {
     int v = otherNode(eid, u);
     int nxtTok = (v << 1) | 1;
     if (visitStamp[nxtTok] != curStamp) {
      visitStamp[nxtTok] = curStamp;
      prevToken[nxtTok] = curTok;
      prevEdge[nxtTok] = eid;
      prevFlip[nxtTok] = 0;
      bfsQ.push_back(nxtTok);
     }
    }
   }
  }
  if (endTok == -1) return false;
  curEdgeStamp++;
  if (curEdgeStamp == 0) {
   fill(usedEdgeStamp.begin(), usedEdgeStamp.end(), 0);
   curEdgeStamp = 1;
  }
  vector<pair<int, int> > changes;
  int trace = endTok;
  while (prevToken[trace] != -2) {
   int eid = prevEdge[trace];
   if (usedEdgeStamp[eid] == curEdgeStamp) return false;
   usedEdgeStamp[eid] = curEdgeStamp;
   changes.push_back(make_pair(eid, prevFlip[trace]));
   trace = prevToken[trace];
  }
  for (size_t i = 0; i < changes.size(); i++) setEdgeState(changes[i].first, changes[i].second);
  return true;
 }
 bool tryL1Factor(vector<Rope> &outRopes, RngState &rng) {
  vector<int> simpleDeg(nodeCount, 0);
  int simpleCount = 0;
  for (int i = 0; i < edgeCount; i++) {
   if (simpleL1Edge[i]) {
    simpleCount++;
    simpleDeg[edgeU[i]]++;
    simpleDeg[edgeV[i]]++;
   }
  }
  if (simpleCount < (targetDeg * nodeCount) / 2) return false;
  for (int v = 0; v < nodeCount; v++) {
   if (simpleDeg[v] < targetDeg) return false;
  }
  vector<int> order;
  order.reserve(simpleCount);
  for (int i = 0; i < edgeCount; i++) {
   if (simpleL1Edge[i]) order.push_back(i);
  }
  int tries = (nodeCount <= 120) ? 4 : 3;
  for (int t = 0; t < tries; t++) {
   clearState();
   if (t == 0) {
    vector<pair<int, int> > scored(order.size());
    for (size_t i = 0; i < order.size(); i++) {
     int eid = order[i];
     int sc = (simpleDeg[edgeU[eid]] - targetDeg) + (simpleDeg[edgeV[eid]] - targetDeg);
     scored[i] = make_pair(sc * 1000 + (int)i, eid);
    }
    sort(scored.begin(), scored.end());
    for (size_t i = 0; i < scored.size(); i++) order[i] = scored[i].second;
   } else {
    for (int i = (int)order.size() - 1; i > 0; i--) {
     int j = rng.nextInt(i + 1);
     int tmp = order[i];
     order[i] = order[j];
     order[j] = tmp;
    }
   }
   for (size_t i = 0; i < order.size(); i++) {
    int eid = order[i];
    int u = edgeU[eid];
    int v = edgeV[eid];
    if (endDeg[u] < targetDeg && endDeg[v] < targetDeg) setEdgeState(eid, 1);
   }
   int stall = 0;
   while (!defectList.empty() && stall < 6) {
    bool improved = false;
    int dsz = (int)defectList.size();
    for (int i = 0; i < dsz; i++) {
     int d = defectList[rng.nextInt((int)defectList.size())];
     if (endDeg[d] < targetDeg && tryL1Augment(d)) {
      improved = true;
      break;
     }
    }
    if (improved) {
     stall = 0;
     continue;
    }
    if (defectList.empty()) break;
    stall++;
    int d = defectList[rng.nextInt((int)defectList.size())];
    int eOff = -1;
    for (int triesOff = 0; triesOff < 8; triesOff++) {
     int eid = incEdges[d][rng.nextInt((int)incEdges[d].size())];
     if (simpleL1Edge[eid] && edgeState[eid] == 0) {
      eOff = eid;
      break;
     }
    }
    if (eOff != -1) {
     int v = otherNode(eOff, d);
     for (size_t j = 0; j < incEdges[v].size(); j++) {
      int eOn = incEdges[v][j];
      if (simpleL1Edge[eOn] && edgeState[eOn] == 1 && eOn != eOff) {
       setEdgeState(eOff, 1);
       setEdgeState(eOn, 0);
       break;
      }
     }
    }
   }
   if (defectList.empty()) {
    extractL1Ropes(outRopes);
    if (verifyLocalRopes(outRopes)) return true;
   }
  }
  return false;
 }
 void initGreedy(int mode, RngState &rng) {
  clearState();
  vector<int> order(edgeCount);
  for (int i = 0; i < edgeCount; i++) order[i] = i;
  if (mode == 2) {
   for (int i = edgeCount - 1; i > 0; i--) {
    int swapPos = rng.nextInt(i + 1);
    int tmp = order[i];
    order[i] = order[swapPos];
    order[swapPos] = tmp;
   }
  } else {
   vector<pair<int, int> > scored(edgeCount);
   for (int i = 0; i < edgeCount; i++) {
    int slackSum = (deg[edgeU[i]] - targetDeg) + (deg[edgeV[i]] - targetDeg);
    int tie = (mode == 1) ? rng.nextInt(1000) : i;
    scored[i] = make_pair(slackSum * 1000 + tie, i);
   }
   sort(scored.begin(), scored.end());
   for (int i = 0; i < edgeCount; i++) order[i] = scored[i].second;
  }
  for (int idx = 0; idx < edgeCount; idx++) {
   int eid = order[idx];
   int bestState = 0;
   int bestDelta = 0;
   int startCand = rng.nextInt(3);
   for (int off = 0; off < 3; off++) {
    int cand = 1 + ((startCand + off) % 3);
    if (!allowedState(eid, cand)) continue;
    int delta = deltaPenalty(eid, cand);
    if (delta < bestDelta) {
     bestDelta = delta;
     bestState = cand;
    }
   }
   if (bestState != 0) setEdgeState(eid, bestState);
  }
  if (mode == 2) {
   for (int v = 0; v < nodeCount; v++) {
    if (deg[v] == targetDeg) {
     for (size_t i = 0; i < incEdges[v].size(); i++) {
      int eid = incEdges[v][i];
      if (edgeState[eid] == 0) {
       int other = otherNode(eid, v);
       if (endDeg[other] < targetDeg) setEdgeState(eid, 1);
       else if (maxMid[other] >= 2) setEdgeState(eid, (edgeU[eid] == v) ? 2 : 3);
       else setEdgeState(eid, 1);
      }
     }
    }
   }
  }
 }
 int tokenId(int node, int kind) const { return node * 3 + kind; }
 bool isTokenSatisfied(int node, int kind) const {
  if (kind == 0) return endDeg[node] < targetDeg;
  if (kind == 1) return endDeg[node] > targetDeg;
  return (midDeg[node] & 1) != 0;
 }
 bool tryAugmentOnce(RngState &rng) {
  if (defectList.empty()) return false;
  curStamp++;
  if (curStamp == 0) {
   fill(visitStamp.begin(), visitStamp.end(), 0);
   curStamp = 1;
  }
  bfsQ.clear();
  int startDefect = defectList[rng.nextInt((int)defectList.size())];
  int startKinds[3];
  int startCount = 0;
  if (endDeg[startDefect] < targetDeg) startKinds[startCount++] = 0;
  else if (endDeg[startDefect] > targetDeg) startKinds[startCount++] = 1;
  if ((midDeg[startDefect] & 1) != 0) startKinds[startCount++] = 2;
  for (int i = 0; i < startCount; i++) {
   int tok = tokenId(startDefect, startKinds[i]);
   visitStamp[tok] = curStamp;
   prevToken[tok] = -2;
   bfsQ.push_back(tok);
  }
  int head = 0;
  int endTok = -1;
  int finishEdge = -1;
  int finishFlip = -1;
  while (head < (int)bfsQ.size() && endTok == -1) {
   int curTok = bfsQ[head++];
   int u = curTok / 3;
   int kind = curTok % 3;
   for (size_t i = 0; i < incEdges[u].size(); i++) {
    int eid = incEdges[u][i];
    int v = otherNode(eid, u);
    int st = edgeState[eid];
    int stateToU = (edgeU[eid] == u) ? 3 : 2;
    int stateToV = (edgeU[eid] == u) ? 2 : 3;
    if (kind == 0) {
     if (st == stateToU && (midDeg[u] & 1) != 0) {
      endTok = curTok; finishEdge = eid; finishFlip = 1; break;
     }
     if (st == 0) {
      int nxt = tokenId(v, 1);
      if (visitStamp[nxt] != curStamp) {
       visitStamp[nxt] = curStamp;
       prevToken[nxt] = curTok; prevEdge[nxt] = eid; prevFlip[nxt] = 1;
       if (isTokenSatisfied(v, 1)) { endTok = nxt; break; }
       bfsQ.push_back(nxt);
      }
      if (midDeg[v] < maxMid[v]) {
       int nxtMid = tokenId(v, 2);
       if (visitStamp[nxtMid] != curStamp) {
        visitStamp[nxtMid] = curStamp;
        prevToken[nxtMid] = curTok; prevEdge[nxtMid] = eid; prevFlip[nxtMid] = stateToV;
        if (isTokenSatisfied(v, 2)) { endTok = nxtMid; break; }
        bfsQ.push_back(nxtMid);
       }
      }
     }
    } else if (kind == 1) {
     if (st == 1 && (midDeg[u] & 1) != 0 && midDeg[u] < maxMid[u]) {
      endTok = curTok; finishEdge = eid; finishFlip = stateToU; break;
     }
     if (st == 1) {
      int nxt = tokenId(v, 0);
      if (visitStamp[nxt] != curStamp) {
       visitStamp[nxt] = curStamp;
       prevToken[nxt] = curTok; prevEdge[nxt] = eid; prevFlip[nxt] = 0;
       if (isTokenSatisfied(v, 0)) { endTok = nxt; break; }
       bfsQ.push_back(nxt);
      }
     } else if (st == stateToV) {
      int nxtMid = tokenId(v, 2);
      if (visitStamp[nxtMid] != curStamp) {
       visitStamp[nxtMid] = curStamp;
       prevToken[nxtMid] = curTok; prevEdge[nxtMid] = eid; prevFlip[nxtMid] = 0;
       if (isTokenSatisfied(v, 2)) { endTok = nxtMid; break; }
       bfsQ.push_back(nxtMid);
      }
     }
    } else {
     if (st == stateToU && endDeg[u] < targetDeg) {
      endTok = curTok; finishEdge = eid; finishFlip = 1; break;
     }
     if (st == 1 && endDeg[u] > targetDeg && midDeg[u] < maxMid[u]) {
      endTok = curTok; finishEdge = eid; finishFlip = stateToU; break;
     }
     if (st == stateToU) {
      int nxt = tokenId(v, 0);
      if (visitStamp[nxt] != curStamp) {
       visitStamp[nxt] = curStamp;
       prevToken[nxt] = curTok; prevEdge[nxt] = eid; prevFlip[nxt] = 0;
       if (isTokenSatisfied(v, 0)) { endTok = nxt; break; }
       bfsQ.push_back(nxt);
      }
     } else if (st == 0 && midDeg[u] < maxMid[u]) {
      int nxt = tokenId(v, 1);
      if (visitStamp[nxt] != curStamp) {
       visitStamp[nxt] = curStamp;
       prevToken[nxt] = curTok; prevEdge[nxt] = eid; prevFlip[nxt] = stateToU;
       if (isTokenSatisfied(v, 1)) { endTok = nxt; break; }
       bfsQ.push_back(nxt);
      }
     }
    }
   }
  }
  if (endTok == -1) return false;
  int beforePen = totalPenalty();
  vector<pair<int, int> > changes;
  if (finishEdge != -1) changes.push_back(make_pair(finishEdge, finishFlip));
  int trace = endTok;
  while (prevToken[trace] != -2) {
   changes.push_back(make_pair(prevEdge[trace], prevFlip[trace]));
   trace = prevToken[trace];
  }
  curEdgeStamp++;
  if (curEdgeStamp == 0) {
   fill(usedEdgeStamp.begin(), usedEdgeStamp.end(), 0);
   curEdgeStamp = 1;
  }
  for (size_t i = 0; i < changes.size(); i++) {
   if (usedEdgeStamp[changes[i].first] == curEdgeStamp) return false;
   usedEdgeStamp[changes[i].first] = curEdgeStamp;
  }
  vector<pair<int, int> > backup;
  for (size_t i = 0; i < changes.size(); i++) {
   backup.push_back(make_pair(changes[i].first, edgeState[changes[i].first]));
   setEdgeState(changes[i].first, changes[i].second);
  }
  if (totalPenalty() >= beforePen) {
   for (int i = (int)backup.size() - 1; i >= 0; i--) {
    setEdgeState(backup[i].first, backup[i].second);
   }
   return false;
  }
  return true;
 }
 bool tryExtractRopes(vector<Rope> &outRopes, RngState &rng) {
  if (!defectList.empty()) return false;
  vector<vector<int> > midEdges(nodeCount);
  vector<Rope> baseRopes;
  baseRopes.reserve((targetDeg * nodeCount) / 2);
  pairSet.reset();
  lastConflicts.clear();
  for (int i = 0; i < edgeCount; i++) {
   int st = edgeState[i];
   if (st == 1) {
    if (!pairSet.insert(edgeU[i], edgeV[i])) {
     lastConflicts.push_back(i);
     return false;
    }
    Rope rope;
    rope.length = 1;
    rope.firstNode = edgeU[i];
    rope.midNode = -1;
    rope.lastNode = edgeV[i];
    baseRopes.push_back(rope);
   } else if (st == 2) {
    midEdges[edgeV[i]].push_back(i);
   } else if (st == 3) {
    midEdges[edgeU[i]].push_back(i);
   }
  }
  vector<int> midNodes;
  for (int v = 0; v < nodeCount; v++) {
   if ((midEdges[v].size() & 1U) != 0U) return false;
   if (!midEdges[v].empty()) midNodes.push_back(v);
  }
  int tries = midNodes.empty() ? 1 : 8;
  for (int attempt = 0; attempt < tries; attempt++) {
   pairSet.reset();
   for (size_t i = 0; i < baseRopes.size(); i++) {
    pairSet.insert(baseRopes[i].firstNode, baseRopes[i].lastNode);
   }
   if (attempt == 0) {
    vector<pair<int, int> > bySize(midNodes.size());
    for (size_t i = 0; i < midNodes.size(); i++) {
     bySize[i] = make_pair((int)midEdges[midNodes[i]].size(), midNodes[i]);
    }
    sort(bySize.begin(), bySize.end());
    for (size_t i = 0; i < bySize.size(); i++) midNodes[i] = bySize[i].second;
   } else {
    for (int i = (int)midNodes.size() - 1; i > 0; i--) {
     int j = rng.nextInt(i + 1);
     int tmp = midNodes[i];
     midNodes[i] = midNodes[j];
     midNodes[j] = tmp;
    }
   }
   outRopes = baseRopes;
   bool ok = true;
   for (size_t idx = 0; idx < midNodes.size(); idx++) {
    int center = midNodes[idx];
    const vector<int> &list = midEdges[center];
    int sz = (int)list.size();
    vector<int> ends(sz);
    for (int i = 0; i < sz; i++) ends[i] = otherNode(list[i], center);
    if (sz == 2) {
     if (ends[0] == ends[1] || !pairSet.insert(ends[0], ends[1])) {
      ok = false;
      lastConflicts.push_back(list[0]);
      lastConflicts.push_back(list[1]);
      break;
     }
     Rope rope;
     rope.length = 2;
     rope.firstNode = ends[0];
     rope.midNode = center;
     rope.lastNode = ends[1];
     outRopes.push_back(rope);
    } else {
     matcher.init(sz);
     for (int i = 0; i < sz; i++) {
      for (int j = i + 1; j < sz; j++) {
       if (ends[i] != ends[j] && !pairSet.contains(ends[i], ends[j])) matcher.addEdge(i, j);
      }
     }
     if (matcher.solvePerfect() * 2 != sz) {
      ok = false;
      for (int i = 0; i < sz; i++) {
       if (matcher.match[i] == -1) lastConflicts.push_back(list[i]);
      }
      break;
     }
     for (int i = 0; i < sz; i++) {
      int partner = matcher.match[i];
      if (partner > i) {
       if (!pairSet.insert(ends[i], ends[partner])) {
        ok = false;
        break;
       }
       Rope rope;
       rope.length = 2;
       rope.firstNode = ends[i];
       rope.midNode = center;
       rope.lastNode = ends[partner];
       outRopes.push_back(rope);
      }
     }
     if (!ok) break;
    }
   }
   if (ok && verifyLocalRopes(outRopes)) return true;
  }
  return false;
 }
 bool exactSearchRec(int edgeIdx, vector<int> &remDeg, vector<Rope> &outRopes, int &budget) {
  if (budget <= 0) return false;
  budget--;
  if (edgeIdx == edgeCount) {
   if (!defectList.empty()) return false;
   RngState fixedRng(1234567U);
   return tryExtractRopes(outRopes, fixedRng);
  }
  int u = edgeU[edgeIdx];
  int v = edgeV[edgeIdx];
  remDeg[u]--;
  remDeg[v]--;
  int states[4] = {1, 2, 3, 0};
  for (int i = 0; i < 4; i++) {
   int st = states[i];
   if (!allowedState(edgeIdx, st)) continue;
   setEdgeState(edgeIdx, st);
   bool ok = true;
   if (endDeg[u] > targetDeg || endDeg[v] > targetDeg) ok = false;
   else if (endDeg[u] + remDeg[u] < targetDeg || endDeg[v] + remDeg[v] < targetDeg) ok = false;
   else if (midDeg[u] > maxMid[u] || midDeg[v] > maxMid[v]) ok = false;
   else if (remDeg[u] == 0 && (endDeg[u] != targetDeg || (midDeg[u] & 1) != 0)) ok = false;
   else if (remDeg[v] == 0 && (endDeg[v] != targetDeg || (midDeg[v] & 1) != 0)) ok = false;
   if (ok && exactSearchRec(edgeIdx + 1, remDeg, outRopes, budget)) {
    remDeg[u]++;
    remDeg[v]++;
    return true;
   }
  }
  setEdgeState(edgeIdx, 0);
  remDeg[u]++;
  remDeg[v]++;
  return false;
 }
 bool solveGeneral(vector<Rope> &outRopes, int iterBudget, unsigned int seedBase) {
  RngState rng(seedBase);
  if (tryL1Factor(outRopes, rng)) return true;
  int restarts = (nodeCount <= 80) ? 10 : 5;
  int stepsPerRestart = max(3000, iterBudget / restarts);
  for (int restart = 0; restart < restarts; restart++) {
   initGreedy(restart % 3, rng);
   int maxAug = nodeCount * 2 + 64;
   for (int a = 0; a < maxAug && !defectList.empty(); a++) {
    if (!tryAugmentOnce(rng)) break;
   }
   if (defectList.empty() && tryExtractRopes(outRopes, rng)) return true;
   int currentPen = totalPenalty();
   int staleSteps = 0;
   int augCountdown = 25;
   for (int step = 0; step < stepsPerRestart; step++) {
    if (defectList.empty()) {
     if (tryExtractRopes(outRopes, rng)) return true;
     int perturbCount = 2 + rng.nextInt(3);
     for (int p = 0; p < perturbCount; p++) {
      int pickEdge = (!lastConflicts.empty() && p < 2)
               ? lastConflicts[rng.nextInt((int)lastConflicts.size())]
               : rng.nextInt(edgeCount);
      int newState = (edgeState[pickEdge] + 1 + rng.nextInt(3)) & 3;
      if (allowedState(pickEdge, newState)) setEdgeState(pickEdge, newState);
     }
     currentPen = totalPenalty();
     staleSteps = 0;
     augCountdown = 12;
     continue;
    }
    augCountdown--;
    if (augCountdown <= 0) {
     augCountdown = 40;
     if (tryAugmentOnce(rng)) {
      currentPen = totalPenalty();
      staleSteps = 0;
      continue;
     }
    }
    int pickEdge;
    if (rng.nextInt(100) < 88) {
     int defectNode = defectList[rng.nextInt((int)defectList.size())];
     pickEdge = incEdges[defectNode][rng.nextInt((int)incEdges[defectNode].size())];
    } else {
     pickEdge = rng.nextInt(edgeCount);
    }
    int oldState = edgeState[pickEdge];
    int bestState = oldState;
    int bestDelta = 1000000;
    int ties = 0;
    for (int cand = 0; cand < 4; cand++) {
     if (cand == oldState || !allowedState(pickEdge, cand)) continue;
     int delta = deltaPenalty(pickEdge, cand);
     if (delta < bestDelta) {
      bestDelta = delta;
      bestState = cand;
      ties = 1;
     } else if (delta == bestDelta) {
      ties++;
      if (rng.nextInt(ties) == 0) bestState = cand;
     }
    }
    bool randomWalk = (staleSteps > 80 && rng.nextInt(100) < 28) || (rng.nextInt(100) < 12);
    if (randomWalk) {
     int chosen = (oldState + 1 + rng.nextInt(3)) & 3;
     if (allowedState(pickEdge, chosen)) {
      int delta = deltaPenalty(pickEdge, chosen);
      if (delta <= 8 || rng.nextInt(100) < 20) {
       setEdgeState(pickEdge, chosen);
       currentPen += delta;
       staleSteps = (delta < 0) ? 0 : (staleSteps + 1);
       continue;
      }
     }
    }
    if (bestState != oldState && bestDelta <= 0) {
     setEdgeState(pickEdge, bestState);
     currentPen += bestDelta;
     staleSteps = (bestDelta < 0) ? 0 : (staleSteps + 1);
    } else {
     staleSteps++;
     if (staleSteps > 160) {
      int chosen = (oldState + 1 + rng.nextInt(3)) & 3;
      if (allowedState(pickEdge, chosen)) {
       currentPen += deltaPenalty(pickEdge, chosen);
       setEdgeState(pickEdge, chosen);
      }
      if (staleSteps > 220) staleSteps = 0;
     }
    }
    if (currentPen <= 8 && rng.nextInt(100) < 15 && tryAugmentOnce(rng)) {
     currentPen = totalPenalty();
     staleSteps = 0;
    }
   }
   if (defectList.empty() && tryExtractRopes(outRopes, rng)) return true;
  }
  if (edgeCount <= 28) {
   clearState();
   vector<int> remDeg = deg;
   int budget = 150000;
   if (exactSearchRec(0, remDeg, outRopes, budget)) return true;
  }
  return false;
 }
 bool solve(vector<Rope> &outRopes, int iterBudget, unsigned int seedBase) {
  if (nodeCount <= targetDeg || ((targetDeg * nodeCount) & 1) != 0) return false;
  int needed = (targetDeg * nodeCount) / 2;
  if (edgeCount < needed || !hasDistanceTwoBound()) return false;
  if (targetDeg == 1) return solveK1(outRopes) && verifyLocalRopes(outRopes);
  bool anyMid = false;
  for (int v = 0; v < nodeCount; v++) {
   if (maxMid[v] >= 2) { anyMid = true; break; }
  }
  if (edgeCount == needed || !anyMid) return solveNoMidExact(outRopes);
  return solveGeneral(outRopes, iterBudget, seedBase);
 }
};
static bool solveCase(int caseIndex, int nodeCount, int edgeCount, int targetDeg,
           const vector<RawEdge> &rawEdges, int perCaseBudget,
           vector<Rope> &finalRopes) {
 if (targetDeg < 1 || targetDeg >= nodeCount || ((targetDeg * nodeCount) & 1) != 0) return false;
 int neededRopes = (targetDeg * nodeCount) / 2;
 if (edgeCount < neededRopes) return false;
 vector<RawEdge> cleanEdges;
 cleanEdges.reserve(edgeCount);
 vector<vector<int> > adj(nodeCount);
 vector<int> deg(nodeCount, 0);
 for (int i = 0; i < edgeCount; i++) {
  int u = rawEdges[i].firstNode;
  int v = rawEdges[i].secondNode;
  if (u < 0 || u >= nodeCount || v < 0 || v >= nodeCount || u == v) continue;
  int id = (int)cleanEdges.size();
  RawEdge edge;
  edge.firstNode = u;
  edge.secondNode = v;
  cleanEdges.push_back(edge);
  adj[u].push_back(id);
  adj[v].push_back(id);
  deg[u]++;
  deg[v]++;
 }
 if ((int)cleanEdges.size() < neededRopes) return false;
 for (int v = 0; v < nodeCount; v++) {
  if (deg[v] < targetDeg) return false;
 }
 vector<int> compId(nodeCount, -1);
 vector<int> localId(nodeCount, -1);
 vector<vector<int> > compNodes;
 vector<vector<RawEdge> > compEdges;
 vector<int> bfsQ;
 bfsQ.reserve(nodeCount);
 for (int start = 0; start < nodeCount; start++) {
  if (compId[start] != -1) continue;
  int cid = (int)compNodes.size();
  compNodes.push_back(vector<int>());
  compEdges.push_back(vector<RawEdge>());
  bfsQ.clear();
  compId[start] = cid;
  localId[start] = 0;
  compNodes[cid].push_back(start);
  bfsQ.push_back(start);
  size_t head = 0;
  while (head < bfsQ.size()) {
   int cur = bfsQ[head++];
   for (size_t i = 0; i < adj[cur].size(); i++) {
    int eid = adj[cur][i];
    int nxt = (cleanEdges[eid].firstNode == cur) ? cleanEdges[eid].secondNode : cleanEdges[eid].firstNode;
    if (compId[nxt] == -1) {
     compId[nxt] = cid;
     localId[nxt] = (int)compNodes[cid].size();
     compNodes[cid].push_back(nxt);
     bfsQ.push_back(nxt);
    }
   }
  }
 }
 for (size_t i = 0; i < cleanEdges.size(); i++) {
  int u = cleanEdges[i].firstNode;
  int v = cleanEdges[i].secondNode;
  int cid = compId[u];
  RawEdge edge;
  edge.firstNode = localId[u];
  edge.secondNode = localId[v];
  compEdges[cid].push_back(edge);
 }
 finalRopes.clear();
 finalRopes.reserve(neededRopes);
 for (size_t cid = 0; cid < compNodes.size(); cid++) {
  int cNodes = (int)compNodes[cid].size();
  int cEdges = (int)compEdges[cid].size();
  if (cNodes <= targetDeg || ((targetDeg * cNodes) & 1) != 0 || cEdges < (targetDeg * cNodes) / 2) return false;
  int compBudget = (compNodes.size() > 1)
            ? max(15000, (int)((long long)perCaseBudget * cNodes / nodeCount))
            : perCaseBudget;
  unsigned int seed = (unsigned int)(caseIndex * 2654435761U) ^
            (unsigned int)(cid * 40503U) ^
            (unsigned int)(cNodes * 131 + cEdges * 17 + targetDeg);
  CompSolver solver(cNodes, targetDeg, compEdges[cid]);
  vector<Rope> localRopes;
  if (!solver.solve(localRopes, compBudget, seed)) return false;
  for (size_t i = 0; i < localRopes.size(); i++) {
   Rope gr;
   gr.length = localRopes[i].length;
   gr.firstNode = compNodes[cid][localRopes[i].firstNode] + 1;
   gr.midNode = (localRopes[i].length == 2) ? (compNodes[cid][localRopes[i].midNode] + 1) : -1;
   gr.lastNode = compNodes[cid][localRopes[i].lastNode] + 1;
   finalRopes.push_back(gr);
  }
 }
 return (int)finalRopes.size() == neededRopes;
}
int main() {
 FastInput input;
 FastOutput output;
 int testCount = 0;
 if (!input.readInt(testCount)) return 0;
 int perCaseBudget = (testCount > 10) ? max(28000, 1200000 / testCount) : 240000;
 vector<RawEdge> rawEdges;
 vector<Rope> finalRopes;
 for (int caseIndex = 1; caseIndex <= testCount; caseIndex++) {
  int nodeCount = 0, edgeCount = 0, targetDeg = 0;
  if (!input.readInt(nodeCount) || !input.readInt(edgeCount) || !input.readInt(targetDeg)) break;
  rawEdges.resize(edgeCount);
  for (int i = 0; i < edgeCount; i++) {
   int u = 0, v = 0;
   input.readInt(u);
   input.readInt(v);
   rawEdges[i].firstNode = u - 1;
   rawEdges[i].secondNode = v - 1;
  }
  bool solved = solveCase(caseIndex, nodeCount, edgeCount, targetDeg, rawEdges, perCaseBudget, finalRopes);
  output.writeLiteral("case ", 5);
  output.writeInt(caseIndex);
  if (solved) {
   output.writeLiteral(" YES\n", 5);
   for (size_t i = 0; i < finalRopes.size(); i++) {
    const Rope &r = finalRopes[i];
    if (r.length == 1) {
     output.writeLiteral("1 ", 2);
     output.writeInt(r.firstNode);
     output.writeChar(' ');
     output.writeInt(r.lastNode);
     output.writeChar('\n');
    } else {
     output.writeLiteral("2 ", 2);
     output.writeInt(r.firstNode);
     output.writeChar(' ');
     output.writeInt(r.midNode);
     output.writeChar(' ');
     output.writeInt(r.lastNode);
     output.writeChar('\n');
    }
   }
  } else {
   output.writeLiteral(" NO\n", 4);
  }
 }
 output.flush();
 return 0;
}
