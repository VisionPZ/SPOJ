#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using namespace std;

static constexpr int ReadChunkBytes = 1 << 20;
static constexpr int FlushBlockBytes = 1 << 18;
static constexpr int RadixBits = 12;
static constexpr int RadixBuckets = 1 << RadixBits;
static constexpr int RadixMask = RadixBuckets - 1;
static constexpr int64_t CostScale = 128;
static constexpr int64_t MaxMultiplier = 500000LL * CostScale;

static string inputData;
static size_t scanPos = 0;
static string outputBuffer;

static int vertexCount, rawEdgeCount, degreeBound, edgeCount;
static vector<int> edgeU, edgeV, edgeC;
static vector<uint64_t> hashKey;
static vector<int> hashVal;
static uint64_t hashMask = 0;

static vector<int> dsuParent, dsuSize;
static int radixCount[RadixBuckets];
static vector<int> radixTemp;

static vector<int> bestEdges;
static int64_t bestCost = 0;
static int bestMaxDeg = 0;
static bool hasBest = false;

static vector<int> adjHead, adjTo, adjNext, adjCost;

struct LctNode {
  int parent, leftChild, rightChild, maxNode;
  int32_t weight;
  uint8_t reversed;
};
static vector<LctNode> lctNodes;
static vector<int> lctStack, slotEdge;

static void loadInputBuffer() {
  string chunk(ReadChunkBytes, '\0');
  while (true) {
    size_t got = fread(&chunk[0], 1, ReadChunkBytes, stdin);
    if (got == 0) break;
    inputData.append(chunk.data(), got);
  }
}
static inline bool nextInt(int& value) {
  const size_t total = inputData.size();
  const char* data = inputData.data();
  while (scanPos < total && (unsigned char)data[scanPos] <= 32) scanPos++;
  if (scanPos >= total) return false;
  bool isNegative = false;
  if (data[scanPos] == '-') { isNegative = true; scanPos++; }
  else if (data[scanPos] == '+') scanPos++;
  int parsed = 0;
  while (scanPos < total && (unsigned char)data[scanPos] >= '0' && (unsigned char)data[scanPos] <= '9') {
    parsed = parsed * 10 + (data[scanPos++] - '0');
  }
  value = isNegative ? -parsed : parsed;
  return true;
}
static void flushOutput() {
  if (!outputBuffer.empty()) { fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout); outputBuffer.clear(); }
}
static inline void appendChar(char ch) {
  outputBuffer.push_back(ch);
  if (outputBuffer.size() >= FlushBlockBytes) flushOutput();
}
static void appendInt64(int64_t value) {
  char digits[24];
  int digitCount = 0;
  int64_t remaining = value;
  if (remaining == 0) digits[digitCount++] = '0';
  else {
    if (remaining < 0) { appendChar('-'); remaining = -remaining; }
    while (remaining > 0) {
      int64_t nextRemaining = remaining / 10;
      digits[digitCount++] = char('0' + (remaining - nextRemaining * 10));
      remaining = nextRemaining;
    }
  }
  for (int idx = digitCount - 1; idx >= 0; idx--) outputBuffer.push_back(digits[idx]);
  if (outputBuffer.size() >= FlushBlockBytes) flushOutput();
}

static inline uint64_t makeEdgeKey(int u, int v) {
  if (u > v) swap(u, v);
  return (uint64_t(u) << 16) | uint64_t(v);
}

static inline uint64_t hashEdgeKey(uint64_t key) {
  return (key ^ (key >> 30)) * 0xbf58476d1ce4e5b9ULL;
}

static inline int findEdgeIndex(int u, int v) {
  if (u == v) return 0;
  uint64_t key = makeEdgeKey(u, v);
  for (size_t slot = size_t(hashEdgeKey(key) & hashMask);; slot = (slot + 1) & size_t(hashMask)) {
    uint64_t storedKey = hashKey[slot];
    if (storedKey == 0) return 0;
    if (storedKey == key) return hashVal[slot];
  }
}
static inline void resetDsu() {
  for (int vertex = 1; vertex <= vertexCount; vertex++) { dsuParent[vertex] = vertex; dsuSize[vertex] = 1; }
}
static inline int findRoot(int vertex) {
  while (dsuParent[vertex] != vertex) { dsuParent[vertex] = dsuParent[dsuParent[vertex]]; vertex = dsuParent[vertex]; }
  return vertex;
}
static inline bool uniteVertices(int u, int v) {
  u = findRoot(u); v = findRoot(v);
  if (u == v) return false;
  if (dsuSize[u] < dsuSize[v]) swap(u, v);
  dsuParent[v] = u; dsuSize[u] += dsuSize[v];
  return true;
}

static void radixSortEdges(vector<int>& order, const vector<int64_t>& keys, int count) {
  if (count <= 1) return;
  if (count <= 64) {
    for (int i = 1; i < count; i++) {
      int edgeIndex = order[i], j = i - 1;
      int64_t edgeKey = keys[edgeIndex];
      while (j >= 0 && keys[order[j]] > edgeKey) { order[j + 1] = order[j]; j--; }
      order[j + 1] = edgeIndex;
    }
    return;
  }
  int64_t maxKey = 0;
  for (int i = 0; i < count; i++) maxKey = max(maxKey, keys[order[i]]);
  if (maxKey <= 0) return;
  int* src = order.data();
  int* dst = radixTemp.data();
  bool swapped = false;
  for (int shift = 0; (maxKey >> shift) > 0; shift += RadixBits) {
    memset(radixCount, 0, sizeof(radixCount));
    for (int i = 0; i < count; i++) radixCount[(keys[src[i]] >> shift) & RadixMask]++;
    int running = 0;
    for (int bucket = 0; bucket < RadixBuckets; bucket++) { int bucketSize = radixCount[bucket]; radixCount[bucket] = running; running += bucketSize; }
    for (int i = 0; i < count; i++) { int edgeIndex = src[i]; dst[radixCount[(keys[edgeIndex] >> shift) & RadixMask]++] = edgeIndex; }
    swap(src, dst);
    swapped = !swapped;
  }
  if (swapped) memcpy(order.data(), src, sizeof(int) * size_t(count));
}

static inline bool isBetterTree(int64_t costFirst, int degFirst, int64_t costSecond, int degSecond) {
  bool feasibleFirst = degFirst <= degreeBound, feasibleSecond = degSecond <= degreeBound;
  if (feasibleFirst != feasibleSecond) return feasibleFirst;
  return feasibleFirst ? (costFirst < costSecond || (costFirst == costSecond && degFirst < degSecond)) : (degFirst < degSecond || (degFirst == degSecond && costFirst < costSecond));
}
static void evaluateTree(const vector<int>& treeEdges, int64_t& outCost, int& outMaxDeg, vector<int>& degs) {
  fill(degs.begin() + 1, degs.begin() + vertexCount + 1, 0);
  int64_t totalCost = 0; int maxDeg = 0;
  for (int edgeIndex : treeEdges) { totalCost += edgeC[edgeIndex]; maxDeg = max(maxDeg, max(++degs[edgeU[edgeIndex]], ++degs[edgeV[edgeIndex]])); }
  outCost = totalCost; outMaxDeg = maxDeg;
}
static void updateCandidate(const vector<int>& treeEdges, int64_t cost, int maxDeg) {
  if (int(treeEdges.size()) != vertexCount - 1) return;
  if (!hasBest || isBetterTree(cost, maxDeg, bestCost, bestMaxDeg)) { bestEdges = treeEdges; bestCost = cost; bestMaxDeg = maxDeg; hasBest = true; }
}

static bool runKruskal(const vector<int>& order, int count, vector<int>& outEdges,
                       vector<int>& degs, int64_t& outCost, int& outMaxDeg,
                       int64_t& outLagSum, const vector<int64_t>& keys, int64_t& outMaxKey) {
  resetDsu();
  fill(degs.begin() + 1, degs.begin() + vertexCount + 1, 0);
  outEdges.clear();
  int64_t totalCost = 0, lagSum = 0, maxKey = 0;
  int maxDeg = 0, needEdges = vertexCount - 1;
  for (int i = 0; i < count; i++) {
    int edgeIndex = order[i];
    int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
    if (uniteVertices(u, v)) {
      outEdges.push_back(edgeIndex);
      totalCost += edgeC[edgeIndex];
      lagSum += keys[edgeIndex];
      maxKey = max(maxKey, keys[edgeIndex]);
      maxDeg = max(maxDeg, max(++degs[u], ++degs[v]));
      if (int(outEdges.size()) == needEdges) break;
    }
  }
  outCost = totalCost;
  outMaxDeg = maxDeg;
  outLagSum = lagSum;
  outMaxKey = maxKey;
  return int(outEdges.size()) == needEdges;
}

static bool runTwoStageDcKruskal(const vector<int>& order, int count, vector<int>& outEdges,
                                 vector<int>& degs, int64_t& outCost, int& outMaxDeg) {
  resetDsu();
  fill(degs.begin() + 1, degs.begin() + vertexCount + 1, 0);
  outEdges.clear();
  int64_t totalCost = 0;
  int maxDeg = 0, needEdges = vertexCount - 1;
  for (int extraCap = degreeBound; int(outEdges.size()) < needEdges && extraCap <= vertexCount;) {
    for (int i = 0; i < count; i++) {
      int edgeIndex = order[i];
      int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
      if (degs[u] >= extraCap || degs[v] >= extraCap) continue;
      if (findRoot(u) != findRoot(v)) {
        uniteVertices(u, v);
        outEdges.push_back(edgeIndex);
        totalCost += edgeC[edgeIndex];
        maxDeg = max(maxDeg, max(++degs[u], ++degs[v]));
        if (int(outEdges.size()) == needEdges) break;
      }
    }
    if (extraCap < degreeBound + 6) extraCap++;
    else if (extraCap < vertexCount) extraCap = min(vertexCount, extraCap * 2);
    else break;
  }
  outCost = totalCost;
  outMaxDeg = maxDeg;
  return int(outEdges.size()) == needEdges;
}

static void buildFullAdjacency(const vector<int>& costOrder) {
  if (!adjHead.empty()) return;
  adjHead.assign(vertexCount + 1, -1);
  adjTo.assign(2 * edgeCount + 4, 0);
  adjNext.assign(2 * edgeCount + 4, 0);
  adjCost.assign(2 * edgeCount + 4, 0);
  int ptr = 0;
  auto addDirected = [&](int from, int to, int cost) {
    adjTo[ptr] = to; adjCost[ptr] = cost; adjNext[ptr] = adjHead[from]; adjHead[from] = ptr++;
  };
  for (int i = edgeCount - 1; i >= 0; i--) {
    int edgeIndex = costOrder[i];
    addDirected(edgeU[edgeIndex], edgeV[edgeIndex], edgeC[edgeIndex]);
    addDirected(edgeV[edgeIndex], edgeU[edgeIndex], edgeC[edgeIndex]);
  }
}

static bool extractPathFromTree(const vector<int>& treeEdges, vector<int>& path) {
  int needEdges = vertexCount - 1;
  if (int(treeEdges.size()) != needEdges) return false;
  vector<int> head(vertexCount + 1, -1), to(2 * needEdges + 4, 0), nextPtr(2 * needEdges + 4, 0), deg(vertexCount + 1, 0);
  int ptr = 0;
  for (int edgeIndex : treeEdges) {
    int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
    to[ptr] = v;
    nextPtr[ptr] = head[u];
    head[u] = ptr++;
    to[ptr] = u;
    nextPtr[ptr] = head[v];
    head[v] = ptr++;
    if (++deg[u] > 2 || ++deg[v] > 2) return false;
  }
  int startVertex = 1;
  for (int v = 1; v <= vertexCount; v++) if (deg[v] == 1) { startVertex = v; break; }
  path.clear();
  path.reserve(vertexCount);
  int prevVertex = 0, currentVertex = startVertex;
  while (currentVertex != 0) {
    path.push_back(currentVertex);
    int nextVertex = 0;
    for (int edgePtr = head[currentVertex]; edgePtr != -1; edgePtr = nextPtr[edgePtr]) {
      if (to[edgePtr] != prevVertex) { nextVertex = to[edgePtr]; break; }
    }
    prevVertex = currentVertex; currentVertex = nextVertex;
  }
  return int(path.size()) == vertexCount;
}

static void reversePathRange(vector<int>& path, vector<int>& position, int leftIdx, int rightIdx) {
  while (leftIdx < rightIdx) {
    swap(path[leftIdx], path[rightIdx]);
    position[path[leftIdx]] = leftIdx;
    position[path[rightIdx]] = rightIdx;
    leftIdx++;
    rightIdx--;
  }
}

static bool buildStitchedHamiltonianPath(const vector<int>& edgeOrder, vector<int>& path) {
  vector<int> firstNeighbor(vertexCount + 1, 0), secondNeighbor(vertexCount + 1, 0);
  vector<int> deg(vertexCount + 1, 0), otherEnd(vertexCount + 1, 0);
  for (int v = 1; v <= vertexCount; v++) otherEnd[v] = v;
  auto linkNodes = [&](int u, int v) {
    (firstNeighbor[u] == 0 ? firstNeighbor[u] : secondNeighbor[u]) = v;
    (firstNeighbor[v] == 0 ? firstNeighbor[v] : secondNeighbor[v]) = u;
    deg[u]++; deg[v]++;
  };
  auto unlinkNodes = [&](int u, int v) {
    if (firstNeighbor[u] == v) firstNeighbor[u] = secondNeighbor[u];
    secondNeighbor[u] = 0;
    if (firstNeighbor[v] == u) firstNeighbor[v] = secondNeighbor[v];
    secondNeighbor[v] = 0;
    deg[u]--; deg[v]--;
  };
  int edgesAdded = 0;
  for (int edgeIndex : edgeOrder) {
    int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
    if (deg[u] >= 2 || deg[v] >= 2 || otherEnd[u] == v) continue;
    int endU = otherEnd[u], endV = otherEnd[v];
    linkNodes(u, v);
    otherEnd[endU] = endV;
    otherEnd[endV] = endU;
    if (++edgesAdded == vertexCount - 1) break;
  }
  int maxSteps = min(120, max(32, (vertexCount - 1 - edgesAdded) * 3));
  vector<int> compId(vertexCount + 1, 0), compEndA(vertexCount + 1, 0), compEndB(vertexCount + 1, 0), compSize(vertexCount + 1, 0);
  auto tracePath = [&](int startVertex, int markCompId, int* compLength) {
    int current = startVertex, previous = 0, length = 0;
    while (current != 0) {
      if (markCompId > 0) compId[current] = markCompId;
      else path.push_back(current);
      length++;
      int nextNode = (firstNeighbor[current] != previous) ? firstNeighbor[current] : secondNeighbor[current];
      previous = current;
      current = nextNode;
    }
    if (compLength != nullptr) *compLength = length;
    return previous;
  };
  auto rebuildComponents = [&]() {
    fill(compId.begin() + 1, compId.end(), 0);
    int compCount = 0;
    for (int v = 1; v <= vertexCount; v++) {
      if (compId[v] != 0 || deg[v] >= 2) continue;
      compCount++;
      int length = 0;
      compEndB[compCount] = tracePath(v, compCount, &length);
      compEndA[compCount] = v;
      compSize[compCount] = length;
    }
    return compCount;
  };
  for (int step = 0; step < maxSteps && edgesAdded < vertexCount - 1; step++) {
    int compCount = rebuildComponents();
    if (compCount <= 1) break;
    int bestU = 0, bestV = 0, bestCostVal = 1 << 30;
    for (int c = 1; c <= compCount; c++) {
      int ends[2] = {compEndA[c], compEndB[c]};
      int endCount = (ends[0] == ends[1]) ? 1 : 2;
      for (int ei = 0; ei < endCount; ei++) {
        int u = ends[ei];
        for (int ptr = adjHead[u]; ptr != -1; ptr = adjNext[ptr]) {
          if (adjCost[ptr] >= bestCostVal) break;
          int v = adjTo[ptr];
          if (deg[v] < 2 && compId[v] != compId[u]) {
            bestCostVal = adjCost[ptr];
            bestU = u;
            bestV = v;
            break;
          }
        }
      }
    }
    if (bestU != 0) {
      linkNodes(bestU, bestV);
      edgesAdded++;
      continue;
    }
    bool merged = false;
    int spliceTried = 0;
    for (int c = 1; c <= compCount && spliceTried < 8 && !merged; c++) {
      if (compSize[c] > vertexCount / 2 && compCount > 2) continue;
      spliceTried++;
      int startEnd = compEndA[c], finishEnd = compEndB[c];
      int bestX = 0, bestY = 0, bestDelta = 1 << 30;
      for (int ptr = adjHead[startEnd]; ptr != -1; ptr = adjNext[ptr]) {
        int nodeX = adjTo[ptr];
        if (compId[nodeX] == c) continue;
        int neighbors[2] = {firstNeighbor[nodeX], secondNeighbor[nodeX]};
        for (int ni = 0; ni < 2; ni++) {
          int nodeY = neighbors[ni];
          if (nodeY == 0) continue;
          int closingEdge = findEdgeIndex(finishEnd, nodeY);
          if (closingEdge != 0) {
            int delta = adjCost[ptr] + edgeC[closingEdge] - edgeC[findEdgeIndex(nodeX, nodeY)];
            if (delta < bestDelta) {
              bestDelta = delta;
              bestX = nodeX;
              bestY = nodeY;
            }
          }
        }
      }
      if (bestX != 0) {
        unlinkNodes(bestX, bestY);
        linkNodes(startEnd, bestX);
        linkNodes(finishEnd, bestY);
        edgesAdded++;
        merged = true;
      }
    }
    if (!merged) break;
  }
  if (edgesAdded != vertexCount - 1) return false;
  int startVertex = 1;
  for (int v = 1; v <= vertexCount; v++) {
    if (deg[v] == 1) { startVertex = v; break; }
  }
  path.clear();
  path.reserve(vertexCount);
  tracePath(startVertex, 0, nullptr);
  return int(path.size()) == vertexCount;
}

static bool buildHamiltonianPath(vector<int>& path, int startVertex) {
  vector<uint8_t> visited(vertexCount + 1, 0);
  vector<int> position(vertexCount + 1, -1), remainingDeg(vertexCount + 1, 0);
  for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
    remainingDeg[edgeU[edgeIndex]]++;
    remainingDeg[edgeV[edgeIndex]]++;
  }
  path.clear();
  path.reserve(vertexCount);
  auto appendVertex = [&](int vertex) {
    visited[vertex] = 1;
    position[vertex] = int(path.size());
    path.push_back(vertex);
    for (int ptr = adjHead[vertex]; ptr != -1; ptr = adjNext[ptr]) remainingDeg[adjTo[ptr]]--;
  };
  auto reverseRange = [&](int leftIdx, int rightIdx) { reversePathRange(path, position, leftIdx, rightIdx); };
  auto pickNext = [&](int endVertex) {
    int bestNext = 0, bestRem = 1 << 30, bestEdgeCost = 1 << 30, checked = 0;
    for (int ptr = adjHead[endVertex]; ptr != -1; ptr = adjNext[ptr]) {
      int neighbor = adjTo[ptr];
      if (!visited[neighbor]) {
        int rem = remainingDeg[neighbor];
        if (rem < bestRem || (rem == bestRem && adjCost[ptr] < bestEdgeCost)) {
          bestRem = rem;
          bestEdgeCost = adjCost[ptr];
          bestNext = neighbor;
        }
        if (++checked >= 24 && bestRem <= 2) break;
      }
    }
    return bestNext;
  };
  appendVertex(startVertex);
  while (int(path.size()) < vertexCount) {
    int pathLen = int(path.size());
    int nextVertex = pickNext(path.back());
    if (nextVertex != 0) {
      appendVertex(nextVertex);
      continue;
    }
    reverseRange(0, pathLen - 1);
    nextVertex = pickNext(path.back());
    if (nextVertex != 0) {
      appendVertex(nextVertex);
      continue;
    }
    bool rotated = false;
    for (int side = 0; side < 2 && !rotated; side++) {
      for (int ptr = adjHead[path.back()]; ptr != -1; ptr = adjNext[ptr]) {
        int pivotPos = position[adjTo[ptr]];
        if (pivotPos >= 0 && pivotPos < pathLen - 2 && remainingDeg[path[pivotPos + 1]] > 0) {
          reverseRange(pivotPos + 1, pathLen - 1);
          rotated = true;
          break;
        }
      }
      if (!rotated) reverseRange(0, pathLen - 1);
    }
    if (rotated) continue;
    bool spliced = false;
    for (int vertex = 1; vertex <= vertexCount && !spliced; vertex++) {
      if (visited[vertex]) continue;
      for (int ptr = adjHead[vertex]; ptr != -1; ptr = adjNext[ptr]) {
        int anchored = adjTo[ptr];
        if (!visited[anchored]) continue;
        int anchorPos = position[anchored];
        if (anchorPos + 1 < pathLen && findEdgeIndex(vertex, path[anchorPos + 1]) != 0) {
          visited[vertex] = 1;
          for (int q = adjHead[vertex]; q != -1; q = adjNext[q]) remainingDeg[adjTo[q]]--;
          path.insert(path.begin() + anchorPos + 1, vertex);
          for (int k = anchorPos + 1; k < int(path.size()); k++) position[path[k]] = k;
          spliced = true;
          break;
        }
      }
    }
    if (spliced) continue;
    int leftEnd = path.front(), rightEnd = path.back();
    bool reopened = false;
    auto reopenCycle = [&]() {
      for (int i = 0; i < pathLen; i++) {
        if (remainingDeg[path[i]] > 0) {
          rotate(path.begin(), path.begin() + ((i + 1) % pathLen), path.end());
          for (int k = 0; k < pathLen; k++) position[path[k]] = k;
          return true;
        }
      }
      return false;
    };
    if (findEdgeIndex(leftEnd, rightEnd) != 0) {
      reopened = reopenCycle();
    } else {
      for (int ptr = adjHead[leftEnd]; ptr != -1; ptr = adjNext[ptr]) {
        int pivotPos = position[adjTo[ptr]];
        if (pivotPos > 0 && pivotPos < pathLen - 1 && findEdgeIndex(path[pivotPos - 1], rightEnd) != 0) {
          reverseRange(pivotPos, pathLen - 1);
          reopened = reopenCycle();
          if (reopened) break;
        }
      }
    }
    if (!reopened) break;
  }
  return int(path.size()) == vertexCount;
}

static int64_t optimizeHamiltonianPath(vector<int>& path, vector<int>& outEdges, int maxMoves) {
  int pathLen = int(path.size());
  vector<int> position(vertexCount + 1, 0), edgeCostAt(pathLen - 1, 0);
  for (int i = 0; i < pathLen; i++) position[path[i]] = i;
  int maxPathEdge = 0;
  for (int i = 0; i + 1 < pathLen; i++) {
    edgeCostAt[i] = edgeC[findEdgeIndex(path[i], path[i + 1])];
    maxPathEdge = max(maxPathEdge, edgeCostAt[i]);
  }
  auto reverseSegment = [&](int leftIdx, int rightIdx) { reversePathRange(path, position, leftIdx, rightIdx); };
  auto reverseCosts = [&](int leftIdx, int rightIdx) {
    while (leftIdx < rightIdx) swap(edgeCostAt[leftIdx++], edgeCostAt[rightIdx--]);
  };
  vector<uint8_t> dontLook(vertexCount + 1, 0);
  int moves = 0, passes = 0, maxPasses = (vertexCount <= 2000) ? 80 : 40;
  bool progress = true;
  auto applyTwoOpt = [&](int leftPos, int rightPos, int newLeftCost, int newRightCost, int markA, int markB, int markC, int markD) {
    dontLook[markA] = dontLook[markB] = dontLook[markC] = dontLook[markD] = 0;
    reverseSegment(leftPos + 1, rightPos);
    reverseCosts(leftPos + 1, rightPos - 1);
    edgeCostAt[leftPos] = newLeftCost;
    if (rightPos + 1 < pathLen) edgeCostAt[rightPos] = newRightCost;
    progress = true; moves++;
  };
  while (progress && passes < maxPasses && moves < maxMoves) {
    progress = false;
    passes++;
    for (int i = 0; i < pathLen && moves < maxMoves; i++) {
      int u = path[i];
      if (dontLook[u]) continue;
      bool localImproved = false;
      int costCap = max(i > 0 ? edgeCostAt[i - 1] : 0, i + 1 < pathLen ? edgeCostAt[i] : 0) + maxPathEdge;
      for (int ptr = adjHead[u]; ptr != -1; ptr = adjNext[ptr]) {
        int cuv = adjCost[ptr];
        if (cuv >= costCap) break;
        int v = adjTo[ptr];
        int j = position[v];
        if (j == i + 1 || j == i - 1) continue;
        int lo = min(i, j), hi = max(i, j);
        if (hi == pathLen - 1 && cuv < edgeCostAt[lo]) {
          applyTwoOpt(lo, pathLen - 1, cuv, 0, path[lo], path[lo + 1], v, u);
          localImproved = true;
          break;
        }
        if (lo == 0 && cuv < edgeCostAt[hi - 1]) {
          dontLook[path[hi]] = dontLook[path[hi - 1]] = dontLook[v] = dontLook[u] = 0;
          reverseSegment(0, hi - 1);
          reverseCosts(0, hi - 2);
          edgeCostAt[hi - 1] = cuv;
          localImproved = progress = true;
          moves++;
          break;
        }
        if (j > i && j + 1 < pathLen) {
          int oldSum = edgeCostAt[i] + edgeCostAt[j];
          int pairEdge = (cuv < oldSum) ? findEdgeIndex(path[i + 1], path[j + 1]) : 0;
          if (pairEdge != 0 && cuv + edgeC[pairEdge] < oldSum) {
            applyTwoOpt(i, j, cuv, edgeC[pairEdge], path[i + 1], path[j + 1], u, v);
            localImproved = true;
            break;
          }
        } else if (j < i && j > 0) {
          int oldSum = edgeCostAt[j - 1] + edgeCostAt[i - 1];
          int pairEdge = (cuv < oldSum) ? findEdgeIndex(path[j - 1], path[i - 1]) : 0;
          if (pairEdge != 0 && cuv + edgeC[pairEdge] < oldSum) {
            applyTwoOpt(j - 1, i - 1, edgeC[pairEdge], cuv, path[j - 1], path[i - 1], u, v);
            localImproved = true;
            break;
          }
        }
      }
      if (!localImproved) dontLook[u] = 1;
    }
    maxPathEdge = 0;
    for (int k = 0; k + 1 < pathLen; k++) maxPathEdge = max(maxPathEdge, edgeCostAt[k]);
  }
  int orPasses = (vertexCount <= 2000) ? 8 : 3;
  for (int pass = 0; pass < orPasses && moves < maxMoves; pass++) {
    bool improved = false;
    for (int k = 1; k + 1 < pathLen && moves < maxMoves; k++) {
      int moved = path[k], prevVertex = path[k - 1], nextVertex = path[k + 1];
      int bridgeEdge = findEdgeIndex(prevVertex, nextVertex);
      if (bridgeEdge == 0) continue;
      int removeCost = edgeCostAt[k - 1] + edgeCostAt[k], bridgeCost = edgeC[bridgeEdge];
      int bestPos = -1, bestDelta = 0, checked = 0;
      for (int ptr = adjHead[moved]; ptr != -1 && checked < 24; ptr = adjNext[ptr]) {
        int target = adjTo[ptr];
        if (target == prevVertex || target == nextVertex) continue;
        checked++;
        int targetPos = position[target], toTarget = adjCost[ptr];
        if (targetPos == 0 && bridgeCost + toTarget - removeCost < bestDelta) {
          bestDelta = bridgeCost + toTarget - removeCost;
          bestPos = -2;
        } else if (targetPos == pathLen - 1 && bridgeCost + toTarget - removeCost < bestDelta) {
          bestDelta = bridgeCost + toTarget - removeCost;
          bestPos = -3;
        }
        if (targetPos + 1 < pathLen && targetPos != k - 1 && targetPos != k) {
          int otherEdge = findEdgeIndex(moved, path[targetPos + 1]);
          if (otherEdge != 0) {
            int delta = bridgeCost + toTarget + edgeC[otherEdge] - removeCost - edgeCostAt[targetPos];
            if (delta < bestDelta) {
              bestDelta = delta;
              bestPos = targetPos;
            }
          }
        }
      }
      if (bestPos != -1) {
        int dest = (bestPos == -2) ? 0 : (bestPos == -3 ? pathLen - 1 : (bestPos < k ? bestPos + 1 : bestPos));
        if (dest < k) {
          for (int t = k; t > dest; t--) {
            path[t] = path[t - 1];
            position[path[t]] = t;
          }
        } else {
          for (int t = k; t < dest; t++) {
            path[t] = path[t + 1];
            position[path[t]] = t;
          }
        }
        path[dest] = moved;
        position[moved] = dest;
        for (int t = max(0, min(k, dest) - 1); t <= min(pathLen - 2, max(k, dest) + 1); t++) {
          edgeCostAt[t] = edgeC[findEdgeIndex(path[t], path[t + 1])];
        }
        improved = true;
        moves++;
      }
    }
    if (!improved) break;
  }
  outEdges.clear();
  outEdges.reserve(pathLen - 1);
  int64_t totalCost = 0;
  for (int i = 0; i + 1 < pathLen; i++) {
    int edgeIndex = findEdgeIndex(path[i], path[i + 1]);
    outEdges.push_back(edgeIndex);
    totalCost += edgeC[edgeIndex];
  }
  return totalCost;
}

static bool repairTreeFast(vector<int>& treeEdges, int64_t& outCost, int& outMaxDeg,
                           const vector<int>& candEdges, int candCount, int targetDeg,
                           int maxSteps, bool allowFullFallback) {
  int needEdges = vertexCount - 1;
  if (int(treeEdges.size()) != needEdges) return false;
  vector<int> head(vertexCount + 1, -1), to(2 * needEdges + 4, 0), nextPtr(2 * needEdges + 4, 0), edgeIds(2 * needEdges + 4, 0);
  vector<int> deg(vertexCount + 1, 0), treeSlot(edgeCount + 1, -1), comp(vertexCount + 1, -1), compEdge(vertexCount + 2, 0), queue(vertexCount + 2, 0);
  vector<uint8_t> inTree(edgeCount + 1, 0);
  int ptr = 0;
  for (int slot = 0; slot < needEdges; slot++) {
    int edgeIndex = treeEdges[slot];
    inTree[edgeIndex] = 1;
    treeSlot[edgeIndex] = slot;
    deg[edgeU[edgeIndex]]++;
    deg[edgeV[edgeIndex]]++;
  }
  auto addUndirected = [&](int u, int v, int edgeIndex) {
    to[ptr] = v; edgeIds[ptr] = edgeIndex; nextPtr[ptr] = head[u]; head[u] = ptr++;
    to[ptr] = u; edgeIds[ptr] = edgeIndex; nextPtr[ptr] = head[v]; head[v] = ptr++;
  };
  auto rebuildAdjacency = [&]() {
    fill(head.begin() + 1, head.end(), -1);
    ptr = 0;
    for (int slot = 0; slot < needEdges; slot++) {
      int edgeIndex = treeEdges[slot];
      addUndirected(edgeU[edgeIndex], edgeV[edgeIndex], edgeIndex);
    }
  };
  vector<int> badVertices;
  for (int step = 0; step < maxSteps; step++) {
    badVertices.clear();
    for (int v = 1; v <= vertexCount; v++) {
      if (deg[v] > targetDeg) badVertices.push_back(v);
    }
    if (badVertices.empty()) break;
    rebuildAdjacency();
    int targetVertex = badVertices[0];
    for (int candidate : badVertices) {
      if (deg[candidate] > deg[targetVertex]) targetVertex = candidate;
    }
    fill(comp.begin() + 1, comp.end(), -1);
    comp[targetVertex] = -2;
    int compId = 0;
    for (int ptr = head[targetVertex]; ptr != -1; ptr = nextPtr[ptr]) {
      compEdge[compId] = edgeIds[ptr];
      int qHead = 0, qTail = 0;
      comp[to[ptr]] = compId;
      queue[qTail++] = to[ptr];
      while (qHead < qTail) {
        int current = queue[qHead++];
        for (int inner = head[current]; inner != -1; inner = nextPtr[inner]) {
          if (comp[to[inner]] == -1) {
            comp[to[inner]] = compId;
            queue[qTail++] = to[inner];
          }
        }
      }
      compId++;
    }
    int bestAdd = 0, bestRem = 0, bestTier = 3;
    int64_t bestDelta = 1LL << 60;
    auto considerEdge = [&](int edgeIndex) {
      if (inTree[edgeIndex]) return;
      int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
      if (u == targetVertex || v == targetVertex) return;
      int compU = comp[u], compV = comp[v];
      if (compU == compV || compU < 0 || compV < 0) return;
      int tier = (deg[u] < targetDeg && deg[v] < targetDeg) ? 0 : ((deg[u] < deg[targetVertex] - 1 && deg[v] < deg[targetVertex] - 1) ? 1 : 2);
      if (tier >= 2 || tier > bestTier) return;
      int remEdge = (edgeC[compEdge[compU]] >= edgeC[compEdge[compV]]) ? compEdge[compU] : compEdge[compV];
      int64_t delta = int64_t(edgeC[edgeIndex]) - int64_t(edgeC[remEdge]);
      if (tier < bestTier || delta < bestDelta) {
        bestTier = tier;
        bestDelta = delta;
        bestAdd = edgeIndex;
        bestRem = remEdge;
      }
    };
    for (int i = 0; i < candCount; i++) considerEdge(candEdges[i]);
    if (allowFullFallback && (bestAdd == 0 || bestTier > 0)) {
      for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) considerEdge(edgeIndex);
    }
    if (bestAdd == 0) break;
    int slot = treeSlot[bestRem];
    treeEdges[slot] = bestAdd;
    treeSlot[bestRem] = -1; treeSlot[bestAdd] = slot;
    inTree[bestRem] = 0; inTree[bestAdd] = 1;
    deg[edgeU[bestRem]]--; deg[edgeV[bestRem]]--;
    deg[edgeU[bestAdd]]++; deg[edgeV[bestAdd]]++;
  }
  evaluateTree(treeEdges, outCost, outMaxDeg, deg);
  return outMaxDeg <= targetDeg;
}

static inline bool isLctRoot(int node) {
  int parentNode = lctNodes[node].parent;
  return parentNode == 0 || (lctNodes[parentNode].leftChild != node && lctNodes[parentNode].rightChild != node);
}
static inline void applyReverse(int node) {
  if (node != 0) { lctNodes[node].reversed ^= 1; swap(lctNodes[node].leftChild, lctNodes[node].rightChild); }
}
static inline void pushDown(int node) {
  if (lctNodes[node].reversed != 0) { applyReverse(lctNodes[node].leftChild); applyReverse(lctNodes[node].rightChild); lctNodes[node].reversed = 0; }
}
static inline void pullUp(int node) {
  int bestNode = node;
  int32_t bestWeight = lctNodes[node].weight;
  int leftNode = lctNodes[node].leftChild;
  if (leftNode != 0 && lctNodes[lctNodes[leftNode].maxNode].weight > bestWeight) { bestNode = lctNodes[leftNode].maxNode; bestWeight = lctNodes[bestNode].weight; }
  int rightNode = lctNodes[node].rightChild;
  if (rightNode != 0 && lctNodes[lctNodes[rightNode].maxNode].weight > bestWeight) bestNode = lctNodes[rightNode].maxNode;
  lctNodes[node].maxNode = bestNode;
}
static inline void rotateLct(int node) {
  int parentNode = lctNodes[node].parent, grandNode = lctNodes[parentNode].parent;
  bool isRight = (lctNodes[parentNode].rightChild == node);
  if (!isLctRoot(parentNode)) (lctNodes[grandNode].leftChild == parentNode ? lctNodes[grandNode].leftChild : lctNodes[grandNode].rightChild) = node;
  int moved = isRight ? lctNodes[node].leftChild : lctNodes[node].rightChild;
  if (isRight) { lctNodes[node].leftChild = parentNode; lctNodes[parentNode].rightChild = moved; }
  else { lctNodes[node].rightChild = parentNode; lctNodes[parentNode].leftChild = moved; }
  if (moved != 0) lctNodes[moved].parent = parentNode;
  lctNodes[parentNode].parent = node; lctNodes[node].parent = grandNode;
  pullUp(parentNode); pullUp(node);
}
static void splayLct(int node) {
  int top = 0, current = node;
  lctStack[top++] = current;
  while (!isLctRoot(current)) lctStack[top++] = (current = lctNodes[current].parent);
  while (top > 0) pushDown(lctStack[--top]);
  while (!isLctRoot(node)) {
    int parentNode = lctNodes[node].parent;
    if (!isLctRoot(parentNode)) {
      int grandNode = lctNodes[parentNode].parent;
      rotateLct((lctNodes[parentNode].leftChild == node) == (lctNodes[grandNode].leftChild == parentNode) ? parentNode : node);
    }
    rotateLct(node);
  }
}
static void accessLct(int node) {
  int lastNode = 0, current = node;
  while (current != 0) { splayLct(current); lctNodes[current].rightChild = lastNode; pullUp(current); lastNode = current; current = lctNodes[current].parent; }
  splayLct(node);
}
static inline void makeRootLct(int node) { accessLct(node); applyReverse(node); }
static inline void linkLct(int firstNode, int secondNode) { makeRootLct(firstNode); lctNodes[firstNode].parent = secondNode; }
static inline void cutLct(int firstNode, int secondNode) { makeRootLct(firstNode); accessLct(secondNode); lctNodes[secondNode].leftChild = 0; lctNodes[firstNode].parent = 0; pullUp(secondNode); }
static int queryMaxEdgeNode(int u, int v) { makeRootLct(u); accessLct(v); return lctNodes[v].maxNode; }
static int queryFirstEdgeNode(int u, int v) {
  makeRootLct(u); accessLct(v); splayLct(u); pushDown(u);
  int current = lctNodes[u].rightChild;
  while (true) { pushDown(current); if (lctNodes[current].leftChild == 0) return current; current = lctNodes[current].leftChild; }
}

static void initLct(const vector<int>& treeEdges) {
  int totalNodes = vertexCount + int(treeEdges.size());
  lctNodes.assign(totalNodes + 1, {0, 0, 0, 0, 0, 0});
  lctStack.assign(totalNodes + 2, 0);
  slotEdge.assign(treeEdges.size(), 0);
  for (int v = 1; v <= vertexCount; v++) { lctNodes[v].weight = -1; lctNodes[v].maxNode = v; }
  for (int slot = 0; slot < int(treeEdges.size()); slot++) {
    int edgeIndex = treeEdges[slot], edgeNode = vertexCount + 1 + slot;
    slotEdge[slot] = edgeIndex;
    lctNodes[edgeNode].weight = edgeC[edgeIndex];
    lctNodes[edgeNode].maxNode = edgeNode;
    linkLct(edgeU[edgeIndex], edgeNode); linkLct(edgeNode, edgeV[edgeIndex]);
  }
}

static void swapTreeEdge(int outNode, int newEdge, vector<uint8_t>& inTree, vector<int>& degs) {
  int slot = outNode - vertexCount - 1;
  int oldEdge = slotEdge[slot];
  int oldU = edgeU[oldEdge], oldV = edgeV[oldEdge];
  int newU = edgeU[newEdge], newV = edgeV[newEdge];
  cutLct(oldU, outNode); cutLct(outNode, oldV);
  lctNodes[outNode] = {0, 0, 0, outNode, edgeC[newEdge], 0};
  slotEdge[slot] = newEdge;
  linkLct(newU, outNode); linkLct(outNode, newV);
  inTree[oldEdge] = 0; inTree[newEdge] = 1;
  degs[oldU]--; degs[oldV]--; degs[newU]++; degs[newV]++;
}

static void polishWithLct(const vector<int>& candOrder, int candCount, vector<int>& treeEdges,
                          int64_t& outCost, int& outMaxDeg, int degLimit, int maxPasses) {
  int needEdges = vertexCount - 1;
  if (needEdges <= 1) return;
  initLct(treeEdges);
  vector<uint8_t> inTree(edgeCount + 1, 0);
  vector<int> degs(vertexCount + 1, 0);
  for (int slot = 0; slot < needEdges; slot++) {
    int edgeIndex = treeEdges[slot];
    inTree[edgeIndex] = 1;
    degs[edgeU[edgeIndex]]++;
    degs[edgeV[edgeIndex]]++;
  }
  for (int pass = 0; pass < maxPasses; pass++) {
    bool improved = false;
    int maxTreeCost = 0;
    for (int slot = 0; slot < needEdges; slot++) maxTreeCost = max(maxTreeCost, edgeC[slotEdge[slot]]);
    for (int i = 0; i < candCount; i++) {
      int edgeIndex = candOrder[i];
      if (inTree[edgeIndex]) continue;
      int cost = edgeC[edgeIndex];
      if (cost >= maxTreeCost) break;
      int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
      if (degs[u] >= degLimit && degs[v] >= degLimit) continue;
      int outNode = (degs[u] >= degLimit) ? queryFirstEdgeNode(u, v) : ((degs[v] >= degLimit) ? queryFirstEdgeNode(v, u) : queryMaxEdgeNode(u, v));
      if (outNode > vertexCount && cost < edgeC[slotEdge[outNode - vertexCount - 1]]) {
        swapTreeEdge(outNode, edgeIndex, inTree, degs);
        improved = true;
      }
    }
    if (!improved) break;
  }
  for (int slot = 0; slot < needEdges; slot++) treeEdges[slot] = slotEdge[slot];
  evaluateTree(treeEdges, outCost, outMaxDeg, degs);
}

int main() {
  loadInputBuffer();
  if (!nextInt(vertexCount)) return 0;
  nextInt(rawEdgeCount);
  nextInt(degreeBound);

  if (vertexCount <= 1) {
    appendInt64(0); appendChar(' '); appendInt64(0); appendChar('\n');
    flushOutput();
    return 0;
  }

  size_t tableCap = 16;
  while (tableCap < size_t(rawEdgeCount) * 2 + 16) tableCap <<= 1;
  hashMask = uint64_t(tableCap - 1);
  hashKey.assign(tableCap, 0);
  hashVal.assign(tableCap, 0);
  edgeU.assign(rawEdgeCount + 1, 0);
  edgeV.assign(rawEdgeCount + 1, 0);
  edgeC.assign(rawEdgeCount + 1, 0);
  edgeCount = 0;

  for (int i = 0; i < rawEdgeCount; i++) {
    int u = 0, v = 0, cost = 0;
    if (!nextInt(u) || !nextInt(v) || !nextInt(cost)) break;
    if (u == v || u < 1 || u > vertexCount || v < 1 || v > vertexCount) continue;
    uint64_t key = makeEdgeKey(u, v);
    size_t slot = size_t(hashEdgeKey(key) & hashMask);
    while (true) {
      uint64_t storedKey = hashKey[slot];
      if (storedKey == 0) { edgeCount++; edgeU[edgeCount] = u; edgeV[edgeCount] = v; edgeC[edgeCount] = cost; hashKey[slot] = key; hashVal[slot] = edgeCount; break; }
      if (storedKey == key) { int idx = hashVal[slot]; if (cost < edgeC[idx]) { edgeC[idx] = cost; edgeU[idx] = u; edgeV[idx] = v; } break; }
      slot = (slot + 1) & size_t(hashMask);
    }
  }

  dsuParent.assign(vertexCount + 1, 0);
  dsuSize.assign(vertexCount + 1, 0);
  radixTemp.assign(edgeCount + 4, 0);

  vector<int> costOrder(edgeCount);
  vector<int64_t> keys(edgeCount + 1, 0);
  for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
    costOrder[edgeIndex - 1] = edgeIndex;
    keys[edgeIndex] = edgeC[edgeIndex];
  }
  radixSortEdges(costOrder, keys, edgeCount);

  vector<int> mstEdges, mstDeg(vertexCount + 1, 0);
  int64_t mstCost = 0, unusedLag = 0, unusedMaxKey = 0;
  int mstMaxDeg = 0;
  runKruskal(costOrder, edgeCount, mstEdges, mstDeg, mstCost, mstMaxDeg, unusedLag, keys, unusedMaxKey);
  updateCandidate(mstEdges, mstCost, mstMaxDeg);

  int64_t bestExactCeilLb = mstCost;

  if (mstMaxDeg > degreeBound && vertexCount >= 3) {
    int kPerVertex = max(6, min(12, degreeBound + 6));
    vector<int> perVertexCount(vertexCount + 1, 0);
    vector<uint8_t> inWork(edgeCount + 1, 0);
    vector<int> workSet;
    workSet.reserve(min(edgeCount, vertexCount * (kPerVertex + 2)));
    auto addToWork = [&](int edgeIndex) {
      if (!inWork[edgeIndex]) {
        inWork[edgeIndex] = 1;
        workSet.push_back(edgeIndex);
      }
    };
    for (int edgeIndex : mstEdges) addToWork(edgeIndex);
    for (int edgeIndex : costOrder) {
      int u = edgeU[edgeIndex], v = edgeV[edgeIndex];
      if (perVertexCount[u] < kPerVertex || perVertexCount[v] < kPerVertex) {
        addToWork(edgeIndex);
        perVertexCount[u]++;
        perVertexCount[v]++;
      }
    }

    vector<int> dcEdges, dcDeg(vertexCount + 1, 0);
    int64_t dcCost = 0;
    int dcMaxDeg = 0;
    if (runTwoStageDcKruskal(costOrder, edgeCount, dcEdges, dcDeg, dcCost, dcMaxDeg)) {
      updateCandidate(dcEdges, dcCost, dcMaxDeg);
    }

    vector<int64_t> costScaled(edgeCount + 1, 0);
    int64_t sumEdgeCost = 0;
    for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
      costScaled[edgeIndex] = int64_t(edgeC[edgeIndex]) * CostScale;
      sumEdgeCost += edgeC[edgeIndex];
    }
    int64_t avgCost = max<int64_t>(1, sumEdgeCost / max(1, edgeCount));

    vector<double> lam(vertexCount + 1, 0.0), direction(vertexCount + 1, 0.0);
    vector<int64_t> bestLamInt(vertexCount + 1, 0), lamInt(vertexCount + 1, 0);
    vector<int> bestLagTree, curTree, curDeg(vertexCount + 1, 0), workOrder, violating, mergeOrder;
    violating.reserve(edgeCount);
    mergeOrder.reserve(edgeCount);
    int64_t bestLagObj = mstCost * CostScale;

    int maxLagIter = (edgeCount <= 15000) ? 450 : (edgeCount <= 50000 ? 280 : 210);
    int priceEvery = (edgeCount <= 20000) ? 10 : 14;
    double stepScale = 2.0;
    int staleCount = 0, minExcessTried = vertexCount * 2;
    int maxWorkCap = min(edgeCount, 30000), pruneTarget = min(edgeCount, 20000);

    auto fillReducedKeys = [&](const vector<int>& edges, const vector<int64_t>& lambdas) {
      for (int edgeIndex : edges) {
        keys[edgeIndex] = costScaled[edgeIndex] + lambdas[edgeU[edgeIndex]] + lambdas[edgeV[edgeIndex]];
      }
    };
    auto fillAllReducedKeys = [&](const vector<int64_t>& lambdas) {
      for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
        keys[edgeIndex] = costScaled[edgeIndex] + lambdas[edgeU[edgeIndex]] + lambdas[edgeV[edgeIndex]];
      }
    };
    for (int iter = 0; iter < maxLagIter; iter++) {
      int64_t sumLam = 0;
      for (int v = 1; v <= vertexCount; v++) {
        int64_t rounded = max<int64_t>(0, min<int64_t>(MaxMultiplier, int64_t(lam[v] + 0.5)));
        lamInt[v] = rounded;
        sumLam += rounded;
      }
      workOrder = workSet;
      fillReducedKeys(workOrder, lamInt);
      radixSortEdges(workOrder, keys, int(workOrder.size()));

      int64_t realCost = 0, lagSum = 0, maxTreeRc = 0;
      int maxDeg = 0;
      bool spanned = runKruskal(workOrder, int(workOrder.size()), curTree, curDeg, realCost, maxDeg, lagSum, keys, maxTreeRc);

      bool doPrice = (!spanned) || (iter <= 1) || (iter % priceEvery == 0) || (iter == maxLagIter - 1);
      bool exactGlobal = false;
      if (doPrice) {
        violating.clear();
        if (spanned) {
          for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
            if (inWork[edgeIndex]) continue;
            int64_t reducedCost = costScaled[edgeIndex] + lamInt[edgeU[edgeIndex]] + lamInt[edgeV[edgeIndex]];
            if (reducedCost < maxTreeRc) {
              keys[edgeIndex] = reducedCost;
              violating.push_back(edgeIndex);
            }
          }
        }
        if (!spanned || !violating.empty()) {
          if (spanned && int(violating.size()) <= 18000) {
            mergeOrder = curTree;
            mergeOrder.insert(mergeOrder.end(), violating.begin(), violating.end());
          } else {
            mergeOrder = costOrder;
            fillAllReducedKeys(lamInt);
          }
          radixSortEdges(mergeOrder, keys, int(mergeOrder.size()));
          runKruskal(mergeOrder, int(mergeOrder.size()), curTree, curDeg, realCost, maxDeg, lagSum, keys, maxTreeRc);
          for (int edgeIndex : curTree) addToWork(edgeIndex);
        }
        exactGlobal = true;
      }

      if (int(workSet.size()) > maxWorkCap) {
        vector<int> pruneOrder = workSet;
        fillReducedKeys(pruneOrder, lamInt);
        radixSortEdges(pruneOrder, keys, int(pruneOrder.size()));
        workSet.clear();
        fill(inWork.begin() + 1, inWork.begin() + edgeCount + 1, 0);
        for (int edgeIndex : curTree) addToWork(edgeIndex);
        for (int edgeIndex : pruneOrder) {
          if (int(workSet.size()) >= pruneTarget) break;
          addToWork(edgeIndex);
        }
      }

      int64_t lagObj = lagSum - int64_t(degreeBound) * sumLam;
      if (exactGlobal) {
        int64_t ceilLb = (lagObj >= 0) ? (lagObj + CostScale - 1) / CostScale : lagObj / CostScale;
        if (ceilLb > bestExactCeilLb) bestExactCeilLb = ceilLb;
      }
      updateCandidate(curTree, realCost, maxDeg);

      int excess = 0;
      for (int v = 1; v <= vertexCount; v++) {
        if (curDeg[v] > degreeBound) excess += curDeg[v] - degreeBound;
      }
      if (lagObj > bestLagObj && (exactGlobal || iter > 2)) {
        bestLagObj = lagObj;
        if (exactGlobal) bestLamInt = lamInt;
        bestLagTree = curTree;
        staleCount = 0;
      } else if (++staleCount >= 10) {
        stepScale *= 0.65;
        staleCount = 0;
      }
      if (bestMaxDeg <= degreeBound && bestCost <= bestExactCeilLb) break;

      if (maxDeg > degreeBound && (excess < minExcessTried || (iter % 20 == 0 && excess <= 40))) {
        minExcessTried = min(minExcessTried, excess);
        if (runTwoStageDcKruskal(workOrder, int(workOrder.size()), dcEdges, dcDeg, dcCost, dcMaxDeg)) {
          updateCandidate(dcEdges, dcCost, dcMaxDeg);
        }
        if (excess <= 16 && excess > 0) {
          vector<int> repTree = curTree;
          int64_t repCost = 0;
          int repMaxDeg = 0;
          repairTreeFast(repTree, repCost, repMaxDeg, workSet, int(workSet.size()), degreeBound, excess + 6, false);
          updateCandidate(repTree, repCost, repMaxDeg);
        }
      }

      double norm2 = 0.0, gDotD = 0.0, dNorm2 = 0.0;
      for (int v = 1; v <= vertexCount; v++) {
        double grad = double(curDeg[v] - degreeBound);
        norm2 += grad * grad;
        gDotD += grad * direction[v];
        dNorm2 += direction[v] * direction[v];
      }
      if (norm2 < 1e-9) {
        if (!exactGlobal) continue;
        break;
      }
      double beta = (dNorm2 > 1e-9 && gDotD < 0.0) ? (-1.2 * gDotD / dNorm2) : 0.0;
      double nextDNorm2 = 0.0;
      for (int v = 1; v <= vertexCount; v++) {
        direction[v] = double(curDeg[v] - degreeBound) + beta * direction[v];
        nextDNorm2 += direction[v] * direction[v];
      }
      if (nextDNorm2 < 1e-9) break;
      double lagRef = double(lagObj) / double(CostScale);
      double bestLagRef = double(bestLagObj) / double(CostScale);
      double ubTarget = (bestMaxDeg <= degreeBound && double(bestCost) <= max(lagRef, bestLagRef) * 1.25)
                            ? (double(bestCost) * 1.0005)
                            : max(double(mstCost) * 1.6, lagRef * 1.08);
      double gap = max(double(max<int64_t>(8, avgCost)), ubTarget - lagRef) * double(CostScale);
      double stepSize = stepScale * gap / nextDNorm2;
      for (int v = 1; v <= vertexCount; v++) {
        lam[v] = max(0.0, min(double(MaxMultiplier), lam[v] + stepSize * direction[v]));
      }
      if (stepScale < 0.002) break;
    }

    if (bestCost > bestExactCeilLb || bestMaxDeg > degreeBound) {
      vector<int> bestOrder = workSet;
      fillReducedKeys(bestOrder, bestLamInt);
      radixSortEdges(bestOrder, keys, int(bestOrder.size()));
      if (runTwoStageDcKruskal(bestOrder, int(bestOrder.size()), dcEdges, dcDeg, dcCost, dcMaxDeg)) {
        updateCandidate(dcEdges, dcCost, dcMaxDeg);
      }
    }

    if (!bestLagTree.empty() && (bestMaxDeg > degreeBound || bestCost > bestExactCeilLb)) {
      vector<int> repTree = bestLagTree;
      int64_t repCost = 0;
      int repMaxDeg = 0;
      repairTreeFast(repTree, repCost, repMaxDeg, workSet, int(workSet.size()), degreeBound, (edgeCount <= 20000) ? 160 : 60, true);
      updateCandidate(repTree, repCost, repMaxDeg);
    }

    if (degreeBound == 2) {
      buildFullAdjacency(costOrder);
      vector<int> path, pathEdges;
      int moveCap = (edgeCount <= 30000) ? 16000 : 24000;
      if (bestMaxDeg == 2 && extractPathFromTree(bestEdges, path)) {
        int64_t pathCost = optimizeHamiltonianPath(path, pathEdges, moveCap);
        updateCandidate(pathEdges, pathCost, 2);
      }
      for (int mode = 0; mode < 2; mode++) {
        if (bestMaxDeg <= 2 && bestCost <= bestExactCeilLb + bestExactCeilLb / 50) break;
        vector<int> stitchOrder = costOrder;
        if (mode == 1) {
          fillAllReducedKeys(bestLamInt);
          radixSortEdges(stitchOrder, keys, edgeCount);
        }
        if (buildStitchedHamiltonianPath(stitchOrder, path)) {
          int64_t pathCost = optimizeHamiltonianPath(path, pathEdges, moveCap);
          updateCandidate(pathEdges, pathCost, 2);
        }
      }
      if (bestMaxDeg > 2) {
        int bestStart = 1;
        vector<int> graphDeg(vertexCount + 1, 0);
        for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) { graphDeg[edgeU[edgeIndex]]++; graphDeg[edgeV[edgeIndex]]++; }
        for (int v = 2; v <= vertexCount; v++) if (graphDeg[v] < graphDeg[bestStart]) bestStart = v;
        int starts[3] = {bestStart, 1, vertexCount};
        for (int sIdx = 0; sIdx < 3; sIdx++) {
          if (sIdx > 0 && starts[sIdx] == starts[0]) continue;
          if (buildHamiltonianPath(path, starts[sIdx])) {
            int64_t pathCost = optimizeHamiltonianPath(path, pathEdges, moveCap);
            updateCandidate(pathEdges, pathCost, 2);
            break;
          }
        }
      }
    } else {
      if (bestMaxDeg > degreeBound) {
        vector<int> repTree = bestEdges;
        int64_t repCost = 0;
        int repMaxDeg = 0;
        repairTreeFast(repTree, repCost, repMaxDeg, workSet, int(workSet.size()), degreeBound, 100, true);
        updateCandidate(repTree, repCost, repMaxDeg);
      }
      if (bestCost > bestExactCeilLb) {
        int polishLimit = (bestMaxDeg <= degreeBound) ? degreeBound : bestMaxDeg;
        vector<int> workSorted = workSet;
        for (int edgeIndex : workSorted) keys[edgeIndex] = edgeC[edgeIndex];
        radixSortEdges(workSorted, keys, int(workSorted.size()));
        polishWithLct(workSorted, int(workSorted.size()), bestEdges, bestCost, bestMaxDeg, polishLimit, (edgeCount <= 30000) ? 16 : 8);
      }
    }
  }

  vector<int> finalDegs(vertexCount + 1, 0);
  evaluateTree(bestEdges, bestCost, bestMaxDeg, finalDegs);
  appendInt64(bestCost); appendChar(' '); appendInt64(bestMaxDeg); appendChar('\n');
  for (int edgeIndex : bestEdges) {
    appendInt64(edgeU[edgeIndex]); appendChar(' '); appendInt64(edgeV[edgeIndex]); appendChar('\n');
  }
  flushOutput();
  return 0;
}
