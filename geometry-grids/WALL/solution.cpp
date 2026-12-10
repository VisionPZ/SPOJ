#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

using namespace std;

static constexpr size_t ioBufferSize = 1 << 17;
static char readBuffer[ioBufferSize];
static size_t readPos = 0;
static size_t readLen = 0;

static inline char nextChar() {
  if (readPos >= readLen) {
    readLen = fread(readBuffer, 1, ioBufferSize, stdin);
    readPos = 0;
    if (readLen == 0) {
      return '\0';
    }
  }
  return readBuffer[readPos++];
}

static inline int nextInt() {
  char ch = nextChar();
  while (ch != '\0' && ch != '-' && (ch < '0' || ch > '9')) {
    ch = nextChar();
  }
  bool negative = false;
  if (ch == '-') {
    negative = true;
    ch = nextChar();
  }
  int value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = nextChar();
  }
  return negative ? -value : value;
}

struct GainPair {
  double wallLength;
  int64_t extraDoubleArea;
};

static inline bool comparePairs(const GainPair& left, const GainPair& right) {
  if (left.wallLength != right.wallLength) {
    return left.wallLength < right.wallLength;
  }
  return left.extraDoubleArea > right.extraDoubleArea;
}

static void prunePairs(vector<GainPair>& candidates, vector<GainPair>& target) {
  sort(candidates.begin(), candidates.end(), comparePairs);
  target.clear();
  int64_t bestSoFar = -1;
  for (const GainPair& candidate : candidates) {
    if (candidate.extraDoubleArea > bestSoFar) {
      target.push_back(candidate);
      bestSoFar = candidate.extraDoubleArea;
    }
  }
}

static inline int64_t orientationValue(int64_t ax, int64_t ay, int64_t bx, int64_t by,
                                       int64_t cx, int64_t cy) {
  return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
}

static bool validExteriorChord(const int* xs, const int* ys, int count, int64_t gain,
                               int start, int end) {
  if (gain <= 0) {
    return false;
  }
  int firstVertex = start % count;
  int secondVertex = end % count;
  int64_t ax = xs[start];
  int64_t ay = ys[start];
  int64_t bx = xs[end];
  int64_t by = ys[end];

  for (int k = 0; k < count; ++k) {
    if (k == firstVertex || k == secondVertex) {
      continue;
    }
    int64_t px = xs[k];
    int64_t py = ys[k];
    if (orientationValue(ax, ay, bx, by, px, py) == 0 &&
        px >= min(ax, bx) && px <= max(ax, bx) &&
        py >= min(ay, by) && py <= max(ay, by)) {
      return false;
    }
  }

  for (int k = 0; k < count; ++k) {
    int next = (k + 1) % count;
    if (k == firstVertex || k == secondVertex ||
        next == firstVertex || next == secondVertex) {
      continue;
    }
    int64_t cx = xs[k];
    int64_t cy = ys[k];
    int64_t dx = xs[next];
    int64_t dy = ys[next];
    int64_t first = orientationValue(ax, ay, bx, by, cx, cy);
    int64_t second = orientationValue(ax, ay, bx, by, dx, dy);
    int64_t third = orientationValue(cx, cy, dx, dy, ax, ay);
    int64_t fourth = orientationValue(cx, cy, dx, dy, bx, by);
    if (first != 0 && second != 0 && third != 0 && fourth != 0 &&
        ((first > 0) != (second > 0)) && ((third > 0) != (fourth > 0))) {
      return false;
    }
  }

  int64_t midpointX = ax + bx;
  int64_t midpointY = ay + by;
  bool inside = false;
  for (int k = 0; k < count; ++k) {
    int next = (k + 1) % count;
    int64_t cx = static_cast<int64_t>(2) * xs[k];
    int64_t cy = static_cast<int64_t>(2) * ys[k];
    int64_t dx = static_cast<int64_t>(2) * xs[next];
    int64_t dy = static_cast<int64_t>(2) * ys[next];
    if ((cy > midpointY) != (dy > midpointY)) {
      int64_t vertical = dy - cy;
      int64_t side = (dx - cx) * (midpointY - cy) - (midpointX - cx) * vertical;
      if (side != 0 && ((side > 0) == (vertical > 0))) {
        inside = !inside;
      }
    }
  }
  return !inside;
}

int main() {
  static constexpr int maxVertices = 64;
  static constexpr int maxDoubled = maxVertices * 2 + 1;
  static constexpr double infLength = 1e18;
  int rawX[maxVertices];
  int rawY[maxVertices];
  int vertexX[maxDoubled];
  int vertexY[maxDoubled];
  int64_t prefixArea[maxDoubled];
  double distTable[maxDoubled][maxDoubled];
  int64_t gainTable[maxDoubled][maxDoubled];
  int64_t maxRemGain[maxVertices];
  double minCloseLen[maxVertices];
  vector<GainPair> frontier[maxVertices];
  vector<GainPair> candidates;
  candidates.reserve(4096);

  int caseNumber = 0;
  while (true) {
    int vertexCount = nextInt();
    int budget = nextInt();
    if (vertexCount == 0 && budget == 0) {
      break;
    }
    ++caseNumber;
    int anchor = 0;
    for (int index = 0; index < vertexCount; ++index) {
      rawX[index] = nextInt();
      rawY[index] = nextInt();
      if (rawX[index] < rawX[anchor] ||
          (rawX[index] == rawX[anchor] && rawY[index] < rawY[anchor])) {
        anchor = index;
      }
    }
    for (int index = 0; index < vertexCount; ++index) {
      int src = (anchor + index) % vertexCount;
      vertexX[index] = rawX[src];
      vertexY[index] = rawY[src];
    }
    int doubledCount = vertexCount * 2;
    for (int index = vertexCount; index <= doubledCount; ++index) {
      vertexX[index] = vertexX[index - vertexCount];
      vertexY[index] = vertexY[index - vertexCount];
    }
    prefixArea[0] = 0;
    for (int index = 0; index < doubledCount; ++index) {
      int64_t cross = static_cast<int64_t>(vertexX[index]) * vertexY[index + 1] -
                      static_cast<int64_t>(vertexY[index]) * vertexX[index + 1];
      prefixArea[index + 1] = prefixArea[index] + cross;
    }

    for (int start = 0; start < vertexCount; ++start) {
      for (int end = start + 2; end <= start + vertexCount; ++end) {
        double dx = static_cast<double>(vertexX[start] - vertexX[end]);
        double dy = static_cast<double>(vertexY[start] - vertexY[end]);
        distTable[start][end] = sqrt(dx * dx + dy * dy);
        int64_t closeCross = static_cast<int64_t>(vertexX[end]) * vertexY[start] -
                             static_cast<int64_t>(vertexY[end]) * vertexX[start];
        gainTable[start][end] = -(prefixArea[end] - prefixArea[start] + closeCross);
        if (!(start == 0 && end == vertexCount) &&
            !validExteriorChord(vertexX, vertexY, vertexCount, gainTable[start][end],
                                start, end)) {
          gainTable[start][end] = -1;
        }
      }
    }

    double budgetLimit = static_cast<double>(budget) + 1e-9;
    int64_t bestExtraArea = 0;

    for (int start = 0; start < vertexCount; ++start) {
      int endTarget = start + vertexCount;
      bool hasValidClose = (start == 0);
      for (int pos = vertexCount - 1; pos >= start; --pos) {
        int64_t bestGain = -1;
        double bestLen = infLength;
        if (pos == vertexCount - 1 && start == 0) {
          bestGain = 0;
          bestLen = 0.0;
        }
        if (pos > start && !(start == 0 && pos == vertexCount - 1)) {
          if (gainTable[pos][endTarget] > 0 && distTable[pos][endTarget] <= budgetLimit) {
            hasValidClose = true;
            if (gainTable[pos][endTarget] > bestGain) {
              bestGain = gainTable[pos][endTarget];
            }
            if (distTable[pos][endTarget] < bestLen) {
              bestLen = distTable[pos][endTarget];
            }
          }
        }
        if (pos + 1 < vertexCount && maxRemGain[pos + 1] >= 0) {
          if (maxRemGain[pos + 1] > bestGain) {
            bestGain = maxRemGain[pos + 1];
          }
          if (minCloseLen[pos + 1] < bestLen) {
            bestLen = minCloseLen[pos + 1];
          }
        }
        for (int next = pos + 2; next < vertexCount; ++next) {
          if (maxRemGain[next] >= 0 && gainTable[pos][next] > 0 && distTable[pos][next] <= budgetLimit) {
            int64_t candGain = gainTable[pos][next] + maxRemGain[next];
            if (candGain > bestGain) {
              bestGain = candGain;
            }
            double candLen = distTable[pos][next] + minCloseLen[next];
            if (candLen < bestLen) {
              bestLen = candLen;
            }
          }
        }
        maxRemGain[pos] = bestGain;
        minCloseLen[pos] = bestLen;
      }

      if (!hasValidClose || maxRemGain[start] <= bestExtraArea || minCloseLen[start] > budgetLimit) {
        continue;
      }

      frontier[start].clear();
      frontier[start].push_back(GainPair{0.0, 0});
      for (int pos = start + 1; pos < vertexCount; ++pos) {
        if (maxRemGain[pos] < 0 || minCloseLen[pos] > budgetLimit) {
          frontier[pos].clear();
          continue;
        }
        double maxAllowedLen = budgetLimit - minCloseLen[pos];
        int64_t remUpper = maxRemGain[pos];
        candidates.clear();
        for (const GainPair& prevPair : frontier[pos - 1]) {
          if (prevPair.wallLength > maxAllowedLen) {
            break;
          }
          if (prevPair.extraDoubleArea + remUpper > bestExtraArea) {
            candidates.push_back(prevPair);
          }
        }
        for (int prev = start; prev <= pos - 2; ++prev) {
          int64_t chordGain = gainTable[prev][pos];
          if (chordGain <= 0) {
            continue;
          }
          double chordLen = distTable[prev][pos];
          if (chordLen > maxAllowedLen) {
            continue;
          }
          for (const GainPair& prevPair : frontier[prev]) {
            double totalLen = prevPair.wallLength + chordLen;
            if (totalLen > maxAllowedLen) {
              break;
            }
            int64_t totalGain = prevPair.extraDoubleArea + chordGain;
            if (totalGain + remUpper > bestExtraArea) {
              candidates.push_back(GainPair{totalLen, totalGain});
            }
          }
        }
        prunePairs(candidates, frontier[pos]);
      }

      if (start == 0 && !frontier[vertexCount - 1].empty()) {
        int64_t tailGain = frontier[vertexCount - 1].back().extraDoubleArea;
        if (tailGain > bestExtraArea) {
          bestExtraArea = tailGain;
        }
      }

      for (int pos = start + 1; pos < vertexCount; ++pos) {
        if (start == 0 && pos == vertexCount - 1) {
          continue;
        }
        int64_t closeGain = gainTable[pos][endTarget];
        if (closeGain <= 0) {
          continue;
        }
        double closeLen = distTable[pos][endTarget];
        if (closeLen > budgetLimit) {
          continue;
        }
        for (const GainPair& prevPair : frontier[pos]) {
          if (prevPair.wallLength + closeLen > budgetLimit) {
            break;
          }
          int64_t totalGain = prevPair.extraDoubleArea + closeGain;
          if (totalGain > bestExtraArea) {
            bestExtraArea = totalGain;
          }
        }
      }
    }

    double finalArea = static_cast<double>(prefixArea[vertexCount] + bestExtraArea) / 2.0;
    printf("Case %d: %.1f\n", caseNumber, finalArea);
  }

  return 0;
}
