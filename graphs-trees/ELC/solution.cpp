#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using namespace std;

static constexpr double SQRT3 = 1.7320508075688772935274463415059;
static constexpr double MIN_COORD = 0.0;
static constexpr double MAX_COORD = 10000.0;
static constexpr size_t READ_CHUNK_BYTES = 1u << 16;
static constexpr size_t FLUSH_BLOCK_BYTES = 1u << 18;
static constexpr int MAX_HOUSES = 3005;
static constexpr int MAX_QUAD_EDGES = MAX_HOUSES * 5;
static constexpr int MAX_KRT_NODES = MAX_HOUSES * 4;
static constexpr int MAX_RMQ_LEVELS = 14;
static constexpr uint32_t RMQ_NODE_MASK = 16383u;
static constexpr int RMQ_DEPTH_SHIFT = 14;

static string inputData;
static size_t scanPos = 0;
static char outputBuffer[FLUSH_BLOCK_BYTES + 256];
static size_t outputPos = 0;

static void readAllStdin() {
  inputData.clear();
  inputData.reserve(1u << 21);
  char chunk[READ_CHUNK_BYTES];
  while (true) {
    size_t bytesRead = fread(chunk, 1, READ_CHUNK_BYTES, stdin);
    if (bytesRead == 0) break;
    inputData.append(chunk, bytesRead);
  }
}

static inline void flushOutput() {
  if (outputPos > 0) {
    fwrite(outputBuffer, 1, outputPos, stdout);
    outputPos = 0;
  }
}

static inline void maybeFlushOutput() {
  if (outputPos >= FLUSH_BLOCK_BYTES) flushOutput();
}

static inline void writeByte(char ch) {
  outputBuffer[outputPos++] = ch;
}

static const char TWO_DIGITS[201] =
    "00010203040506070809101112131415161718192021222324252627282930313233343536373839"
    "40414243444546474849505152535455565758596061626364656667686970717273747576777879"
    "8081828384858687888990919293949596979899";

static inline void writeUnsigned(uint32_t value) {
  if (value < 10u) {
    outputBuffer[outputPos++] = char('0' + value);
    return;
  }
  if (value < 100u) {
    outputBuffer[outputPos++] = TWO_DIGITS[value * 2];
    outputBuffer[outputPos++] = TWO_DIGITS[value * 2 + 1];
    return;
  }
  char digits[12];
  int count = 0;
  while (value >= 100u) {
    uint32_t quot = value / 100u;
    uint32_t rem = value - quot * 100u;
    digits[count++] = TWO_DIGITS[rem * 2 + 1];
    digits[count++] = TWO_DIGITS[rem * 2];
    value = quot;
  }
  if (value >= 10u) {
    digits[count++] = TWO_DIGITS[value * 2 + 1];
    digits[count++] = TWO_DIGITS[value * 2];
  } else {
    digits[count++] = char('0' + value);
  }
  for (int i = count - 1; i >= 0; --i) outputBuffer[outputPos++] = digits[i];
}

static inline void writeCoord(double rawValue) {
  double clamped = rawValue < MIN_COORD ? MIN_COORD : (rawValue > MAX_COORD ? MAX_COORD : rawValue);
  int64_t scaled = (int64_t)(clamped * 1000000.0 + 0.5);
  uint32_t intPart = (uint32_t)(scaled / 1000000LL);
  uint32_t fracPart = (uint32_t)(scaled - (int64_t)intPart * 1000000LL);
  writeUnsigned(intPart);
  writeByte('.');
  if (fracPart == 0u) { writeByte('0'); return; }
  uint32_t p0 = fracPart / 10000u; fracPart -= p0 * 10000u;
  uint32_t p1 = fracPart / 100u; fracPart -= p1 * 100u;
  char fdig[6] = {TWO_DIGITS[p0 * 2], TWO_DIGITS[p0 * 2 + 1], TWO_DIGITS[p1 * 2],
                  TWO_DIGITS[p1 * 2 + 1], TWO_DIGITS[fracPart * 2], TWO_DIGITS[fracPart * 2 + 1]};
  int last = 5;
  while (last > 0 && fdig[last] == '0') --last;
  for (int i = 0; i <= last; ++i) writeByte(fdig[i]);
}

static inline void writeEdgeLine(uint32_t firstId, uint32_t secondId) {
  writeUnsigned(firstId);
  writeByte(' ');
  writeUnsigned(secondId);
  writeByte('\n');
  maybeFlushOutput();
}

static inline bool isSpaceByte(unsigned char ch) {
  return ch == ' ' || (ch >= 9u && ch <= 13u);
}

static inline bool readNextInt(int &outValue) {
  size_t dataLen = inputData.size();
  const char *bytes = inputData.data();
  while (scanPos < dataLen && isSpaceByte((unsigned char)bytes[scanPos])) ++scanPos;
  if (scanPos >= dataLen) return false;
  int sign = 1;
  if (bytes[scanPos] == '-') {
    sign = -1;
    ++scanPos;
  } else if (bytes[scanPos] == '+') {
    ++scanPos;
  }
  int acc = 0;
  while (scanPos < dataLen && (unsigned)(bytes[scanPos] - '0') < 10u) {
    acc = acc * 10 + (bytes[scanPos] - '0');
    ++scanPos;
  }
  outValue = acc * sign;
  return true;
}

static const double INV_POW10[16] = {
    1.0, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7,
    1e-8, 1e-9, 1e-10, 1e-11, 1e-12, 1e-13, 1e-14, 1e-15};

static inline bool readNextDouble(double &outValue) {
  size_t dataLen = inputData.size();
  const char *bytes = inputData.data();
  size_t pos = scanPos;
  while (pos < dataLen && isSpaceByte((unsigned char)bytes[pos])) ++pos;
  if (pos >= dataLen) {
    scanPos = pos;
    return false;
  }
  bool negative = false;
  if (bytes[pos] == '-') {
    negative = true;
    ++pos;
  } else if (bytes[pos] == '+') {
    ++pos;
  }
  uint64_t intAcc = 0;
  int intDigits = 0;
  while (pos < dataLen && (unsigned)(bytes[pos] - '0') < 10u) {
    if (intDigits < 15) intAcc = intAcc * 10u + (uint64_t)(bytes[pos] - '0');
    ++intDigits;
    ++pos;
  }
  double acc = (double)intAcc;
  if (intDigits >= 15) {
    double scale = 1.0;
    for (int i = 15; i < intDigits; ++i) scale *= 10.0;
    acc *= scale;
  }
  if (pos < dataLen && bytes[pos] == '.') {
    ++pos;
    uint64_t fracAcc = 0;
    int fracDigits = 0;
    while (pos < dataLen && (unsigned)(bytes[pos] - '0') < 10u) {
      if (fracDigits < 15) {
        fracAcc = fracAcc * 10u + (uint64_t)(bytes[pos] - '0');
        ++fracDigits;
      }
      ++pos;
    }
    if (fracDigits > 0) acc += (double)fracAcc * INV_POW10[fracDigits];
  }
  if (pos < dataLen && (bytes[pos] == 'e' || bytes[pos] == 'E')) {
    ++pos;
    bool expNeg = bytes[pos] == '-';
    if (expNeg || bytes[pos] == '+') ++pos;
    int expValue = 0;
    while (pos < dataLen && (unsigned)(bytes[pos] - '0') < 10u) {
      if (expValue < 308) expValue = expValue * 10 + (bytes[pos] - '0');
      ++pos;
    }
    if (expValue != 0) {
      double factor = 1.0, base = 10.0;
      while (expValue > 0) {
        if (expValue & 1) factor *= base;
        base *= base;
        expValue >>= 1;
      }
      acc = expNeg ? (acc / factor) : (acc * factor);
    }
  }
  scanPos = pos;
  if (negative) acc = -acc;
  if (acc == 0.0) acc = 0.0;
  outValue = acc;
  return true;
}

static inline void twoSum(double first, double second, double &hi, double &lo) {
  hi = first + second;
  double virt = hi - first;
  lo = (first - (hi - virt)) + (second - virt);
}

static inline void fastTwoSum(double first, double second, double &hi, double &lo) {
  hi = first + second;
  lo = second - (hi - first);
}

static inline void twoDiff(double first, double second, double &hi, double &lo) {
  hi = first - second;
  double virt = first - hi;
  lo = (first - (hi + virt)) + (virt - second);
}

static inline void splitDouble(double value, double &hi, double &lo) {
  double scaled = 134217729.0 * value;
  hi = scaled - (scaled - value);
  lo = value - hi;
}

static inline void twoProd(double first, double second, double &hi, double &lo) {
  hi = first * second;
  double fHi, fLo, sHi, sLo;
  splitDouble(first, fHi, fLo);
  splitDouble(second, sHi, sLo);
  lo = (fLo * sLo) - (((hi - fHi * sHi) - fLo * sHi) - fHi * sLo);
}

static int fastExpansionSum(int lenA, const double *expA, int lenB, const double *expB, double *outExp) {
  int idxA = 0, idxB = 0, idxOut = 0;
  double curA = expA[0], curB = expB[0], sumVal;
  if ((curB > curA) == (curB > -curA)) {
    sumVal = curA;
    ++idxA;
  } else {
    sumVal = curB;
    ++idxB;
  }
  if (idxA < lenA && idxB < lenB) {
    curA = expA[idxA];
    curB = expB[idxB];
    double nextSum, err;
    if ((curB > curA) == (curB > -curA)) {
      fastTwoSum(curA, sumVal, nextSum, err);
      ++idxA;
    } else {
      fastTwoSum(curB, sumVal, nextSum, err);
      ++idxB;
    }
    sumVal = nextSum;
    if (err != 0.0) outExp[idxOut++] = err;
    while (idxA < lenA && idxB < lenB) {
      curA = expA[idxA];
      curB = expB[idxB];
      if ((curB > curA) == (curB > -curA)) {
        twoSum(sumVal, curA, nextSum, err);
        ++idxA;
      } else {
        twoSum(sumVal, curB, nextSum, err);
        ++idxB;
      }
      sumVal = nextSum;
      if (err != 0.0) outExp[idxOut++] = err;
    }
  }
  auto appendTail = [&](int idx, int len, const double *arr) {
    while (idx < len) {
      double nextSum, err;
      twoSum(sumVal, arr[idx++], nextSum, err);
      sumVal = nextSum;
      if (err != 0.0) outExp[idxOut++] = err;
    }
  };
  appendTail(idxA, lenA, expA);
  appendTail(idxB, lenB, expB);
  if (sumVal != 0.0 || idxOut == 0) outExp[idxOut++] = sumVal;
  return idxOut;
}

static int scaleExpansion(int lenA, const double *expA, double factor, double *outExp) {
  double fHi, fLo;
  splitDouble(factor, fHi, fLo);
  double carry, err, vHi, vLo;
  carry = expA[0] * factor;
  splitDouble(expA[0], vHi, vLo);
  err = (vLo * fLo) - (((carry - vHi * fHi) - vLo * fHi) - vHi * fLo);
  int idxOut = 0;
  if (err != 0.0) outExp[idxOut++] = err;
  for (int i = 1; i < lenA; ++i) {
    double pHi = expA[i] * factor, midSum, tail;
    splitDouble(expA[i], vHi, vLo);
    double pLo = (vLo * fLo) - (((pHi - vHi * fHi) - vLo * fHi) - vHi * fLo);
    twoSum(carry, pLo, midSum, err);
    if (err != 0.0) outExp[idxOut++] = err;
    fastTwoSum(pHi, midSum, carry, tail);
    if (tail != 0.0) outExp[idxOut++] = tail;
  }
  if (carry != 0.0 || idxOut == 0) outExp[idxOut++] = carry;
  return idxOut;
}

static const double *coordX = nullptr;
static const double *coordY = nullptr;

static int orient2dExact(double ax, double ay, double bx, double by, double cx, double cy) {
  double acx, acxT, acy, acyT, bcx, bcxT, bcy, bcyT;
  twoDiff(ax, cx, acx, acxT); twoDiff(ay, cy, acy, acyT);
  twoDiff(bx, cx, bcx, bcxT); twoDiff(by, cy, bcy, bcyT);
  double termA[2], termB[2], baseExp[4], buf[16], part[2];
  twoProd(acx, bcy, termA[1], termA[0]); twoProd(-acy, bcx, termB[1], termB[0]);
  int len = fastExpansionSum(2, termA, 2, termB, baseExp);
  double pairs[6][2] = {{acx, bcyT}, {acxT, bcy}, {acxT, bcyT}, {-acy, bcxT}, {-acyT, bcx}, {-acyT, bcxT}};
  const double *cur = baseExp;
  double tmp[16];
  for (int i = 0; i < 6; ++i) {
    twoProd(pairs[i][0], pairs[i][1], part[1], part[0]);
    double *dst = (i & 1) ? buf : tmp;
    len = fastExpansionSum(len, cur, 2, part, dst);
    cur = dst;
  }
  return cur[len - 1] > 0.0 ? 1 : (cur[len - 1] < 0.0 ? -1 : 0);
}

static inline int orient2d(int idxA, int idxB, int idxC) {
  double ax = coordX[idxA], ay = coordY[idxA];
  double bx = coordX[idxB], by = coordY[idxB];
  double cx = coordX[idxC], cy = coordY[idxC];
  double detLeft = (ax - cx) * (by - cy);
  double detRight = (ay - cy) * (bx - cx);
  double det = detLeft - detRight;
  double detSum;
  if (detLeft > 0.0) {
    if (detRight <= 0.0) return 1;
    detSum = detLeft + detRight;
  } else if (detLeft < 0.0) {
    if (detRight >= 0.0) return -1;
    detSum = -detLeft - detRight;
  } else {
    return det > 0.0 ? 1 : (det < 0.0 ? -1 : 0);
  }
  double errBound = 3.3306690738754716e-16 * detSum;
  if (det > errBound) return 1;
  if (det < -errBound) return -1;
  return orient2dExact(ax, ay, bx, by, cx, cy);
}

static int squareExpansion(double hi, double lo, double out[8]) {
  double p1[2], p2[2], p3[2], tmp[8];
  twoProd(hi, hi, p1[1], p1[0]);
  twoProd(hi, lo, p2[1], p2[0]);
  p2[0] *= 2.0;
  p2[1] *= 2.0;
  twoProd(lo, lo, p3[1], p3[0]);
  return fastExpansionSum(fastExpansionSum(2, p1, 2, p2, tmp), tmp, 2, p3, out);
}

static int liftExpansion(double xHi, double xLo, double yHi, double yLo, double out[16]) {
  double sqX[8], sqY[8];
  int lenX = squareExpansion(xHi, xLo, sqX);
  int lenY = squareExpansion(yHi, yLo, sqY);
  return fastExpansionSum(lenX, sqX, lenY, sqY, out);
}

static int pairProdExpansion(double xHi, double xLo, double yHi, double yLo, double out[12]) {
  double a[2], b[2], c[2], d[2], t1[4], t2[8];
  twoProd(xHi, yHi, a[1], a[0]);
  twoProd(xHi, yLo, b[1], b[0]);
  twoProd(xLo, yHi, c[1], c[0]);
  twoProd(xLo, yLo, d[1], d[0]);
  return fastExpansionSum(fastExpansionSum(fastExpansionSum(2, a, 2, b, t1), t1, 2, c, t2), t2, 2, d, out);
}

static int det2Expansion(double xHi, double xLo, double yHi, double yLo,
                         double uHi, double uLo, double vHi, double vLo, double out[24]) {
  double pos[12], neg[12];
  int lenPos = pairProdExpansion(xHi, xLo, vHi, vLo, pos);
  int lenNeg = pairProdExpansion(-yHi, -yLo, uHi, uLo, neg);
  return fastExpansionSum(lenPos, pos, lenNeg, neg, out);
}

static int mulExpansion(int lenA, const double *expA, int lenB, const double *expB, double *out) {
  double tmp[512], acc[512], nextAcc[512];
  int accLen = 0;
  for (int i = 0; i < lenB; ++i) {
    if (expB[i] == 0.0) continue;
    int tmpLen = scaleExpansion(lenA, expA, expB[i], tmp);
    if (accLen == 0) {
      memcpy(acc, tmp, (size_t)tmpLen * sizeof(double));
      accLen = tmpLen;
    } else {
      accLen = fastExpansionSum(accLen, acc, tmpLen, tmp, nextAcc);
      memcpy(acc, nextAcc, (size_t)accLen * sizeof(double));
    }
  }
  if (accLen == 0) {
    out[0] = 0.0;
    return 1;
  }
  memcpy(out, acc, (size_t)accLen * sizeof(double));
  return accLen;
}

static int incircleExact(double ax, double ay, double bx, double by,
                         double cx, double cy, double dx, double dy) {
  long double ladx = (long double)ax - dx, lbdx = (long double)bx - dx, lcdx = (long double)cx - dx;
  long double lady = (long double)ay - dy, lbdy = (long double)by - dy, lcdy = (long double)cy - dy;
  long double la = ladx * ladx + lady * lady, lb = lbdx * lbdx + lbdy * lbdy, lc = lcdx * lcdx + lcdy * lcdy;
  long double ldet = la * (lbdx * lcdy - lcdx * lbdy) + lb * (lcdx * lady - ladx * lcdy) + lc * (ladx * lbdy - lbdx * lady);
  long double lperm = (fabsl(lbdx * lcdy) + fabsl(lcdx * lbdy)) * la
                    + (fabsl(lcdx * lady) + fabsl(ladx * lcdy)) * lb
                    + (fabsl(ladx * lbdy) + fabsl(lbdx * lady)) * lc;
  if (ldet > 1e-16L * lperm) return 1;
  if (ldet < -1e-16L * lperm) return -1;
  double adx, adxT, ady, adyT, bdx, bdxT, bdy, bdyT, cdx, cdxT, cdy, cdyT;
  twoDiff(ax, dx, adx, adxT); twoDiff(ay, dy, ady, adyT);
  twoDiff(bx, dx, bdx, bdxT); twoDiff(by, dy, bdy, bdyT);
  twoDiff(cx, dx, cdx, cdxT); twoDiff(cy, dy, cdy, cdyT);
  double eA[16], eB[16], eC[16], bc[24], ca[24], ab[24];
  int nA = liftExpansion(adx, adxT, ady, adyT, eA), nB = liftExpansion(bdx, bdxT, bdy, bdyT, eB), nC = liftExpansion(cdx, cdxT, cdy, cdyT, eC);
  int nbc = det2Expansion(bdx, bdxT, bdy, bdyT, cdx, cdxT, cdy, cdyT, bc);
  int nca = det2Expansion(cdx, cdxT, cdy, cdyT, adx, adxT, ady, adyT, ca);
  int nab = det2Expansion(adx, adxT, ady, adyT, bdx, bdxT, bdy, bdyT, ab);
  double pA[512], pB[512], pC[512], sumAB[1024], sumAll[1536];
  int npA = mulExpansion(nA, eA, nbc, bc, pA), npB = mulExpansion(nB, eB, nca, ca, pB), npC = mulExpansion(nC, eC, nab, ab, pC);
  int lenAll = fastExpansionSum(fastExpansionSum(npA, pA, npB, pB, sumAB), sumAB, npC, pC, sumAll);
  return sumAll[lenAll - 1] > 0.0 ? 1 : (sumAll[lenAll - 1] < 0.0 ? -1 : 0);
}

static inline int incircle(int idxA, int idxB, int idxC, int idxD) {
  double ax = coordX[idxA], ay = coordY[idxA], bx = coordX[idxB], by = coordY[idxB];
  double cx = coordX[idxC], cy = coordY[idxC], dx = coordX[idxD], dy = coordY[idxD];
  double adx = ax - dx, bdx = bx - dx, cdx = cx - dx;
  double ady = ay - dy, bdy = by - dy, cdy = cy - dy;
  double bdxcdy = bdx * cdy, cdxbdy = cdx * bdy, cdxady = cdx * ady;
  double adxcdy = adx * cdy, adxbdy = adx * bdy, bdxady = bdx * ady;
  double liftA = adx * adx + ady * ady, liftB = bdx * bdx + bdy * bdy, liftC = cdx * cdx + cdy * cdy;
  double det = liftA * (bdxcdy - cdxbdy) + liftB * (cdxady - adxcdy) + liftC * (adxbdy - bdxady);
  double perm = (fabs(bdxcdy) + fabs(cdxbdy)) * liftA
              + (fabs(cdxady) + fabs(adxcdy)) * liftB
              + (fabs(adxbdy) + fabs(bdxady)) * liftC;
  double errBound = 1.1102230246251565e-15 * perm;
  if (det > errBound) return 1;
  if (det < -errBound) return -1;
  return incircleExact(ax, ay, bx, by, cx, cy, dx, dy);
}

struct QuadEdge {
  int origin;
  int next;
};

static QuadEdge quadEdges[MAX_QUAD_EDGES * 4];
static uint8_t edgeAlive[MAX_QUAD_EDGES];
static int freeQuadEdges[MAX_QUAD_EDGES];
static int quadEdgeCount = 0;
static int freeQuadTop = 0;

static inline int sym(int edge) { return edge ^ 2; }
static inline int rot(int edge) { return (edge & ~3) | ((edge + 1) & 3); }
static inline int invRot(int edge) { return (edge & ~3) | ((edge + 3) & 3); }
static inline int onext(int edge) { return quadEdges[edge].next; }
static inline int oprev(int edge) { return rot(onext(rot(edge))); }
static inline int lnext(int edge) { return rot(onext(invRot(edge))); }
static inline int rprev(int edge) { return onext(sym(edge)); }
static inline int origin(int edge) { return quadEdges[edge].origin; }
static inline int destination(int edge) { return quadEdges[sym(edge)].origin; }
static inline void setEndpoints(int edge, int origIdx, int destIdx) {
  quadEdges[edge].origin = origIdx;
  quadEdges[sym(edge)].origin = destIdx;
}
static inline bool rightOf(int pointIdx, int origIdx, int destIdx) { return orient2d(pointIdx, destIdx, origIdx) > 0; }
static inline bool leftOf(int pointIdx, int origIdx, int destIdx) { return orient2d(pointIdx, origIdx, destIdx) > 0; }

static inline int makeEdge() {
  int id = freeQuadTop > 0 ? freeQuadEdges[--freeQuadTop] : quadEdgeCount++;
  int base = id << 2;
  quadEdges[base].next = base;
  quadEdges[base + 1].next = base + 3;
  quadEdges[base + 2].next = base + 2;
  quadEdges[base + 3].next = base + 1;
  edgeAlive[id] = 1;
  return base;
}

static inline void splice(int edgeA, int edgeB) {
  int alpha = rot(onext(edgeA));
  int beta = rot(onext(edgeB));
  int nextB = onext(edgeB), nextA = onext(edgeA), nextBeta = onext(beta), nextAlpha = onext(alpha);
  quadEdges[edgeA].next = nextB;
  quadEdges[edgeB].next = nextA;
  quadEdges[alpha].next = nextBeta;
  quadEdges[beta].next = nextAlpha;
}

static inline int connectEdge(int edgeA, int edgeB) {
  int edge = makeEdge();
  setEndpoints(edge, destination(edgeA), origin(edgeB));
  splice(edge, lnext(edgeA));
  splice(sym(edge), edgeB);
  return edge;
}

static inline void deleteEdge(int edge) {
  int id = edge >> 2;
  edgeAlive[id] = 0;
  splice(edge, oprev(edge));
  splice(sym(edge), oprev(sym(edge)));
  freeQuadEdges[freeQuadTop++] = id;
}

static pair<int, int> buildDelaunay(int leftIdx, int rightIdx) {
  int span = rightIdx - leftIdx;
  if (span == 2) {
    int edge = makeEdge();
    setEndpoints(edge, leftIdx, leftIdx + 1);
    return {edge, sym(edge)};
  }
  if (span == 3) {
    int edgeA = makeEdge(), edgeB = makeEdge();
    splice(sym(edgeA), edgeB);
    setEndpoints(edgeA, leftIdx, leftIdx + 1);
    setEndpoints(edgeB, leftIdx + 1, leftIdx + 2);
    int orient = orient2d(leftIdx, leftIdx + 1, leftIdx + 2);
    if (orient > 0) {
      connectEdge(edgeB, edgeA);
      return {edgeA, sym(edgeB)};
    }
    if (orient < 0) {
      int edgeC = connectEdge(edgeB, edgeA);
      return {sym(edgeC), edgeC};
    }
    return {edgeA, sym(edgeB)};
  }
  int midIdx = (leftIdx + rightIdx) >> 1;
  pair<int, int> leftHull = buildDelaunay(leftIdx, midIdx);
  pair<int, int> rightHull = buildDelaunay(midIdx, rightIdx);
  int leftOuter = leftHull.first, leftInner = leftHull.second;
  int rightInner = rightHull.first, rightOuter = rightHull.second;
  while (true) {
    if (leftOf(origin(rightInner), origin(leftInner), destination(leftInner))) leftInner = lnext(leftInner);
    else if (rightOf(origin(leftInner), origin(rightInner), destination(rightInner))) rightInner = rprev(rightInner);
    else break;
  }
  int baseEdge = connectEdge(sym(rightInner), leftInner);
  if (origin(leftInner) == origin(leftOuter)) leftOuter = sym(baseEdge);
  if (origin(rightInner) == origin(rightOuter)) rightOuter = baseEdge;
  while (true) {
    int baseOrig = origin(baseEdge), baseDest = destination(baseEdge);
    int leftCand = onext(sym(baseEdge));
    bool validLeft = rightOf(destination(leftCand), baseOrig, baseDest);
    if (validLeft) {
      while (incircle(baseDest, baseOrig, destination(leftCand), destination(onext(leftCand))) > 0) {
        int nextCand = onext(leftCand);
        deleteEdge(leftCand);
        leftCand = nextCand;
      }
    }
    int rightCand = oprev(baseEdge);
    bool validRight = rightOf(destination(rightCand), baseOrig, baseDest);
    if (validRight) {
      while (incircle(baseDest, baseOrig, destination(rightCand), destination(oprev(rightCand))) > 0) {
        int nextCand = oprev(rightCand);
        deleteEdge(rightCand);
        rightCand = nextCand;
      }
    }
    if (!validLeft && !validRight) break;
    if (!validLeft || (validRight && incircle(destination(leftCand), origin(leftCand), origin(rightCand), destination(rightCand)) > 0))
      baseEdge = connectEdge(rightCand, sym(baseEdge));
    else
      baseEdge = connectEdge(sym(baseEdge), sym(leftCand));
  }
  return {leftOuter, rightOuter};
}

static inline double distXY(double ax, double ay, double bx, double by) {
  double dx = bx - ax, dy = by - ay;
  return sqrt(dx * dx + dy * dy);
}

static inline bool fermatPoint(double ax, double ay, double bx, double by, double cx, double cy,
                               double &sx, double &sy, double &totalLen) {
  double abx = bx - ax, aby = by - ay, acx = cx - ax, acy = cy - ay, bcx = cx - bx, bcy = cy - by;
  double sideC2 = abx * abx + aby * aby, sideB2 = acx * acx + acy * acy, sideA2 = bcx * bcx + bcy * bcy;
  if (sideA2 <= 1e-24 || sideB2 <= 1e-24 || sideC2 <= 1e-24) return false;
  double dotA = abx * acx + aby * acy;
  if (dotA < 0.0 && 4.0 * dotA * dotA >= sideB2 * sideC2) return false;
  double dotB = -(abx * bcx + aby * bcy);
  if (dotB < 0.0 && 4.0 * dotB * dotB >= sideA2 * sideC2) return false;
  double dotC = acx * bcx + acy * bcy;
  if (dotC < 0.0 && 4.0 * dotC * dotC >= sideA2 * sideB2) return false;
  double twiceArea = fabs(abx * acy - aby * acx);
  double guard = 1e-14 * (sideA2 + sideB2 + sideC2);
  double denomA = 2.0 * twiceArea + SQRT3 * (sideB2 + sideC2 - sideA2);
  double denomB = 2.0 * twiceArea + SQRT3 * (sideA2 + sideC2 - sideB2);
  double denomC = 2.0 * twiceArea + SQRT3 * (sideA2 + sideB2 - sideC2);
  if (denomA <= guard || denomB <= guard || denomC <= guard) return false;
  double weightA = 1.0 / denomA, weightB = 1.0 / denomB, weightC = 1.0 / denomC;
  double invSum = 1.0 / (weightA + weightB + weightC);
  sx = (weightA * ax + weightB * bx + weightC * cx) * invSum;
  sy = (weightA * ay + weightB * by + weightC * cy) * invSum;
  totalLen = distXY(sx, sy, ax, ay) + distXY(sx, sy, bx, by) + distXY(sx, sy, cx, cy);
  return true;
}

static inline void outwardEquilateralApex(double ax, double ay, double bx, double by,
                                          double oppX, double oppY, double &apexX, double &apexY) {
  double dx = bx - ax, dy = by - ay;
  double midX = 0.5 * (ax + bx), midY = 0.5 * (ay + by);
  double offX = -dy * (0.5 * SQRT3), offY = dx * (0.5 * SQRT3);
  bool oppLeft = dx * (oppY - ay) - dy * (oppX - ax) > 0.0;
  apexX = oppLeft ? midX - offX : midX + offX;
  apexY = oppLeft ? midY - offY : midY + offY;
}

static inline bool melzak4Steiner(double ax, double ay, double bx, double by,
                                  double cx, double cy, double dx, double dy,
                                  double maxLen2, double &s1x, double &s1y,
                                  double &s2x, double &s2y, double &len2Out) {
  double apex1x, apex1y, apex2x, apex2y;
  outwardEquilateralApex(ax, ay, bx, by, 0.5 * (cx + dx), 0.5 * (cy + dy), apex1x, apex1y);
  outwardEquilateralApex(cx, cy, dx, dy, 0.5 * (ax + bx), 0.5 * (ay + by), apex2x, apex2y);
  double spanX = apex2x - apex1x, spanY = apex2y - apex1y;
  double spanLen2 = spanX * spanX + spanY * spanY;
  if (spanLen2 <= 1e-20 || spanLen2 >= maxLen2) return false;
  double center1x = (ax + bx + apex1x) * (1.0 / 3.0), center1y = (ay + by + apex1y) * (1.0 / 3.0);
  double center2x = (cx + dx + apex2x) * (1.0 / 3.0), center2y = (cy + dy + apex2y) * (1.0 / 3.0);
  double invSpan2 = 2.0 / spanLen2;
  double param1 = ((center1x - apex1x) * spanX + (center1y - apex1y) * spanY) * invSpan2;
  if (!(param1 > 1e-6 && param1 < 1.0 - 1e-6)) return false;
  double param2 = 1.0 - ((center2x - apex2x) * (-spanX) + (center2y - apex2y) * (-spanY)) * invSpan2;
  if (!(param2 > param1 + 1e-6 && param2 < 1.0 - 1e-6)) return false;
  s1x = apex1x + param1 * spanX;
  s1y = apex1y + param1 * spanY;
  s2x = apex1x + param2 * spanX;
  s2y = apex1y + param2 * spanY;
  double abx = bx - ax, aby = by - ay, cdx = dx - cx, cdy = dy - cy;
  if ((abx * (s1y - ay) - aby * (s1x - ax)) * (abx * (apex1y - ay) - aby * (apex1x - ax)) >= 0.0) return false;
  if ((cdx * (s2y - cy) - cdy * (s2x - cx)) * (cdx * (apex2y - cy) - cdy * (apex2x - cx)) >= 0.0) return false;
  len2Out = spanLen2;
  return true;
}

static inline double fstPriority(double saving, double length) {
  double ratio = saving / (length + 1e-12);
  return ratio * ratio * ratio * saving;
}

struct WeightedEdge {
  uint64_t distKey;
  int firstNode, secondNode;
};

static WeightedEdge radixScratch[MAX_QUAD_EDGES];

static void sortWeightedEdges(WeightedEdge *edges, int count) {
  if (count <= 512) {
    sort(edges, edges + count, [](const WeightedEdge &left, const WeightedEdge &right) {
      if (left.distKey != right.distKey) return left.distKey < right.distKey;
      if (left.firstNode != right.firstNode) return left.firstNode < right.firstNode;
      return left.secondNode < right.secondNode;
    });
    return;
  }
  static constexpr int RADIX_BITS = 11, RADIX_SIZE = 1 << RADIX_BITS;
  static constexpr uint64_t RADIX_MASK = RADIX_SIZE - 1;
  int bucketCounts[RADIX_SIZE];
  WeightedEdge *source = edges, *dest = radixScratch;
  for (int shift = 0; shift < 64; shift += RADIX_BITS) {
    uint64_t firstBucket = (source[0].distKey >> shift) & RADIX_MASK;
    bool allSame = true;
    memset(bucketCounts, 0, sizeof(bucketCounts));
    for (int i = 0; i < count; ++i) {
      uint64_t bucket = (source[i].distKey >> shift) & RADIX_MASK;
      if (bucket != firstBucket) allSame = false;
      ++bucketCounts[bucket];
    }
    if (allSame) continue;
    int prefix = 0;
    for (int i = 0; i < RADIX_SIZE; ++i) { int freq = bucketCounts[i]; bucketCounts[i] = prefix; prefix += freq; }
    for (int i = 0; i < count; ++i) dest[bucketCounts[(source[i].distKey >> shift) & RADIX_MASK]++] = source[i];
    swap(source, dest);
  }
  if (source != edges) memcpy(edges, source, (size_t)count * sizeof(WeightedEdge));
}

struct FstCandidate {
  int size;
  int terminals[4];
  int krtEdges[3];
  double steinerLen;
  double s1x, s1y, s2x, s2y;
  int pair1a, pair1b, pair2a, pair2b;
};

struct RankedCandidate {
  double priority;
  int candidateIdx;
};

struct SplitCandidate {
  double saving;
  int centerNode, firstNbr, secondNbr;
  bool operator<(const SplitCandidate &other) const { return saving < other.saving; }
};

struct KruskalTree {
  int leftChild[MAX_KRT_NODES], rightChild[MAX_KRT_NODES];
  int edgeU[MAX_KRT_NODES], edgeV[MAX_KRT_NODES];
  int entryPos[MAX_KRT_NODES], depth[MAX_KRT_NODES];
  double edgeLen[MAX_KRT_NODES];
  int eulerTour[MAX_KRT_NODES * 2];
  int logTable[MAX_KRT_NODES * 2 + 1];
  uint32_t sparseTable[MAX_RMQ_LEVELS][MAX_KRT_NODES * 2];
  int dfsNode[MAX_KRT_NODES];
  uint8_t dfsState[MAX_KRT_NODES];
  int dsuParent[MAX_KRT_NODES];
  int nodeCount = 0, eulerLen = 0;

  KruskalTree() {
    logTable[0] = logTable[1] = 0;
    for (int i = 2; i <= MAX_KRT_NODES * 2; ++i) logTable[i] = logTable[i >> 1] + 1;
  }

  inline int dsuFind(int node) {
    while (dsuParent[node] != node) {
      dsuParent[node] = dsuParent[dsuParent[node]];
      node = dsuParent[node];
    }
    return node;
  }

  void build(int leafCount, WeightedEdge *edges, int edgeCount) {
    sortWeightedEdges(edges, edgeCount);
    nodeCount = 2 * leafCount - 1;
    for (int i = 0; i < nodeCount; ++i) dsuParent[i] = i;
    for (int i = 0; i < leafCount; ++i) leftChild[i] = rightChild[i] = -1;
    int nextNode = leafCount;
    for (int i = 0; i < edgeCount; ++i) {
      int rootU = dsuFind(edges[i].firstNode);
      int rootV = dsuFind(edges[i].secondNode);
      if (rootU == rootV) continue;
      int id = nextNode++;
      leftChild[id] = rootU;
      rightChild[id] = rootV;
      edgeU[id] = edges[i].firstNode;
      edgeV[id] = edges[i].secondNode;
      double dist2;
      memcpy(&dist2, &edges[i].distKey, 8);
      edgeLen[id] = sqrt(dist2);
      dsuParent[rootU] = dsuParent[rootV] = id;
      if (nextNode == nodeCount) break;
    }
    int root = nextNode - 1;
    depth[root] = 0;
    eulerLen = 0;
    int stackTop = 0;
    dfsNode[stackTop] = root;
    dfsState[stackTop++] = 0;
    while (stackTop > 0) {
      int node = dfsNode[stackTop - 1];
      uint8_t state = dfsState[stackTop - 1];
      if (state == 0) {
        entryPos[node] = eulerLen;
        eulerTour[eulerLen++] = node;
        dfsState[stackTop - 1] = 1;
        int childL = leftChild[node];
        if (childL != -1) {
          depth[childL] = depth[node] + 1;
          dfsNode[stackTop] = childL;
          dfsState[stackTop++] = 0;
        }
      } else if (state == 1) {
        dfsState[stackTop - 1] = 2;
        int childR = rightChild[node];
        if (childR != -1) {
          eulerTour[eulerLen++] = node;
          depth[childR] = depth[node] + 1;
          dfsNode[stackTop] = childR;
          dfsState[stackTop++] = 0;
        }
      } else {
        --stackTop;
      }
    }
    uint32_t *baseRow = sparseTable[0];
    for (int i = 0; i < eulerLen; ++i) baseRow[i] = ((uint32_t)depth[eulerTour[i]] << RMQ_DEPTH_SHIFT) | (uint32_t)eulerTour[i];
    for (int level = 1; (1 << level) <= eulerLen; ++level) {
      int halfSpan = 1 << (level - 1), limit = eulerLen - (1 << level) + 1;
      const uint32_t *prevRow = sparseTable[level - 1];
      uint32_t *curRow = sparseTable[level];
      for (int i = 0; i < limit; ++i) curRow[i] = min(prevRow[i], prevRow[i + halfSpan]);
    }
  }

  inline int lowestCommonAncestor(int nodeU, int nodeV) const {
    int leftPos = entryPos[nodeU], rightPos = entryPos[nodeV];
    if (leftPos > rightPos) swap(leftPos, rightPos);
    int level = logTable[rightPos - leftPos + 1];
    uint32_t leftPacked = sparseTable[level][leftPos];
    uint32_t rightPacked = sparseTable[level][rightPos - (1 << level) + 1];
    return (int)((leftPacked < rightPacked ? leftPacked : rightPacked) & RMQ_NODE_MASK);
  }
};

static double rawX[MAX_HOUSES], rawY[MAX_HOUSES], uniqueX[MAX_HOUSES], uniqueY[MAX_HOUSES];
static int orderIdx[MAX_HOUSES], dupFrom[MAX_HOUSES], dupTo[MAX_HOUSES], repHouse[MAX_HOUSES];
static WeightedEdge delaunayEdges[MAX_QUAD_EDGES], activeTreeEdges[MAX_HOUSES * 2];
static uint32_t seenFaceDir[MAX_QUAD_EDGES * 4];
static uint32_t seenStamp = 0;
static uint8_t krtEdgeUsed[MAX_KRT_NODES];
static KruskalTree krt;
static vector<FstCandidate> fstList;
static vector<RankedCandidate> rankedList, blockedRanked;
static vector<int> blockedIndices;

static double nodeX[MAX_HOUSES * 2], nodeY[MAX_HOUSES * 2];
static uint8_t isSteiner[MAX_HOUSES * 2], nodeAlive[MAX_HOUSES * 2];
static vector<int> adj[MAX_HOUSES * 2];
static int freeSteinerPool[MAX_HOUSES];
static int freeSteinerTop = 0;
static int outputNodeId[MAX_HOUSES * 2], aliveToCompact[MAX_HOUSES * 2], compactToAlive[MAX_HOUSES * 2];
static vector<SplitCandidate> splitHeap;

static int smithVisited[MAX_HOUSES * 2], smithParent[MAX_HOUSES * 2], smithOrder[MAX_HOUSES * 2];
static double smithCoeff[MAX_HOUSES * 2], smithRhsX[MAX_HOUSES * 2], smithRhsY[MAX_HOUSES * 2];
static int smithStamp = 0;

static int dirtyVisited[MAX_HOUSES * 2];
static int dirtyStamp = 0;
static vector<int> dirtyNodes;

static inline void markDirty(int node) {
  if (dirtyVisited[node] != dirtyStamp) {
    dirtyVisited[node] = dirtyStamp;
    dirtyNodes.push_back(node);
  }
}

static inline bool hasEdge(int nodeU, int nodeV) {
  for (int neighbor : adj[nodeU]) {
    if (neighbor == nodeV) return true;
  }
  return false;
}

static inline void addEdge(int nodeU, int nodeV) {
  adj[nodeU].push_back(nodeV);
  adj[nodeV].push_back(nodeU);
}

static inline void removeHalfEdge(int nodeU, int target) {
  vector<int> &neighbors = adj[nodeU];
  for (size_t i = 0; i < neighbors.size(); ++i) {
    if (neighbors[i] == target) {
      neighbors[i] = neighbors.back();
      neighbors.pop_back();
      return;
    }
  }
}

static inline void removeEdge(int nodeU, int nodeV) {
  removeHalfEdge(nodeU, nodeV);
  removeHalfEdge(nodeV, nodeU);
}

static inline int allocateSteiner(double posX, double posY) {
  int steiner = freeSteinerPool[--freeSteinerTop];
  nodeX[steiner] = posX;
  nodeY[steiner] = posY;
  isSteiner[steiner] = 1;
  nodeAlive[steiner] = 1;
  adj[steiner].clear();
  return steiner;
}

static inline void releaseSteiner(int steiner) {
  nodeAlive[steiner] = 0;
  freeSteinerPool[freeSteinerTop++] = steiner;
}

static inline double dist2Nodes(int nodeA, int nodeB) {
  double dx = nodeX[nodeA] - nodeX[nodeB];
  double dy = nodeY[nodeA] - nodeY[nodeB];
  return dx * dx + dy * dy;
}

static inline double tripleSaving(int centerNode, int firstNbr, int secondNbr, double &sx, double &sy) {
  double ax = nodeX[centerNode], ay = nodeY[centerNode];
  double bx = nodeX[firstNbr], by = nodeY[firstNbr];
  double cx = nodeX[secondNbr], cy = nodeY[secondNbr];
  double newLen;
  if (!fermatPoint(ax, ay, bx, by, cx, cy, sx, sy, newLen)) return -1.0;
  return distXY(ax, ay, bx, by) + distXY(ax, ay, cx, cy) - newLen;
}

static void pushTriplesAroundEdge(int centerNode, int newNbr) {
  if (!nodeAlive[centerNode] || (isSteiner[centerNode] && adj[centerNode].size() < 4)) return;
  double sx, sy;
  for (int otherNbr : adj[centerNode]) {
    if (otherNbr == newNbr || !nodeAlive[otherNbr]) continue;
    double saving = tripleSaving(centerNode, newNbr, otherNbr, sx, sy);
    if (saving > 1e-8) {
      splitHeap.push_back({saving, centerNode, newNbr, otherNbr});
      push_heap(splitHeap.begin(), splitHeap.end());
    }
  }
}

static void pushSplitsForNode(int centerNode) {
  if (!nodeAlive[centerNode] || (isSteiner[centerNode] && adj[centerNode].size() < 4)) return;
  double sx, sy;
  int degree = (int)adj[centerNode].size();
  for (int i = 0; i < degree; ++i) {
    int firstNbr = adj[centerNode][i];
    if (!nodeAlive[firstNbr]) continue;
    for (int j = i + 1; j < degree; ++j) {
      int secondNbr = adj[centerNode][j];
      if (!nodeAlive[secondNbr]) continue;
      double saving = tripleSaving(centerNode, firstNbr, secondNbr, sx, sy);
      if (saving > 1e-8) splitHeap.push_back({saving, centerNode, firstNbr, secondNbr});
    }
  }
}

static void pushAllSplits(int totalCapacity) {
  splitHeap.clear();
  for (int node = 0; node < totalCapacity; ++node) pushSplitsForNode(node);
  make_heap(splitHeap.begin(), splitHeap.end());
}

static void pushDirtySplits() {
  splitHeap.clear();
  for (int node : dirtyNodes) pushSplitsForNode(node);
  make_heap(splitHeap.begin(), splitHeap.end());
}

static void runGreedySplits(bool trackDirty) {
  double sx, sy;
  while (!splitHeap.empty()) {
    pop_heap(splitHeap.begin(), splitHeap.end());
    SplitCandidate cand = splitHeap.back();
    splitHeap.pop_back();
    int u = cand.centerNode, v = cand.firstNbr, w = cand.secondNbr;
    if (!nodeAlive[u] || !nodeAlive[v] || !nodeAlive[w]) continue;
    if (isSteiner[u] && adj[u].size() < 4) continue;
    if (!hasEdge(u, v) || !hasEdge(u, w) || freeSteinerTop == 0) continue;
    if (tripleSaving(u, v, w, sx, sy) <= 1e-8) continue;
    double du2 = (sx - nodeX[u]) * (sx - nodeX[u]) + (sy - nodeY[u]) * (sy - nodeY[u]);
    double dv2 = (sx - nodeX[v]) * (sx - nodeX[v]) + (sy - nodeY[v]) * (sy - nodeY[v]);
    double dw2 = (sx - nodeX[w]) * (sx - nodeX[w]) + (sy - nodeY[w]) * (sy - nodeY[w]);
    if (du2 <= 1e-14 || dv2 <= 1e-14 || dw2 <= 1e-14) continue;
    int steiner = allocateSteiner(sx, sy);
    removeEdge(u, v);
    removeEdge(u, w);
    addEdge(steiner, u);
    addEdge(steiner, v);
    addEdge(steiner, w);
    if (trackDirty) {
      int affected[4] = {steiner, u, v, w};
      for (int node : affected) markDirty(node);
    }
    pushTriplesAroundEdge(u, steiner);
    pushTriplesAroundEdge(v, steiner);
    pushTriplesAroundEdge(w, steiner);
  }
}

static void cleanupSteiner(int terminalCount, int totalCapacity) {
  bool changed = true;
  while (changed) {
    changed = false;
    for (int node = terminalCount; node < totalCapacity; ++node) {
      if (!nodeAlive[node]) continue;
      int degree = (int)adj[node].size();
      if (degree == 0) {
        releaseSteiner(node);
        changed = true;
      } else if (degree == 1) {
        removeEdge(node, adj[node][0]);
        releaseSteiner(node);
        changed = true;
      } else if (degree == 2) {
        int nbrA = adj[node][0], nbrB = adj[node][1];
        removeEdge(node, nbrA);
        removeEdge(node, nbrB);
        if (!hasEdge(nbrA, nbrB)) addEdge(nbrA, nbrB);
        releaseSteiner(node);
        changed = true;
      }
    }
  }
}

static void smithRelaxAndCollapse(int terminalCount, int totalCapacity, int maxIters, bool onlyDirty) {
  for (int iter = 0; iter < maxIters; ++iter) {
    ++smithStamp;
    double maxMove2 = 0.0;
    int startCount = onlyDirty ? (int)dirtyNodes.size() : (totalCapacity - terminalCount);
    for (int si = 0; si < startCount; ++si) {
      int root = onlyDirty ? dirtyNodes[si] : (terminalCount + si);
      if (!isSteiner[root] || !nodeAlive[root] || smithVisited[root] == smithStamp) continue;
      int compSize = 0;
      smithVisited[root] = smithStamp;
      smithParent[root] = -1;
      smithOrder[compSize++] = root;
      for (int head = 0; head < compSize; ++head) {
        int node = smithOrder[head];
        for (int neighbor : adj[node]) {
          if (isSteiner[neighbor] && nodeAlive[neighbor] && smithVisited[neighbor] != smithStamp) {
            smithVisited[neighbor] = smithStamp;
            smithParent[neighbor] = node;
            smithOrder[compSize++] = neighbor;
          }
        }
      }
      if (compSize == 1 && adj[root].size() == 3) {
        int a = adj[root][0], b = adj[root][1], c = adj[root][2];
        double targetX, targetY, flen;
        if (!fermatPoint(nodeX[a], nodeY[a], nodeX[b], nodeY[b], nodeX[c], nodeY[c], targetX, targetY, flen)) {
          double dab = sqrt(dist2Nodes(a, b)), dac = sqrt(dist2Nodes(a, c)), dbc = sqrt(dist2Nodes(b, c));
          int bestCorner = (dab + dbc < dab + dac && dab + dbc <= dac + dbc) ? b : ((dac + dbc < dab + dac) ? c : a);
          targetX = nodeX[bestCorner]; targetY = nodeY[bestCorner];
        }
        double dx = targetX - nodeX[root], dy = targetY - nodeY[root];
        maxMove2 = max(maxMove2, dx * dx + dy * dy);
        nodeX[root] = targetX; nodeY[root] = targetY;
        continue;
      }
      for (int idx = compSize - 1; idx >= 0; --idx) {
        int node = smithOrder[idx];
        double sumWeight = 0.0, rhsX = 0.0, rhsY = 0.0, parentWeight = 0.0;
        int parent = smithParent[node];
        for (int neighbor : adj[node]) {
          if (!nodeAlive[neighbor]) continue;
          double length = sqrt(dist2Nodes(node, neighbor));
          double weight = 1.0 / (length > 1e-6 ? length : 1e-6);
          if (neighbor == parent) {
            parentWeight = weight;
            sumWeight += weight;
          } else if (isSteiner[neighbor]) {
            sumWeight += weight * (1.0 - smithCoeff[neighbor]);
            rhsX += weight * smithRhsX[neighbor];
            rhsY += weight * smithRhsY[neighbor];
          } else {
            sumWeight += weight;
            rhsX += weight * nodeX[neighbor];
            rhsY += weight * nodeY[neighbor];
          }
        }
        double invSum = 1.0 / (sumWeight > 1e-18 ? sumWeight : 1e-18);
        smithCoeff[node] = parentWeight * invSum;
        smithRhsX[node] = rhsX * invSum;
        smithRhsY[node] = rhsY * invSum;
      }
      for (int idx = 0; idx < compSize; ++idx) {
        int node = smithOrder[idx];
        int parent = smithParent[node];
        double nextX = smithRhsX[node] + (parent >= 0 ? smithCoeff[node] * nodeX[parent] : 0.0);
        double nextY = smithRhsY[node] + (parent >= 0 ? smithCoeff[node] * nodeY[parent] : 0.0);
        double dx = nextX - nodeX[node], dy = nextY - nodeY[node];
        double move2 = dx * dx + dy * dy;
        if (move2 > maxMove2) maxMove2 = move2;
        nodeX[node] = nextX;
        nodeY[node] = nextY;
      }
    }
    bool collapsed = false;
    for (int si = 0; si < startCount; ++si) {
      int node = onlyDirty ? dirtyNodes[si] : (terminalCount + si);
      if (!isSteiner[node] || !nodeAlive[node] || adj[node].size() != 3) continue;
      int a = adj[node][0], b = adj[node][1], c = adj[node][2], mergeTarget = -1;
      if (dist2Nodes(node, a) <= 1e-10) mergeTarget = a;
      else if (dist2Nodes(node, b) <= 1e-10) mergeTarget = b;
      else if (dist2Nodes(node, c) <= 1e-10) mergeTarget = c;
      if (mergeTarget != -1) {
        int other1 = (mergeTarget == a) ? b : a;
        int other2 = (mergeTarget == c) ? b : c;
        removeEdge(node, a);
        removeEdge(node, b);
        removeEdge(node, c);
        if (!hasEdge(mergeTarget, other1)) addEdge(mergeTarget, other1);
        if (!hasEdge(mergeTarget, other2)) addEdge(mergeTarget, other2);
        releaseSteiner(node);
        collapsed = true;
      }
    }
    if (!collapsed && maxMove2 < 1e-9) break;
  }
}

static bool tryTopologyFlips(int terminalCount, int totalCapacity, bool trackDirty) {
  bool changed = false;
  for (int nodeA = terminalCount; nodeA < totalCapacity; ++nodeA) {
    if (!nodeAlive[nodeA] || adj[nodeA].size() != 3) continue;
    int peers[3], peerCount = 0;
    for (int neighbor : adj[nodeA]) {
      if (neighbor > nodeA && nodeAlive[neighbor] && isSteiner[neighbor] && adj[neighbor].size() == 3) {
        peers[peerCount++] = neighbor;
      }
    }
    for (int idx = 0; idx < peerCount; ++idx) {
      if (!nodeAlive[nodeA] || adj[nodeA].size() != 3) break;
      int nodeB = peers[idx];
      if (!nodeAlive[nodeB] || adj[nodeB].size() != 3 || !hasEdge(nodeA, nodeB)) continue;
      int a = -1, b = -1, c = -1, d = -1;
      for (int neighbor : adj[nodeA]) if (neighbor != nodeB) (a == -1 ? a : b) = neighbor;
      for (int neighbor : adj[nodeB]) if (neighbor != nodeA) (c == -1 ? c : d) = neighbor;
      if (a < 0 || b < 0 || c < 0 || d < 0) continue;
      double curLen = sqrt(dist2Nodes(a, nodeA)) + sqrt(dist2Nodes(b, nodeA)) + sqrt(dist2Nodes(nodeA, nodeB))
                    + sqrt(dist2Nodes(c, nodeB)) + sqrt(dist2Nodes(d, nodeB));
      double limit = curLen - 1e-6;
      if (limit <= 0.0) continue;
      double limit2 = limit * limit;
      double p1x, p1y, p2x, p2y, len1Sq = 0.0;
      double q1x, q1y, q2x, q2y, len2Sq = 0.0;
      bool ok1 = melzak4Steiner(nodeX[a], nodeY[a], nodeX[c], nodeY[c], nodeX[b], nodeY[b], nodeX[d], nodeY[d],
                                limit2, p1x, p1y, p2x, p2y, len1Sq);
      if (ok1 && len1Sq < limit2) limit2 = len1Sq;
      else ok1 = false;
      bool ok2 = melzak4Steiner(nodeX[a], nodeY[a], nodeX[d], nodeY[d], nodeX[b], nodeY[b], nodeX[c], nodeY[c],
                                limit2, q1x, q1y, q2x, q2y, len2Sq);
      int chosen = -1;
      if (ok2 && len2Sq < limit2) {
        chosen = d;
        nodeX[nodeA] = q1x;
        nodeY[nodeA] = q1y;
        nodeX[nodeB] = q2x;
        nodeY[nodeB] = q2y;
      } else if (ok1) {
        chosen = c;
        nodeX[nodeA] = p1x;
        nodeY[nodeA] = p1y;
        nodeX[nodeB] = p2x;
        nodeY[nodeB] = p2y;
      }
      if (chosen != -1) {
        removeEdge(nodeA, b);
        removeEdge(nodeB, chosen);
        addEdge(nodeA, chosen);
        addEdge(nodeB, b);
        changed = true;
        if (trackDirty) {
          int affected[6] = {nodeA, nodeB, a, b, c, d};
          for (int node : affected) markDirty(node);
        }
      }
    }
  }
  return changed;
}

static inline void sortThreeByEntry(int &p0, int &p1, int &p2) {
  if (krt.entryPos[p0] > krt.entryPos[p1]) swap(p0, p1);
  if (krt.entryPos[p1] > krt.entryPos[p2]) swap(p1, p2);
  if (krt.entryPos[p0] > krt.entryPos[p1]) swap(p0, p1);
}

static inline void sortFourByEntry(int &p0, int &p1, int &p2, int &p3) {
  if (krt.entryPos[p0] > krt.entryPos[p1]) swap(p0, p1);
  if (krt.entryPos[p2] > krt.entryPos[p3]) swap(p2, p3);
  if (krt.entryPos[p0] > krt.entryPos[p2]) swap(p0, p2);
  if (krt.entryPos[p1] > krt.entryPos[p3]) swap(p1, p3);
  if (krt.entryPos[p1] > krt.entryPos[p2]) swap(p1, p2);
}

static void orientAndPush(int candIdx, double saving, double length, vector<RankedCandidate> &outRanked) {
  outRanked.push_back({fstPriority(saving, length), candIdx});
}

static double evaluateKrtCut(FstCandidate &cand, bool useMap) {
  if (cand.size == 3) {
    int p0 = useMap ? aliveToCompact[cand.terminals[0]] : cand.terminals[0];
    int p1 = useMap ? aliveToCompact[cand.terminals[1]] : cand.terminals[1];
    int p2 = useMap ? aliveToCompact[cand.terminals[2]] : cand.terminals[2];
    sortThreeByEntry(p0, p1, p2);
    cand.krtEdges[0] = krt.lowestCommonAncestor(p0, p1);
    cand.krtEdges[1] = krt.lowestCommonAncestor(p1, p2);
    return krt.edgeLen[cand.krtEdges[0]] + krt.edgeLen[cand.krtEdges[1]] - cand.steinerLen;
  }
  int p0 = useMap ? aliveToCompact[cand.terminals[0]] : cand.terminals[0];
  int p1 = useMap ? aliveToCompact[cand.terminals[1]] : cand.terminals[1];
  int p2 = useMap ? aliveToCompact[cand.terminals[2]] : cand.terminals[2];
  int p3 = useMap ? aliveToCompact[cand.terminals[3]] : cand.terminals[3];
  sortFourByEntry(p0, p1, p2, p3);
  cand.krtEdges[0] = krt.lowestCommonAncestor(p0, p1);
  cand.krtEdges[1] = krt.lowestCommonAncestor(p1, p2);
  cand.krtEdges[2] = krt.lowestCommonAncestor(p2, p3);
  return krt.edgeLen[cand.krtEdges[0]] + krt.edgeLen[cand.krtEdges[1]] + krt.edgeLen[cand.krtEdges[2]] - cand.steinerLen;
}

static void insertFstCandidate(const FstCandidate &cand, bool removeOldEdges, bool trackDirty) {
  for (int i = 0; i < cand.size - 1; ++i) {
    int cutEdge = cand.krtEdges[i];
    krtEdgeUsed[cutEdge] = 1;
    if (removeOldEdges) removeEdge(compactToAlive[krt.edgeU[cutEdge]], compactToAlive[krt.edgeV[cutEdge]]);
  }
  if (cand.size == 3) {
    int s = allocateSteiner(cand.s1x, cand.s1y);
    for (int i = 0; i < 3; ++i) addEdge(s, cand.terminals[i]);
    if (trackDirty) {
      markDirty(s);
      for (int i = 0; i < 3; ++i) markDirty(cand.terminals[i]);
    }
  } else {
    int s1 = allocateSteiner(cand.s1x, cand.s1y);
    int s2 = allocateSteiner(cand.s2x, cand.s2y);
    addEdge(s1, cand.pair1a);
    addEdge(s1, cand.pair1b);
    addEdge(s2, cand.pair2a);
    addEdge(s2, cand.pair2b);
    addEdge(s1, s2);
    if (trackDirty) {
      markDirty(s1);
      markDirty(s2);
      for (int i = 0; i < 4; ++i) markDirty(cand.terminals[i]);
    }
  }
}

static inline bool isCandidateBlocked(const FstCandidate &cand) {
  if (cand.size == 3) return krtEdgeUsed[cand.krtEdges[0]] || krtEdgeUsed[cand.krtEdges[1]];
  return krtEdgeUsed[cand.krtEdges[0]] || krtEdgeUsed[cand.krtEdges[1]] || krtEdgeUsed[cand.krtEdges[2]];
}

static inline double readCoordClamped() {
  double val = 0.0;
  readNextDouble(val);
  return val < MIN_COORD ? MIN_COORD : (val > MAX_COORD ? MAX_COORD : val);
}

static void emitTrivialCity(int houseCount, int uniqueCount, int dupCount) {
  writeUnsigned(0u);
  writeByte('\n');
  writeUnsigned((uint32_t)(houseCount - 1));
  writeByte('\n');
  for (int i = 0; i + 1 < uniqueCount; ++i) writeEdgeLine((uint32_t)repHouse[i], (uint32_t)repHouse[i + 1]);
  for (int i = 0; i < dupCount; ++i) writeEdgeLine((uint32_t)dupFrom[i], (uint32_t)dupTo[i]);
}

static inline void pushQuadCandidates(int a, int b, int c, int d) {
  int p0 = a, p1 = b, p2 = c, p3 = d;
  sortFourByEntry(p0, p1, p2, p3);
  int cutA = krt.lowestCommonAncestor(p0, p1);
  int cutB = krt.lowestCommonAncestor(p1, p2);
  int cutC = krt.lowestCommonAncestor(p2, p3);
  double deletedSum = krt.edgeLen[cutA] + krt.edgeLen[cutB] + krt.edgeLen[cutC];
  double threshold = deletedSum - 1e-6;
  if (threshold <= 0.0) return;
  double bestLen2 = threshold * threshold;
  bool found = false;
  int pair1a = 0, pair1b = 0, pair2a = 0, pair2b = 0;
  double s1x = 0.0, s1y = 0.0, s2x = 0.0, s2y = 0.0;
  auto tryPairing = [&](int u1, int u2, int v1, int v2) {
    double q1x, q1y, q2x, q2y, candLen2;
    if (melzak4Steiner(uniqueX[u1], uniqueY[u1], uniqueX[u2], uniqueY[u2],
                       uniqueX[v1], uniqueY[v1], uniqueX[v2], uniqueY[v2],
                       bestLen2, q1x, q1y, q2x, q2y, candLen2)) {
      bestLen2 = candLen2; found = true;
      pair1a = u1; pair1b = u2; pair2a = v1; pair2b = v2;
      s1x = q1x; s1y = q1y; s2x = q2x; s2y = q2y;
    }
  };
  tryPairing(a, c, b, d);
  tryPairing(a, d, b, c);
  if (!found) return;
  double bestLen = sqrt(bestLen2), saving = deletedSum - bestLen;
  if (saving > 1e-6) {
    int candIdx = (int)fstList.size();
    fstList.push_back({4, {a, b, c, d}, {cutA, cutB, cutC}, bestLen, s1x, s1y, s2x, s2y, pair1a, pair1b, pair2a, pair2b});
    orientAndPush(candIdx, saving, bestLen, rankedList);
  }
}

static void solveCity(int houseCount) {
  for (int i = 0; i < houseCount; ++i) {
    rawX[i] = readCoordClamped();
    rawY[i] = readCoordClamped();
    orderIdx[i] = i;
  }
  sort(orderIdx, orderIdx + houseCount, [](int first, int second) {
    if (rawX[first] != rawX[second]) return rawX[first] < rawX[second];
    if (rawY[first] != rawY[second]) return rawY[first] < rawY[second];
    return first < second;
  });
  int dupCount = 0, uniqueCount = 0;
  for (int i = 0; i < houseCount; ++i) {
    int houseIdx = orderIdx[i];
    if (uniqueCount > 0 && rawX[houseIdx] == uniqueX[uniqueCount - 1] && rawY[houseIdx] == uniqueY[uniqueCount - 1]) {
      dupFrom[dupCount] = houseIdx;
      dupTo[dupCount++] = repHouse[uniqueCount - 1];
    } else {
      repHouse[uniqueCount] = houseIdx;
      uniqueX[uniqueCount] = rawX[houseIdx];
      uniqueY[uniqueCount++] = rawY[houseIdx];
    }
  }
  if (uniqueCount <= 2) {
    emitTrivialCity(houseCount, uniqueCount, dupCount);
    return;
  }
  coordX = uniqueX;
  coordY = uniqueY;
  bool allCollinear = true;
  for (int i = 2; i < uniqueCount; ++i) {
    if (orient2d(0, 1, i) != 0) {
      allCollinear = false;
      break;
    }
  }
  if (allCollinear) {
    emitTrivialCity(houseCount, uniqueCount, dupCount);
    return;
  }

  quadEdgeCount = freeQuadTop = 0;
  buildDelaunay(0, uniqueCount);

  int delaunayEdgeCount = 0;
  for (int id = 0; id < quadEdgeCount; ++id) {
    if (!edgeAlive[id]) continue;
    int edge = id << 2, nodeU = origin(edge), nodeV = destination(edge);
    double dx = uniqueX[nodeU] - uniqueX[nodeV], dy = uniqueY[nodeU] - uniqueY[nodeV];
    double dist2 = dx * dx + dy * dy;
    uint64_t distKey;
    memcpy(&distKey, &dist2, 8);
    delaunayEdges[delaunayEdgeCount++] = {distKey, nodeU, nodeV};
  }
  krt.build(uniqueCount, delaunayEdges, delaunayEdgeCount);

  fstList.clear();
  rankedList.clear();
  ++seenStamp;
  for (int id = 0; id < quadEdgeCount; ++id) {
    if (!edgeAlive[id]) continue;
    for (int dir = 0; dir < 2; ++dir) {
      int e0 = (id << 2) | (dir << 1);
      if (seenFaceDir[e0] == seenStamp) continue;
      int e1 = lnext(e0), e2 = lnext(e1);
      if (lnext(e2) != e0) continue;
      seenFaceDir[e0] = seenFaceDir[e1] = seenFaceDir[e2] = seenStamp;
      int a = origin(e0), b = origin(e1), c = origin(e2);
      if (orient2d(a, b, c) <= 0) continue;
      double sx, sy, flen;
      if (!fermatPoint(uniqueX[a], uniqueY[a], uniqueX[b], uniqueY[b], uniqueX[c], uniqueY[c], sx, sy, flen)) continue;
      int p0 = a, p1 = b, p2 = c;
      sortThreeByEntry(p0, p1, p2);
      int cutA = krt.lowestCommonAncestor(p0, p1), cutB = krt.lowestCommonAncestor(p1, p2);
      double saving = krt.edgeLen[cutA] + krt.edgeLen[cutB] - flen;
      if (saving > 1e-6) {
        int candIdx = (int)fstList.size();
        fstList.push_back({3, {a, b, c, 0}, {cutA, cutB, 0}, flen, sx, sy, 0.0, 0.0, 0, 0, 0, 0});
        orientAndPush(candIdx, saving, flen, rankedList);
      }
    }
    int e0 = id << 2, e1 = lnext(e0), e2 = lnext(e1);
    if (lnext(e2) != e0) continue;
    int f0 = sym(e0), f1 = lnext(f0), f2 = lnext(f1);
    if (lnext(f2) != f0) continue;
    int a = origin(e0), b = destination(e0), c = origin(e2), d = origin(f2);
    if (c == d || orient2d(a, b, c) <= 0 || orient2d(b, a, d) <= 0) continue;
    if (orient2d(c, d, a) >= 0 || orient2d(c, d, b) <= 0) continue;
    pushQuadCandidates(a, b, c, d);
  }

  sort(rankedList.begin(), rankedList.end(), [](const RankedCandidate &left, const RankedCandidate &right) {
    return left.priority > right.priority;
  });

  int totalCapacity = uniqueCount + (uniqueCount - 2);
  for (int i = 0; i < uniqueCount; ++i) {
    nodeX[i] = uniqueX[i];
    nodeY[i] = uniqueY[i];
    isSteiner[i] = 0;
    nodeAlive[i] = 1;
    adj[i].clear();
  }
  freeSteinerTop = 0;
  for (int s = totalCapacity - 1; s >= uniqueCount; --s) {
    isSteiner[s] = 1;
    nodeAlive[s] = 0;
    adj[s].clear();
    freeSteinerPool[freeSteinerTop++] = s;
  }

  memset(krtEdgeUsed, 0, (size_t)krt.nodeCount);
  blockedIndices.clear();
  for (const RankedCandidate &item : rankedList) {
    const FstCandidate &cand = fstList[item.candidateIdx];
    if (isCandidateBlocked(cand)) {
      blockedIndices.push_back(item.candidateIdx);
      continue;
    }
    if (freeSteinerTop < cand.size - 2) continue;
    insertFstCandidate(cand, false, false);
  }
  for (int id = uniqueCount; id < krt.nodeCount; ++id) {
    if (!krtEdgeUsed[id]) addEdge(krt.edgeU[id], krt.edgeV[id]);
  }

  pushAllSplits(totalCapacity);
  runGreedySplits(false);
  smithRelaxAndCollapse(uniqueCount, totalCapacity, 7, false);
  for (int round = 0; round < 2; ++round) {
    ++dirtyStamp;
    dirtyNodes.clear();
    if (!tryTopologyFlips(uniqueCount, totalCapacity, true)) break;
    smithRelaxAndCollapse(uniqueCount, totalCapacity, 6, true);
    pushDirtySplits();
    runGreedySplits(true);
    smithRelaxAndCollapse(uniqueCount, totalCapacity, 4, true);
  }
  cleanupSteiner(uniqueCount, totalCapacity);

  if (!blockedIndices.empty()) {
    int aliveCount = 0;
    for (int i = 0; i < totalCapacity; ++i) {
      if (nodeAlive[i]) {
        aliveToCompact[i] = aliveCount;
        compactToAlive[aliveCount++] = i;
      } else {
        aliveToCompact[i] = -1;
      }
    }
    int treeEdgeCount = 0;
    for (int u = 0; u < totalCapacity; ++u) {
      if (!nodeAlive[u]) continue;
      for (int v : adj[u]) {
        if (v > u && nodeAlive[v]) {
          double dist2 = dist2Nodes(u, v);
          uint64_t distKey;
          memcpy(&distKey, &dist2, 8);
          activeTreeEdges[treeEdgeCount++] = {distKey, aliveToCompact[u], aliveToCompact[v]};
        }
      }
    }
    krt.build(aliveCount, activeTreeEdges, treeEdgeCount);
    blockedRanked.clear();
    for (int candIdx : blockedIndices) {
      FstCandidate &cand = fstList[candIdx];
      double saving = evaluateKrtCut(cand, true);
      if (saving > 1e-4) orientAndPush(candIdx, saving, cand.steinerLen, blockedRanked);
    }
    if (!blockedRanked.empty()) {
      sort(blockedRanked.begin(), blockedRanked.end(), [](const RankedCandidate &left, const RankedCandidate &right) {
        return left.priority > right.priority;
      });
      memset(krtEdgeUsed, 0, (size_t)krt.nodeCount);
      ++dirtyStamp;
      dirtyNodes.clear();
      int accepted = 0;
      for (const RankedCandidate &item : blockedRanked) {
        const FstCandidate &cand = fstList[item.candidateIdx];
        if (isCandidateBlocked(cand) || freeSteinerTop < cand.size - 2) continue;
        insertFstCandidate(cand, true, true);
        ++accepted;
      }
      if (accepted > 0) {
        cleanupSteiner(uniqueCount, totalCapacity);
        pushDirtySplits();
        runGreedySplits(true);
        smithRelaxAndCollapse(uniqueCount, totalCapacity, 6, true);
        if (tryTopologyFlips(uniqueCount, totalCapacity, true)) {
          smithRelaxAndCollapse(uniqueCount, totalCapacity, 5, true);
        }
        cleanupSteiner(uniqueCount, totalCapacity);
      }
    }
  }

  int steinerCount = 0;
  for (int i = 0; i < uniqueCount; ++i) outputNodeId[i] = repHouse[i];
  for (int s = uniqueCount; s < totalCapacity; ++s) {
    if (nodeAlive[s]) outputNodeId[s] = houseCount + steinerCount++;
  }
  writeUnsigned((uint32_t)steinerCount);
  writeByte('\n');
  for (int s = uniqueCount; s < totalCapacity; ++s) {
    if (nodeAlive[s]) {
      writeCoord(nodeX[s]);
      writeByte(' ');
      writeCoord(nodeY[s]);
      writeByte('\n');
      maybeFlushOutput();
    }
  }
  int edgeCount = dupCount;
  for (int u = 0; u < totalCapacity; ++u) {
    if (!nodeAlive[u]) continue;
    for (int v : adj[u]) if (v > u && nodeAlive[v]) ++edgeCount;
  }
  writeUnsigned((uint32_t)edgeCount);
  writeByte('\n');
  for (int u = 0; u < totalCapacity; ++u) {
    if (!nodeAlive[u]) continue;
    for (int v : adj[u]) {
      if (v > u && nodeAlive[v]) writeEdgeLine((uint32_t)outputNodeId[u], (uint32_t)outputNodeId[v]);
    }
  }
  for (int i = 0; i < dupCount; ++i) writeEdgeLine((uint32_t)dupFrom[i], (uint32_t)dupTo[i]);
}

int main() {
  fstList.reserve(16384);
  rankedList.reserve(16384);
  blockedRanked.reserve(16384);
  blockedIndices.reserve(16384);
  splitHeap.reserve(16384);
  dirtyNodes.reserve(8192);
  readAllStdin();
  int testCount = 0;
  if (!readNextInt(testCount)) return 0;
  for (int tc = 0; tc < testCount; ++tc) {
    int houseCount = 0;
    if (!readNextInt(houseCount)) break;
    solveCity(houseCount);
  }
  flushOutput();
  return 0;
}
