#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <vector>

using namespace std;

static constexpr int flushBlockBytes = 1 << 18;
static constexpr int wordCount = 4;
static constexpr int maxDim = 256;
static constexpr int maxExactKraftDepth = 60;
static constexpr int safeMarginDepth = 8;
static constexpr int32_t noSignal = -1;
static constexpr int32_t zeroSignal = -2;
static constexpr int negInfScore = -2000000000;

static inline int pop64(uint64_t x) {
  x -= (x >> 1) & 0x5555555555555555ULL;
  x = (x & 0x3333333333333333ULL) + ((x >> 2) & 0x3333333333333333ULL);
  x = (x + (x >> 4)) & 0x0f0f0f0f0f0f0f0fULL;
  return (int)((x * 0x0101010101010101ULL) >> 56);
}

static inline int ctz64(uint64_t x) { return __builtin_ctzll(x); }
static inline int ceilLog2(int v) { return v <= 1 ? 0 : 32 - __builtin_clz((unsigned)(v - 1)); }

struct Vec256 {
  uint64_t w[wordCount] = {0, 0, 0, 0};
  Vec256() = default;
  Vec256(uint64_t a, uint64_t b, uint64_t c, uint64_t d) : w{a, b, c, d} {}
  inline int pop() const { return pop64(w[0]) + pop64(w[1]) + pop64(w[2]) + pop64(w[3]); }
  inline int andPop(const Vec256& o) const {
    return pop64(w[0] & o.w[0]) + pop64(w[1] & o.w[1]) + pop64(w[2] & o.w[2]) + pop64(w[3] & o.w[3]);
  }
  inline int xorPop(const Vec256& o) const {
    return pop64(w[0] ^ o.w[0]) + pop64(w[1] ^ o.w[1]) + pop64(w[2] ^ o.w[2]) + pop64(w[3] ^ o.w[3]);
  }
  inline Vec256 operator&(const Vec256& o) const { return {w[0] & o.w[0], w[1] & o.w[1], w[2] & o.w[2], w[3] & o.w[3]}; }
  inline Vec256 operator^(const Vec256& o) const { return {w[0] ^ o.w[0], w[1] ^ o.w[1], w[2] ^ o.w[2], w[3] ^ o.w[3]}; }
  inline void xorWith(const Vec256& o) { w[0] ^= o.w[0]; w[1] ^= o.w[1]; w[2] ^= o.w[2]; w[3] ^= o.w[3]; }
  inline void orWith(const Vec256& o) { w[0] |= o.w[0]; w[1] |= o.w[1]; w[2] |= o.w[2]; w[3] |= o.w[3]; }
  inline bool operator==(const Vec256& o) const { return w[0] == o.w[0] && w[1] == o.w[1] && w[2] == o.w[2] && w[3] == o.w[3]; }
  inline bool isZero() const { return (w[0] | w[1] | w[2] | w[3]) == 0; }
  inline void setBit(int p) { w[p >> 6] |= 1ULL << (p & 63); }
  inline bool hasBit(int p) const { return ((w[p >> 6] >> (p & 63)) & 1ULL) != 0; }
  inline int firstBit() const {
    for (int i = 0; i < wordCount; i++) if (w[i]) return (i << 6) + ctz64(w[i]);
    return -1;
  }
  inline void toBits(vector<int32_t>& out) const {
    out.clear();
    for (int i = 0; i < wordCount; i++) {
      uint64_t b = w[i];
      while (b) { out.push_back((int32_t)((i << 6) + ctz64(b))); b &= b - 1; }
    }
  }
  inline uint64_t hashVal() const {
    uint64_t h = w[0] * 0x9e3779b97f4a7c15ULL;
    h ^= w[1] * 0xbf58476d1ce4e5b9ULL;
    h ^= w[2] * 0x94d049bb133111ebULL;
    h ^= w[3] * 0x517cc1b727220a95ULL;
    return (h ^ (h >> 30)) * 0xbf58476d1ce4e5b9ULL;
  }
};

struct Gate { int32_t leftSig, rightSig; };
struct PairOp { int32_t dst, src; };
struct Circuit { vector<Gate> gates; vector<int32_t> outSigs; int gateCount = 0; };
struct Candidate {
  int numInputs = 0, maxDepth = 0, bestGateCount = 0;
  const vector<Vec256>* targetRows = nullptr;
  Circuit bestCircuit;
};

static uint16_t interMatrix[maxDim * maxDim];

struct FastInput {
  vector<char> buf;
  size_t pos = 0;
  void readAll() {
    static char chunk[1 << 16];
    buf.reserve(1 << 21);
    while (size_t got = fread(chunk, 1, sizeof(chunk), stdin)) buf.insert(buf.end(), chunk, chunk + got);
  }
  int nextInt() {
    size_t len = buf.size();
    while (pos < len && (unsigned char)(buf[pos] - '0') > 9) pos++;
    int val = 0;
    while (pos < len) {
      unsigned d = (unsigned char)(buf[pos] - '0');
      if (d > 9) break;
      val = val * 10 + (int)d;
      pos++;
    }
    return val;
  }
  Vec256 nextRow(int cols) {
    size_t len = buf.size();
    while (pos < len && buf[pos] != '0' && buf[pos] != '1') pos++;
    Vec256 row;
    for (int c = 0; c < cols && pos < len; c++, pos++) if (buf[pos] == '1') row.setBit(c);
    return row;
  }
};

struct FastOutput {
  char buf[flushBlockBytes + 4096];
  int len = 0;
  inline void flush(bool force = false) {
    if (len > 0 && (force || len >= flushBlockBytes)) { fwrite(buf, 1, (size_t)len, stdout); len = 0; }
  }
  inline void pushInt(int value) {
    if (value == 0) { buf[len++] = '0'; return; }
    char digits[16];
    int cnt = 0;
    unsigned v = (unsigned)value;
    while (v) { digits[cnt++] = (char)('0' + v % 10); v /= 10; }
    while (cnt) buf[len++] = digits[--cnt];
  }
  void writeCircuit(const Circuit& circ) {
    pushInt(circ.gateCount); buf[len++] = '\n';
    for (int i = 0; i < circ.gateCount; i++) {
      pushInt(circ.gates[i].leftSig); buf[len++] = ' ';
      pushInt(circ.gates[i].rightSig); buf[len++] = '\n';
      if (len >= flushBlockBytes) flush();
    }
    for (size_t i = 0; i < circ.outSigs.size(); i++) {
      if (i) buf[len++] = ' ';
      pushInt(circ.outSigs[i]);
      if (len >= flushBlockBytes) flush();
    }
    buf[len++] = '\n';
    flush();
  }
};

static inline int32_t emitGate(int numInputs, vector<Gate>& gates, vector<int>& depths,
                               int32_t leftSig, int32_t rightSig) {
  int32_t id = (int32_t)(numInputs + (int)gates.size());
  gates.push_back({leftSig, rightSig});
  depths.push_back(max(depths[leftSig], depths[rightSig]) + 1);
  return id;
}

static inline int32_t combineSig(int numInputs, vector<Gate>& gates, vector<int>& depths,
                                 int32_t sigA, int32_t sigB) {
  if (sigA == zeroSignal) return sigB;
  if (sigB == zeroSignal) return sigA;
  if (sigA == sigB) return zeroSignal;
  return emitGate(numInputs, gates, depths, sigA, sigB);
}

static int32_t mergeMinDepth(vector<int32_t>& sigs, vector<int>& depths,
                             vector<Gate>& gates, int numInputs) {
  int count = (int)sigs.size();
  if (count == 0) return noSignal;
  while (count > 1) {
    int p0 = 0, p1 = 1;
    if (depths[sigs[p1]] < depths[sigs[p0]]) swap(p0, p1);
    for (int i = 2; i < count; i++) {
      int d = depths[sigs[i]];
      if (d < depths[sigs[p0]]) { p1 = p0; p0 = i; }
      else if (d < depths[sigs[p1]]) p1 = i;
    }
    int32_t a = sigs[p0], b = sigs[p1];
    int lo = min(p0, p1), hi = max(p0, p1);
    if (a == b) { sigs[hi] = sigs[--count]; sigs[lo] = sigs[--count]; continue; }
    sigs[lo] = emitGate(numInputs, gates, depths, a, b);
    sigs[hi] = sigs[--count];
  }
  return sigs[0];
}

static int markLive(int numInputs, const vector<Gate>& gates,
                    const vector<int32_t>& outSigs, vector<uint8_t>& used) {
  int total = numInputs + (int)gates.size();
  used.assign(total, 0);
  vector<int32_t> stk;
  stk.reserve(outSigs.size() + 64);
  for (int32_t s : outSigs) {
    if (s < 0 || s >= total) return -1;
    if (!used[s]) { used[s] = 1; if (s >= numInputs) stk.push_back(s); }
  }
  while (!stk.empty()) {
    int32_t u = stk.back(); stk.pop_back();
    int32_t a = gates[u - numInputs].leftSig, b = gates[u - numInputs].rightSig;
    if (a == b || a < 0 || b < 0 || a >= u || b >= u) return -1;
    if (!used[a]) { used[a] = 1; if (a >= numInputs) stk.push_back(a); }
    if (!used[b]) { used[b] = 1; if (b >= numInputs) stk.push_back(b); }
  }
  int live = 0;
  for (size_t g = 0; g < gates.size(); g++) live += used[numInputs + g];
  return live;
}

static void finalizeAndKeep(Candidate& cand, const vector<Gate>& rawGates,
                            const vector<int32_t>& rawOut) {
  int n = cand.numInputs;
  const vector<Vec256>& targets = *cand.targetRows;
  int m = (int)targets.size();
  if ((int)rawOut.size() != m) return;
  vector<uint8_t> used;
  int liveCount = markLive(n, rawGates, rawOut, used);
  if (liveCount < 0 || liveCount >= cand.bestGateCount) return;

  int cap = 1;
  while (cap < (n + liveCount) * 4 + 8) cap <<= 1;
  int mask = cap - 1;
  vector<int32_t> table(cap, noSignal), remap(n + rawGates.size(), noSignal);
  vector<Vec256> vals;
  vector<int> depths;
  vector<Gate> liveGates;
  vals.reserve(n + liveCount); depths.reserve(n + liveCount); liveGates.reserve(liveCount);

  for (int i = 0; i < n; i++) {
    Vec256 u; u.setBit(i);
    vals.push_back(u); depths.push_back(0); remap[i] = (int32_t)i;
    int slot = (int)(u.hashVal() & mask);
    while (table[slot] != noSignal) slot = (slot + 1) & mask;
    table[slot] = (int32_t)i;
  }
  for (size_t g = 0; g < rawGates.size(); g++) {
    int oldId = n + (int)g;
    if (!used[oldId]) continue;
    int32_t a = remap[rawGates[g].leftSig], b = remap[rawGates[g].rightSig];
    if (a == b || a < 0 || b < 0) return;
    Vec256 nv = vals[a] ^ vals[b];
    int nd = max(depths[a], depths[b]) + 1;
    int slot = (int)(nv.hashVal() & mask), found = noSignal;
    while (table[slot] != noSignal) {
      int32_t id = table[slot];
      if (vals[id] == nv && depths[id] <= nd) { found = id; break; }
      slot = (slot + 1) & mask;
    }
    if (found != noSignal) { remap[oldId] = found; continue; }
    int32_t newId = (int32_t)(n + (int)liveGates.size());
    remap[oldId] = newId; liveGates.push_back({a, b}); vals.push_back(nv); depths.push_back(nd);
    slot = (int)(nv.hashVal() & mask);
    while (table[slot] != noSignal) slot = (slot + 1) & mask;
    table[slot] = newId;
  }
  if ((int)liveGates.size() >= cand.bestGateCount) return;
  vector<int32_t> liveOut(m);
  for (int r = 0; r < m; r++) {
    int32_t id = remap[rawOut[r]];
    if (id < 0 || depths[id] > cand.maxDepth || !(vals[id] == targets[r])) return;
    liveOut[r] = id;
  }
  int pruned = markLive(n, liveGates, liveOut, used);
  if (pruned < 0 || pruned >= cand.bestGateCount) return;
  if (pruned < (int)liveGates.size()) {
    vector<int32_t> pr(n + liveGates.size(), noSignal);
    for (int i = 0; i < n; i++) pr[i] = (int32_t)i;
    vector<Gate> pg; pg.reserve(pruned);
    for (size_t g = 0; g < liveGates.size(); g++) {
      if (!used[n + g]) continue;
      pr[n + g] = (int32_t)(n + (int)pg.size());
      pg.push_back({pr[liveGates[g].leftSig], pr[liveGates[g].rightSig]});
    }
    for (int r = 0; r < m; r++) liveOut[r] = pr[liveOut[r]];
    liveGates.swap(pg);
  }
  cand.bestGateCount = (int)liveGates.size();
  cand.bestCircuit = {move(liveGates), move(liveOut), cand.bestGateCount};
}

static Circuit buildNaive(int n, const vector<Vec256>& targets) {
  Circuit circ;
  vector<int> depths(n, 0);
  vector<int32_t> bits;
  circ.outSigs.resize(targets.size());
  for (size_t r = 0; r < targets.size(); r++) {
    targets[r].toBits(bits);
    circ.outSigs[r] = mergeMinDepth(bits, depths, circ.gates, n);
  }
  circ.gateCount = (int)circ.gates.size();
  return circ;
}

static void buildUnique(const vector<Vec256>& rows, vector<Vec256>& uRows,
                        vector<int>& r2u, vector<int32_t>& sBit) {
  int m = (int)rows.size();
  uRows.clear(); r2u.assign(m, -1); sBit.assign(m, noSignal);
  int cap = 1;
  while (cap < m * 4 + 8) cap <<= 1;
  int mask = cap - 1;
  vector<int32_t> table(cap, noSignal);
  for (int r = 0; r < m; r++) {
    int wt = rows[r].pop();
    if (wt == 0) { r2u[r] = -2; continue; }
    if (wt == 1) { sBit[r] = (int32_t)rows[r].firstBit(); continue; }
    int slot = (int)(rows[r].hashVal() & mask), found = -1;
    while (table[slot] != noSignal) {
      int id = table[slot];
      if (uRows[id] == rows[r]) { found = id; break; }
      slot = (slot + 1) & mask;
    }
    if (found == -1) { found = (int)uRows.size(); uRows.push_back(rows[r]); table[slot] = (int32_t)found; }
    r2u[r] = found;
  }
}

static vector<int32_t> expandSigs(int m, const vector<int>& r2u,
                                  const vector<int32_t>& sBit, const vector<int32_t>& uSigs) {
  vector<int32_t> out(m, noSignal);
  for (int r = 0; r < m; r++) {
    int u = r2u[r];
    out[r] = (u == -2) ? zeroSignal : (u == -1 ? sBit[r] : uSigs[u]);
  }
  return out;
}

static void bucketSortDesc(vector<int>& act, const vector<int>& pops, int maxPop,
                           vector<int>& cnt, vector<int>& off, vector<int>& tmp,
                           vector<int>& snapPop) {
  cnt.assign(maxPop + 1, 0);
  off.assign(maxPop + 1, 0);
  for (int id : act) if (pops[id] >= 2) cnt[pops[id]]++;
  int pos = 0;
  for (int p = maxPop; p >= 2; p--) { off[p] = pos; pos += cnt[p]; }
  tmp.resize(pos);
  snapPop.resize(pos);
  for (int id : act) {
    int p = pops[id];
    if (p >= 2) {
      int dst = off[p]++;
      tmp[dst] = id;
      snapPop[dst] = p;
    }
  }
  act.swap(tmp);
}

static bool synthesizePaar(int n, const vector<Vec256>& uRows, const vector<int>& initDepths,
                           const vector<int>* rowMaxPtr, int maxDepth, int scoreMode,
                           bool eqFirst, bool useCancel, uint32_t tieSeed,
                           vector<int32_t>& outSigs, vector<Gate>& outGates, vector<int>& outDepths) {
  int m = (int)uRows.size();
  outGates.clear(); outDepths = initDepths; outSigs.assign(m, noSignal);
  if (m == 0) return true;
  if (m > maxDim) return false;

  bool useK = (maxDepth <= maxExactKraftDepth);
  bool uniformCap = (rowMaxPtr == nullptr);
  vector<uint64_t> rowCap(m, 0), rowK(m, 0), sigK;
  int dCap = maxDepth >= maxDim ? maxDepth - 1 : max(0, maxDepth - safeMarginDepth);
  auto rMax = [&](int r) { return uniformCap ? maxDepth : (*rowMaxPtr)[r]; };

  if (useK) {
    sigK.assign(n, 0);
    for (int i = 0; i < n; i++) {
      if (initDepths[i] > maxDepth) return false;
      sigK[i] = 1ULL << initDepths[i];
    }
    for (int r = 0; r < m; r++) {
      int rm = rMax(r);
      if (rm < 0) return false;
      rowCap[r] = 1ULL << rm;
    }
  }

  vector<Vec256> cols(n), sigVals;
  vector<int> pops(n, 0);
  cols.reserve(n + 12288); pops.reserve(n + 12288);
  if (useCancel) {
    sigVals.reserve(n + 12288); sigVals.assign(n, Vec256());
    for (int i = 0; i < n; i++) sigVals[i].setBit(i);
  }
  for (int r = 0; r < m; r++) {
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t bits = uRows[r].w[wi];
      while (bits) {
        int col = (wi << 6) + ctz64(bits);
        cols[col].setBit(r); pops[col]++;
        if (useK) {
          if (initDepths[col] > rMax(r) || sigK[col] > rowCap[r] - rowK[r]) return false;
          rowK[r] += sigK[col];
        }
        bits &= bits - 1;
      }
    }
  }

  auto countFeas = [&](int a, int b, Vec256* outMask, int& fc, uint64_t& dk, int& nd, int minNeed = 2) -> bool {
    int da = outDepths[a], db = outDepths[b];
    nd = max(da, db) + 1;
    if ((useK && nd > maxDepth) || (!useK && nd > dCap)) { fc = 0; return false; }
    dk = (useK && da != db) ? ((1ULL << nd) - sigK[a] - sigK[b]) : 0ULL;
    if (!useK || (uniformCap && dk == 0)) {
      if (outMask) { *outMask = cols[a] & cols[b]; fc = outMask->pop(); }
      else fc = cols[a].andPop(cols[b]);
      return fc >= minNeed;
    }
    int raw = cols[a].andPop(cols[b]);
    if (raw < minNeed) { fc = 0; return false; }
    fc = 0;
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t both = cols[a].w[wi] & cols[b].w[wi], keep = 0;
      while (both) {
        int bp = ctz64(both), r = (wi << 6) + bp;
        if (nd <= rMax(r) && (dk == 0 || dk <= rowCap[r] - rowK[r])) { keep |= 1ULL << bp; fc++; }
        both &= both - 1;
      }
      if (outMask) outMask->w[wi] = keep;
    }
    return fc >= minNeed;
  };

  auto scorePair = [&](int a, int b, int fc, int nd) -> int {
    int pa = pops[a], pb = pops[b];
    if (scoreMode == 0) return fc * 10 - (pa + pb - 2 * fc);
    if (scoreMode == 1) return fc * 1000 - min(pa - fc, pb - fc);
    if (scoreMode == 3) return (fc * 10000) / max(1, pa + pb - fc);
    if (scoreMode == 4) return fc * 1000 - nd * 500;
    uint32_t h = (uint32_t)(a * 2654435761U) ^ (uint32_t)(b * 40503U) ^ tieSeed;
    h ^= h >> 16; h *= 0x7feb352dU; h ^= h >> 15;
    return fc * 1024 - (pa + pb - 2 * fc) * 64 + (int)(h & 63U);
  };

  auto upperSc = [&](int minP) -> int {
    if (scoreMode == 0) return minP * 10;
    if (scoreMode == 3) return 10000;
    return scoreMode == 5 ? minP * 1024 + 64 : minP * 1000;
  };

  vector<int> bestSc(n, negInfScore), bestCnt(n, 0), bestP(n, -1), act, bCnt, bOff, bTmp, snapPop;
  bestSc.reserve(n + 12288); bestCnt.reserve(n + 12288); bestP.reserve(n + 12288);
  act.reserve(n * 8); snapPop.reserve(n * 8);
  int sortLen = 0;
  vector<vector<int32_t>> rowSigs(m);
  vector<uint16_t> hitCnt(n + 12288, 0);
  vector<uint32_t> hitStamp(n + 12288, 0);
  vector<int32_t> hitList;
  hitList.reserve(2048);
  uint32_t curStamp = 0;
  auto addToRows = [&](int sid) {
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t b = cols[sid].w[wi];
      while (b) { rowSigs[(wi << 6) + ctz64(b)].push_back((int32_t)sid); b &= b - 1; }
    }
  };
  for (int i = 0; i < n; i++) if (pops[i] >= 2) { act.push_back(i); addToRows(i); }

  auto upd = [&](int u, bool chk, bool eqOnly) {
    int pu = pops[u], bSc = negInfScore, bC = 1, bPt = -1;
    if (pu >= 2) {
      int du = outDepths[u];
      if (pu <= 32) {
        if (++curStamp == 0) { fill(hitStamp.begin(), hitStamp.end(), 0); curStamp = 1; }
        hitList.clear();
        for (int wi = 0; wi < wordCount; wi++) {
          uint64_t b = cols[u].w[wi];
          while (b) {
            int r = (wi << 6) + ctz64(b);
            auto& rs = rowSigs[r];
            size_t wr = 0;
            for (size_t k = 0; k < rs.size(); k++) {
              int32_t v = rs[k];
              if (pops[v] < 2 || !cols[v].hasBit(r)) continue;
              rs[wr++] = v;
              if (v == u) continue;
              if (hitStamp[v] != curStamp) { hitStamp[v] = curStamp; hitCnt[v] = 1; hitList.push_back(v); }
              else hitCnt[v]++;
            }
            rs.resize(wr);
            b &= b - 1;
          }
        }
        for (int32_t v : hitList) {
          int raw = hitCnt[v];
          if (raw < 2) continue;
          int pv = pops[v];
          if (pv < 2 || (eqOnly && outDepths[v] != du)) continue;
          int nd = max(du, outDepths[v]) + 1;
          if ((useK && nd > maxDepth) || (!useK && nd > dCap)) continue;
          int fc = raw;
          if (useK && (!uniformCap || du != outDepths[v])) {
            uint64_t dk = (du != outDepths[v]) ? ((1ULL << nd) - sigK[u] - sigK[v]) : 0ULL;
            fc = 0;
            for (int wi = 0; wi < wordCount; wi++) {
              uint64_t both = cols[u].w[wi] & cols[v].w[wi];
              while (both) {
                int r = (wi << 6) + ctz64(both);
                if (nd <= rMax(r) && (dk == 0 || dk <= rowCap[r] - rowK[r])) fc++;
                both &= both - 1;
              }
            }
            if (fc < 2) continue;
          }
          int sc = scorePair(u, v, fc, nd);
          if (chk && sc > bestSc[v]) { bestSc[v] = sc; bestCnt[v] = fc; bestP[v] = u; }
          if (sc > bSc) { bSc = sc; bC = fc; bPt = v; }
        }
      } else {
        int actLen = (int)act.size();
        for (int idx = 0; idx < actLen; idx++) {
          int v = act[idx];
          if (!chk && idx < sortLen && upperSc(min(pu, snapPop[idx])) < bSc) {
            idx = sortLen - 1;
            continue;
          }
          if (v == u) continue;
          int pv = pops[v];
          if (pv < 2 || (eqOnly && outDepths[v] != du)) continue;
          int up = upperSc(min(pu, pv));
          if (!chk) { if (up < bSc) continue; }
          else if (up < bSc && up < bestSc[v]) continue;
          int minNeed = 2;
          if (scoreMode == 0 && !chk && bSc > -1000000) {
            int64_t num = (int64_t)bSc + pu + pv;
            if (num > 0) {
              int need = (int)(num / 12) + 1;
              if (need > min(pu, pv)) continue;
              if (need > 2) minNeed = need;
            }
          }
          int fc = 0, nd = 0; uint64_t dk = 0;
          if (!countFeas(u, v, nullptr, fc, dk, nd, minNeed)) continue;
          int sc = scorePair(u, v, fc, nd);
          if (chk && sc > bestSc[v]) { bestSc[v] = sc; bestCnt[v] = fc; bestP[v] = u; }
          if (sc > bSc) { bSc = sc; bC = fc; bPt = v; }
        }
      }
    }
    bestSc[u] = bSc; bestCnt[u] = bC; bestP[u] = bPt;
  };

  int phases = (eqFirst && useK) ? 2 : 1;
  for (int ph = 0; ph < phases; ph++) {
    bool eqOnly = (phases == 2 && ph == 0);
    bucketSortDesc(act, pops, m, bCnt, bOff, bTmp, snapPop);
    sortLen = (int)act.size();
    for (int u : act) { bestSc[u] = negInfScore; bestCnt[u] = 0; bestP[u] = -1; }
    for (size_t i = 0; i < act.size(); i++) {
      int u = act[i], du = outDepths[u];
      for (size_t j = i + 1; j < act.size(); j++) {
        int v = act[j];
        if (eqOnly && outDepths[v] != du) continue;
        int fc = 0, nd = 0; uint64_t dk = 0;
        if (!countFeas(u, v, nullptr, fc, dk, nd)) continue;
        int sc = scorePair(u, v, fc, nd);
        if (sc > bestSc[u]) { bestSc[u] = sc; bestCnt[u] = fc; bestP[u] = v; }
        if (sc > bestSc[v]) { bestSc[v] = sc; bestCnt[v] = fc; bestP[v] = u; }
      }
    }
    int steps = 0;
    for (;;) {
      if (++steps >= 64) { steps = 0; bucketSortDesc(act, pops, m, bCnt, bOff, bTmp, snapPop); }
      int bu = -1, gSc = negInfScore, gc = 0, gd = 0; uint64_t gdk = 0; Vec256 gMask;
      for (;;) {
        bu = -1; gSc = negInfScore;
        for (int u : act) if (pops[u] >= 2 && bestCnt[u] >= 2 && bestSc[u] > gSc) { gSc = bestSc[u]; bu = u; }
        if (bu == -1) break;
        int bv = bestP[bu];
        if (bv == -1 || pops[bv] < 2 || (eqOnly && outDepths[bv] != outDepths[bu]) ||
            !countFeas(bu, bv, &gMask, gc, gdk, gd) || scorePair(bu, bv, gc, gd) != gSc) {
          upd(bu, false, eqOnly); continue;
        }
        break;
      }
      if (bu == -1) break;
      int bv = bestP[bu];
      cols[bu].xorWith(gMask); cols[bv].xorWith(gMask);
      if (gdk) {
        for (int wi = 0; wi < wordCount; wi++) {
          uint64_t bits = gMask.w[wi];
          while (bits) { rowK[(wi << 6) + ctz64(bits)] += gdk; bits &= bits - 1; }
        }
      }
      pops[bu] -= gc; pops[bv] -= gc;
      int newId = (int)cols.size();
      outGates.push_back({(int32_t)bu, (int32_t)bv}); outDepths.push_back(gd);
      cols.push_back(gMask); pops.push_back(gc);
      if (useK) sigK.push_back(1ULL << gd);
      if (useCancel) sigVals.push_back(sigVals[bu] ^ sigVals[bv]);
      bestSc.push_back(negInfScore); bestCnt.push_back(0); bestP.push_back(-1);
      hitCnt.push_back(0); hitStamp.push_back(0);
      upd(bu, false, eqOnly); upd(bv, false, eqOnly);
      if (gc >= 2) { upd(newId, true, eqOnly); act.push_back(newId); snapPop.push_back(gc); addToRows(newId); }
    }
  }

  vector<vector<int32_t>> rLists(m);
  for (size_t s = 0; s < cols.size(); s++) {
    if (!pops[s]) continue;
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t bits = cols[s].w[wi];
      while (bits) { rLists[(wi << 6) + ctz64(bits)].push_back((int32_t)s); bits &= bits - 1; }
    }
  }

  if (useCancel) {
    int cap = 1;
    while (cap < ((int)sigVals.size() + m) * 4 + 8) cap <<= 1;
    int mask = cap - 1;
    vector<int32_t> table(cap, noSignal);
    for (int s = 0; s < (int)sigVals.size(); s++) {
      int slot = (int)(sigVals[s].hashVal() & mask);
      while (table[slot] != noSignal) {
        if (sigVals[table[slot]] == sigVals[s]) {
          if (outDepths[s] < outDepths[table[slot]]) table[slot] = (int32_t)s;
          break;
        }
        slot = (slot + 1) & mask;
      }
      if (table[slot] == noSignal) table[slot] = (int32_t)s;
    }
    vector<int> ord(m); iota(ord.begin(), ord.end(), 0);
    sort(ord.begin(), ord.end(), [&](int a, int b) { return rLists[a].size() < rLists[b].size(); });
    for (int r : ord) {
      int rem = (int)rLists[r].size(), lim = rMax(r);
      if (rem == 1) { outSigs[r] = rLists[r][0]; continue; }
      const Vec256& tgt = uRows[r];
      int slot = (int)(tgt.hashVal() & mask), direct = noSignal;
      while (table[slot] != noSignal) {
        int id = table[slot];
        if (sigVals[id] == tgt && outDepths[id] <= lim) { direct = id; break; }
        slot = (slot + 1) & mask;
      }
      if (direct != noSignal) { outSigs[r] = (int32_t)direct; continue; }
      int fl = -1, fr = -1;
      if (rem >= 3) {
        for (int s = 0; s < (int)sigVals.size() && fl == -1; s++) {
          if (outDepths[s] >= lim) continue;
          Vec256 need = tgt ^ sigVals[s];
          int ns = (int)(need.hashVal() & mask);
          while (table[ns] != noSignal) {
            int p = table[ns];
            if (p != s && sigVals[p] == need) { if (outDepths[p] < lim) { fl = s; fr = p; } break; }
            ns = (ns + 1) & mask;
          }
        }
      }
      if (fl != -1) {
        int32_t id = emitGate(n, outGates, outDepths, (int32_t)fl, (int32_t)fr);
        sigVals.push_back(tgt); outSigs[r] = id;
        int ps = (int)(tgt.hashVal() & mask);
        while (table[ps] != noSignal) ps = (ps + 1) & mask;
        table[ps] = id;
        continue;
      }
      outSigs[r] = mergeMinDepth(rLists[r], outDepths, outGates, n);
    }
  } else {
    for (int r = 0; r < m; r++) outSigs[r] = mergeMinDepth(rLists[r], outDepths, outGates, n);
  }
  return true;
}

static int runLazyXorPass(int dim, vector<Vec256>& vecs, vector<int>& pops,
                          int minSave, vector<PairOp>& ops) {
  if (dim < 2) return 0;
  for (int i = 0; i < dim; i++) {
    interMatrix[i * maxDim + i] = 0;
    for (int j = i + 1; j < dim; j++) {
      uint16_t ov = (uint16_t)vecs[i].andPop(vecs[j]);
      interMatrix[i * maxDim + j] = interMatrix[j * maxDim + i] = ov;
    }
  }
  vector<int> bestSave(dim, minSave - 1), bestSrc(dim, -1);
  auto refresh = [&](int dst) {
    int bs = minSave - 1, bj = -1;
    if (pops[dst] > 1) {
      const uint16_t* row = &interMatrix[dst * maxDim];
      for (int src = 0; src < dim; src++) {
        if (src == dst || !pops[src]) continue;
        int sv = (int)row[src] * 2 - pops[src];
        if (sv > bs) { bs = sv; bj = src; }
      }
    }
    bestSave[dst] = bs; bestSrc[dst] = bj;
  };
  for (int i = 0; i < dim; i++) refresh(i);
  int done = 0;
  for (int step = 0; step < dim * 12; step++) {
    int bd = -1, gs = minSave - 1;
    for (int i = 0; i < dim; i++) if (bestSave[i] > gs) { gs = bestSave[i]; bd = i; }
    if (bd == -1) break;
    int src = bestSrc[bd];
    if (src == -1 || !pops[src] || pops[bd] <= 1 || (int)interMatrix[bd * maxDim + src] * 2 - pops[src] != gs) {
      refresh(bd); continue;
    }
    vecs[bd].xorWith(vecs[src]);
    int np = vecs[bd].pop(); pops[bd] = np;
    ops.push_back({(int32_t)bd, (int32_t)src}); done++;
    for (int k = 0; k < dim; k++) {
      if (k == bd) continue;
      uint16_t ov = (uint16_t)vecs[bd].andPop(vecs[k]);
      interMatrix[bd * maxDim + k] = interMatrix[k * maxDim + bd] = ov;
      if (pops[k] > 1) {
        int sv = (int)ov * 2 - np;
        if (np > 0 && sv > bestSave[k]) { bestSave[k] = sv; bestSrc[k] = bd; }
        else if (bestSrc[k] == bd) refresh(k);
      }
    }
    refresh(bd);
  }
  return done;
}

static void transposeVecs(int nRows, int nCols, const vector<Vec256>& in,
                          vector<Vec256>& out, vector<int>& pops) {
  out.assign(nCols, Vec256()); pops.assign(nCols, 0);
  for (int r = 0; r < nRows; r++) {
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t b = in[r].w[wi];
      while (b) { int c = (wi << 6) + ctz64(b); out[c].setBit(r); pops[c]++; b &= b - 1; }
    }
  }
}

static void tryAltRxCx(Candidate& cand, const vector<Vec256>& baseRows,
                       const vector<int>& r2u, const vector<int32_t>& sBit, int minSave) {
  int n = cand.numInputs, m = (int)baseRows.size();
  if (m < 2 || m > maxDim || n < 2 || n > maxDim) return;
  vector<Vec256> rows = baseRows, cols;
  vector<int> rp(m), cp;
  for (int r = 0; r < m; r++) rp[r] = rows[r].pop();
  vector<PairOp> rxOps, cxOps;
  for (int rnd = 0; rnd < 5; rnd++) {
    int rd = runLazyXorPass(m, rows, rp, minSave, rxOps);
    int cd = 0;
    if (rnd < 4 || rd > 0) {
      transposeVecs(m, n, rows, cols, cp);
      cd = runLazyXorPass(n, cols, cp, minSave, cxOps);
      if (cd > 0) transposeVecs(n, m, cols, rows, rp);
    }
    if (rd + cd == 0) break;
  }
  if (rxOps.empty() && cxOps.empty()) return;

  vector<Gate> gates;
  vector<int> depths(n, 0);
  vector<int32_t> curIn(n); iota(curIn.begin(), curIn.end(), 0);
  for (const PairOp& op : cxOps) curIn[op.src] = combineSig(n, gates, depths, curIn[op.src], curIn[op.dst]);

  vector<int> actCols, colMap(n, -1);
  for (int c = 0; c < n; c++) if (curIn[c] != zeroSignal) { colMap[c] = (int)actCols.size(); actCols.push_back(c); }
  int subN = (int)actCols.size();
  if (subN == 0) return;

  vector<Vec256> subRows;
  if (subN != n) {
    subRows.assign(m, Vec256());
    for (int r = 0; r < m; r++) {
      for (int wi = 0; wi < wordCount; wi++) {
        uint64_t b = rows[r].w[wi];
        while (b) { int c = (wi << 6) + ctz64(b); if (colMap[c] >= 0) subRows[r].setBit(colMap[c]); b &= b - 1; }
      }
    }
  } else subRows = move(rows);

  vector<Vec256> uSub; vector<int> sr2u; vector<int32_t> ssBit;
  buildUnique(subRows, uSub, sr2u, ssBit);
  vector<int> initD(subN), subDepths;
  for (int i = 0; i < subN; i++) initD[i] = depths[curIn[actCols[i]]];
  vector<int32_t> subUSigs; vector<Gate> subGates;
  if (!synthesizePaar(subN, uSub, initD, nullptr, cand.maxDepth, 0, false, false, 0, subUSigs, subGates, subDepths)) return;

  int baseOff = n + (int)gates.size();
  auto mapSig = [&](int32_t s) { return s == zeroSignal ? zeroSignal : (s < subN ? curIn[actCols[s]] : (int32_t)(baseOff + s - subN)); };
  for (const Gate& g : subGates) emitGate(n, gates, depths, mapSig(g.leftSig), mapSig(g.rightSig));
  vector<int32_t> rawCur = expandSigs(m, sr2u, ssBit, subUSigs), curSig(m);
  for (int r = 0; r < m; r++) curSig[r] = mapSig(rawCur[r]);
  for (int i = (int)rxOps.size() - 1; i >= 0; i--) {
    curSig[rxOps[i].dst] = combineSig(n, gates, depths, curSig[rxOps[i].dst], curSig[rxOps[i].src]);
  }
  finalizeAndKeep(cand, gates, expandSigs((int)cand.targetRows->size(), r2u, sBit, curSig));
}

static void tryDepthSafeRx(Candidate& cand, const vector<Vec256>& uRows,
                           const vector<int>& r2u, const vector<int32_t>& sBit) {
  int m = (int)uRows.size(), subCap = cand.maxDepth - 1;
  if (m < 2 || m > maxDim || cand.maxDepth < 2) return;
  vector<Vec256> rows = uRows;
  vector<int> rp(m), rMax(m, cand.maxDepth);
  for (int i = 0; i < m; i++) rp[i] = rows[i].pop();
  vector<uint8_t> isDst(m, 0), isSrc(m, 0);
  vector<PairOp> rxOps;
  for (int step = 0; step < m; step++) {
    int bi = -1, bj = -1, bs = 1;
    for (int i = 0; i < m; i++) {
      if (isDst[i] || isSrc[i] || rp[i] <= 1) continue;
      for (int j = 0; j < m; j++) {
        if (i == j || isDst[j] || !rp[j] || ceilLog2(rp[j]) > subCap) continue;
        int sv = rows[i].andPop(rows[j]) * 2 - rp[j];
        if (sv <= bs || ceilLog2(rp[i] - sv) > subCap) continue;
        bs = sv; bi = i; bj = j;
      }
    }
    if (bi == -1) break;
    rows[bi].xorWith(rows[bj]); rp[bi] = rows[bi].pop();
    isDst[bi] = isSrc[bj] = 1; rMax[bi] = rMax[bj] = subCap;
    rxOps.push_back({(int32_t)bi, (int32_t)bj});
  }
  if (rxOps.empty()) return;
  vector<int> initD(cand.numInputs, 0), depths;
  vector<int32_t> uSigs; vector<Gate> gates;
  if (!synthesizePaar(cand.numInputs, rows, initD, &rMax, cand.maxDepth, 0, false, false, 0, uSigs, gates, depths)) return;
  for (int i = (int)rxOps.size() - 1; i >= 0; i--) {
    int32_t a = uSigs[rxOps[i].dst], b = uSigs[rxOps[i].src];
    if (a == zeroSignal || b == zeroSignal || a == b) return;
    uSigs[rxOps[i].dst] = emitGate(cand.numInputs, gates, depths, a, b);
  }
  finalizeAndKeep(cand, gates, expandSigs((int)cand.targetRows->size(), r2u, sBit, uSigs));
}

static void tryAllComplement(Candidate& cand, const vector<Vec256>& uRows,
                             const vector<int>& r2u, const vector<int32_t>& sBit) {
  int m = (int)uRows.size();
  if (m < 2) return;
  Vec256 allMask; int totalOnes = 0;
  for (int r = 0; r < m; r++) { allMask.orWith(uRows[r]); totalOnes += uRows[r].pop(); }
  int allW = allMask.pop();
  if (allW < 2 || ceilLog2(allW) + 1 > cand.maxDepth) return;
  int flipOnes = allW, flipped = 0;
  vector<uint8_t> isFlip(m, 0);
  vector<Vec256> cRows; vector<int> cMap(m, -1); vector<int32_t> cSingle(m, noSignal);
  for (int r = 0; r < m; r++) {
    int ow = uRows[r].pop(), cw = allW - ow;
    Vec256 cv = uRows[r] ^ allMask;
    if (cw + 1 < ow) {
      isFlip[r] = 1; flipped++; flipOnes += cw + 1;
      if (cw == 0) cMap[r] = -2;
      else if (cw == 1) { cMap[r] = -1; cSingle[r] = (int32_t)cv.firstBit(); }
      else { cMap[r] = (int)cRows.size(); cRows.push_back(cv); }
    } else {
      flipOnes += ow; cMap[r] = (int)cRows.size(); cRows.push_back(uRows[r]);
    }
  }
  if (!flipped || flipOnes * 20 >= totalOnes * 19) return;
  int subD = cand.maxDepth - 1;
  if (subD < 1 && !cRows.empty()) return;
  vector<int> initD(cand.numInputs, 0), subDepths;
  vector<Gate> subGates; vector<int32_t> subSigs;
  if (!synthesizePaar(cand.numInputs, cRows, initD, nullptr, subD, 0, false, false, 0, subSigs, subGates, subDepths)) return;
  vector<int32_t> allList; allMask.toBits(allList);
  int32_t allSig = mergeMinDepth(allList, subDepths, subGates, cand.numInputs);
  vector<int32_t> uSigs(m);
  for (int r = 0; r < m; r++) {
    if (!isFlip[r]) uSigs[r] = subSigs[cMap[r]];
    else if (cMap[r] == -2) uSigs[r] = allSig;
    else uSigs[r] = emitGate(cand.numInputs, subGates, subDepths, allSig, cMap[r] == -1 ? cSingle[r] : subSigs[cMap[r]]);
  }
  finalizeAndKeep(cand, subGates, expandSigs((int)cand.targetRows->size(), r2u, sBit, uSigs));
}

static int32_t buildLeaveOneOut(const vector<int32_t>& bits, int lo, int hi, int n,
                                vector<Gate>& gates, vector<int>& depths, vector<int32_t>& leaveOut) {
  int span = hi - lo;
  if (span == 1) return bits[lo];
  if (span == 2) {
    leaveOut[lo] = bits[lo + 1]; leaveOut[lo + 1] = bits[lo];
    return emitGate(n, gates, depths, bits[lo], bits[lo + 1]);
  }
  int mid = (lo + hi) >> 1;
  int32_t leftAll = buildLeaveOneOut(bits, lo, mid, n, gates, depths, leaveOut);
  int32_t rightAll = buildLeaveOneOut(bits, mid, hi, n, gates, depths, leaveOut);
  for (int i = lo; i < mid; i++) leaveOut[i] = (mid - lo == 1) ? rightAll : emitGate(n, gates, depths, leaveOut[i], rightAll);
  for (int i = mid; i < hi; i++) leaveOut[i] = (hi - mid == 1) ? leftAll : emitGate(n, gates, depths, leftAll, leaveOut[i]);
  return emitGate(n, gates, depths, leftAll, rightAll);
}

static void tryLeaveOneOut(Candidate& cand, const vector<Vec256>& uRows,
                           const vector<int>& r2u, const vector<int32_t>& sBit) {
  int m = (int)uRows.size();
  if (m < 4) return;
  Vec256 allMask; for (int r = 0; r < m; r++) allMask.orWith(uRows[r]);
  int allW = allMask.pop(), hits = 0;
  if (allW < 3) return;
  for (int r = 0; r < m; r++) { int wt = uRows[r].pop(); if (wt == allW || wt == allW - 1) hits++; }
  if (hits * 2 < allW) return;
  vector<int32_t> actCols, leaveOut(allW, noSignal), uSigs(m), rowBits;
  allMask.toBits(actCols);
  vector<int> colPos(cand.numInputs, -1);
  for (int i = 0; i < allW; i++) colPos[actCols[i]] = i;
  vector<Gate> gates; vector<int> depths(cand.numInputs, 0);
  int32_t allSig = buildLeaveOneOut(actCols, 0, allW, cand.numInputs, gates, depths, leaveOut);
  for (int r = 0; r < m; r++) {
    Vec256 diff = uRows[r] ^ allMask; int dw = diff.pop();
    if (dw == 0) uSigs[r] = allSig;
    else if (dw == 1) uSigs[r] = leaveOut[colPos[diff.firstBit()]];
    else { uRows[r].toBits(rowBits); uSigs[r] = mergeMinDepth(rowBits, depths, gates, cand.numInputs); }
  }
  finalizeAndKeep(cand, gates, expandSigs((int)cand.targetRows->size(), r2u, sBit, uSigs));
}

static void tryRowDiffMst(Candidate& cand, const vector<Vec256>& uRows,
                          const vector<int>& r2u, const vector<int32_t>& sBit) {
  int m = (int)uRows.size();
  if (m < 2 || m > maxDim) return;
  int totalOnes = 0;
  vector<uint8_t> inTree(m, 0);
  vector<int> bestEdge(m), parent(m, -1), nDepth(m), order;
  order.reserve(m);
  for (int r = 0; r < m; r++) {
    int wt = uRows[r].pop(); totalOnes += wt;
    bestEdge[r] = wt; nDepth[r] = ceilLog2(wt);
  }
  int mstW = 0;
  for (int step = 0; step < m; step++) {
    int ch = -1, cw = 1000000;
    for (int r = 0; r < m; r++) if (!inTree[r] && bestEdge[r] < cw) { cw = bestEdge[r]; ch = r; }
    if (ch == -1) return;
    inTree[ch] = 1; order.push_back(ch); mstW += cw;
    int p = parent[ch];
    nDepth[ch] = p == -1 ? ceilLog2(cw) : max(nDepth[p], ceilLog2(cw)) + 1;
    if (nDepth[ch] > cand.maxDepth) return;
    for (int o = 0; o < m; o++) {
      if (inTree[o]) continue;
      int d = uRows[ch].xorPop(uRows[o]);
      if (d + 1 < bestEdge[o] && max(nDepth[ch], ceilLog2(d)) + 1 <= cand.maxDepth) { bestEdge[o] = d; parent[o] = ch; }
    }
  }
  if (totalOnes <= 18000 ? (mstW * 10 >= totalOnes * 9) : (mstW * 10 >= totalOnes * 7)) return;
  vector<Vec256> diffRows; vector<int> diffMap(m, -1); vector<int32_t> diffS(m, noSignal);
  for (int r : order) {
    Vec256 dv = parent[r] == -1 ? uRows[r] : (uRows[r] ^ uRows[parent[r]]);
    if (dv.pop() == 1) diffS[r] = (int32_t)dv.firstBit();
    else { diffMap[r] = (int)diffRows.size(); diffRows.push_back(dv); }
  }
  vector<int> initD(cand.numInputs, 0), depths;
  vector<Gate> gates; vector<int32_t> diffSigs;
  bool ok = false;
  if (cand.maxDepth >= maxDim) {
    ok = synthesizePaar(cand.numInputs, diffRows, initD, nullptr, max(1, cand.maxDepth - m), 0, false, false, 0, diffSigs, gates, depths);
  }
  if (!ok) {
    gates.clear(); depths = initD; diffSigs.resize(diffRows.size());
    vector<int32_t> bits;
    for (size_t i = 0; i < diffRows.size(); i++) { diffRows[i].toBits(bits); diffSigs[i] = mergeMinDepth(bits, depths, gates, cand.numInputs); }
  }
  vector<int32_t> uSigs(m, noSignal);
  for (int r : order) {
    int32_t ds = diffMap[r] == -1 ? diffS[r] : diffSigs[diffMap[r]];
    if (parent[r] == -1) uSigs[r] = ds;
    else {
      int32_t ps = uSigs[parent[r]];
      if (ps == ds || max(depths[ps], depths[ds]) + 1 > cand.maxDepth) return;
      uSigs[r] = emitGate(cand.numInputs, gates, depths, ps, ds);
    }
  }
  finalizeAndKeep(cand, gates, expandSigs((int)cand.targetRows->size(), r2u, sBit, uSigs));
}

static void tryLowRankFactor(Candidate& cand, const vector<Vec256>& uRows,
                             const vector<int>& r2u, const vector<int32_t>& sBit) {
  int m = (int)uRows.size();
  if (m < 4 || m > maxDim) return;
  int totalOnes = 0;
  vector<int> order(m);
  for (int r = 0; r < m; r++) { totalOnes += uRows[r].pop(); order[r] = r; }
  sort(order.begin(), order.end(), [&](int a, int b) { return uRows[a].pop() < uRows[b].pop(); });
  vector<Vec256> basis, pivV, pivC, rowC(m);
  vector<int> bId, pivB; vector<uint8_t> isB(m, 0);
  for (int r : order) {
    Vec256 cv = uRows[r], cc;
    for (size_t p = 0; p < pivV.size(); p++) if (cv.hasBit(pivB[p])) { cv.xorWith(pivV[p]); cc.xorWith(pivC[p]); }
    if (cv.isZero()) rowC[r] = cc;
    else {
      cc.setBit((int)basis.size()); basis.push_back(uRows[r]); bId.push_back(r);
      pivV.push_back(cv); pivC.push_back(cc); pivB.push_back(cv.firstBit()); isB[r] = 1;
    }
  }
  int rank = (int)basis.size();
  if (rank < 1 || rank * 4 > m * 3) return;
  int bOnes = 0, cOnes = 0;
  for (int b = 0; b < rank; b++) bOnes += basis[b].pop();
  vector<Vec256> depRows; vector<int> depIdx;
  for (int r = 0; r < m; r++) if (!isB[r]) { cOnes += rowC[r].pop(); depRows.push_back(rowC[r]); depIdx.push_back(r); }
  int bCap = cand.maxDepth - ceilLog2(rank);
  if (bOnes + cOnes >= totalOnes || bCap < 1) return;
  vector<int> bInit(cand.numInputs, 0), bDepths, cInit(rank), cDepths;
  vector<Gate> bGates, cGates; vector<int32_t> bSigs, cSigs;
  if (!synthesizePaar(cand.numInputs, basis, bInit, nullptr, bCap, 0, false, false, 0, bSigs, bGates, bDepths)) return;
  for (int b = 0; b < rank; b++) cInit[b] = bDepths[bSigs[b]];
  if (!synthesizePaar(rank, depRows, cInit, nullptr, cand.maxDepth, 0, false, false, 0, cSigs, cGates, cDepths)) return;
  int baseOff = cand.numInputs + (int)bGates.size();
  auto mapC = [&](int32_t s) { return s < rank ? bSigs[s] : (int32_t)(baseOff + s - rank); };
  for (const Gate& g : cGates) bGates.push_back({mapC(g.leftSig), mapC(g.rightSig)});
  vector<int32_t> uSigs(m);
  for (int b = 0; b < rank; b++) uSigs[bId[b]] = bSigs[b];
  for (size_t d = 0; d < depIdx.size(); d++) uSigs[depIdx[d]] = mapC(cSigs[d]);
  finalizeAndKeep(cand, bGates, expandSigs((int)cand.targetRows->size(), r2u, sBit, uSigs));
}

static void tryTransposePaar(Candidate& cand) {
  int n = cand.numInputs, m = (int)cand.targetRows->size();
  if (n < 2 || m < 2) return;
  vector<Vec256> tRows, nzRows, tUniq;
  vector<int> tPops, nzMap(n, -1), tR2U; vector<int32_t> tSingle;
  transposeVecs(m, n, *cand.targetRows, tRows, tPops);
  for (int c = 0; c < n; c++) if (tPops[c]) { nzMap[c] = (int)nzRows.size(); nzRows.push_back(tRows[c]); }
  buildUnique(nzRows, tUniq, tR2U, tSingle);
  vector<int> initD(m, 0), tDepths; vector<Gate> tGates; vector<int32_t> tUSigs;
  if (!synthesizePaar(m, tUniq, initD, nullptr, cand.maxDepth, 0, false, false, 0, tUSigs, tGates, tDepths)) return;
  vector<int32_t> tOut = expandSigs((int)nzRows.size(), tR2U, tSingle, tUSigs);
  vector<vector<int32_t>> inc(m + tGates.size());
  for (int c = 0; c < n; c++) if (tPops[c]) inc[tOut[nzMap[c]]].push_back((int32_t)c);
  vector<Gate> outGates; vector<int> outDepths(n, 0);
  for (int g = (int)tGates.size() - 1; g >= 0; g--) {
    if (inc[m + g].empty()) continue;
    int32_t ms = mergeMinDepth(inc[m + g], outDepths, outGates, n);
    if (ms != noSignal) { inc[tGates[g].leftSig].push_back(ms); inc[tGates[g].rightSig].push_back(ms); }
  }
  vector<int32_t> outSigs(m);
  for (int r = 0; r < m; r++) {
    if (inc[r].empty()) return;
    outSigs[r] = mergeMinDepth(inc[r], outDepths, outGates, n);
  }
  finalizeAndKeep(cand, outGates, outSigs);
}

static Circuit solveCase(int n, const vector<Vec256>& targets, int maxDepth) {
  int naiveBound = 0, maxRowD = 0;
  for (const Vec256& row : targets) {
    int wt = row.pop();
    if (wt > 1) naiveBound += wt - 1;
    maxRowD = max(maxRowD, ceilLog2(wt));
  }
  Candidate cand{n, maxDepth, naiveBound + 1, &targets, {}};
  Circuit naive = buildNaive(n, targets);
  finalizeAndKeep(cand, naive.gates, naive.outSigs);

  vector<Vec256> uRows; vector<int> r2u; vector<int32_t> sBit;
  buildUnique(targets, uRows, r2u, sBit);
  if (uRows.empty()) return cand.bestCircuit;
  int totalOnes = 0; for (const Vec256& r : uRows) totalOnes += r.pop();
  vector<int> initD(n, 0), tmpD; vector<Gate> tmpG; vector<int32_t> tmpS;
  auto tryPaar = [&](int mode, bool eqF, bool cancel, uint32_t seed) {
    if (synthesizePaar(n, uRows, initD, nullptr, maxDepth, mode, eqF, cancel, seed, tmpS, tmpG, tmpD)) {
      finalizeAndKeep(cand, tmpG, expandSigs((int)targets.size(), r2u, sBit, tmpS));
    }
  };

  int slack = maxDepth - maxRowD;
  bool useAlt = (slack >= 3 && totalOnes >= 1000 && uRows.size() >= 16);
  if (useAlt) {
    tryAltRxCx(cand, uRows, r2u, sBit, slack >= 6 ? 8 : (slack >= 4 ? 14 : 20));
    if (slack >= 6) {
      tryAltRxCx(cand, uRows, r2u, sBit, 6);
      tryAltRxCx(cand, uRows, r2u, sBit, 11);
    } else if (slack >= 4 && totalOnes <= 20000) {
      tryAltRxCx(cand, uRows, r2u, sBit, 10);
    }
  } else if (slack >= 1 && slack <= 2 && totalOnes >= 2000) {
    tryDepthSafeRx(cand, uRows, r2u, sBit);
  }
  if (!useAlt || totalOnes <= 20000 || cand.bestGateCount > naiveBound) tryPaar(0, false, false, 0);
  if (maxDepth <= 16 && totalOnes <= 18000) tryPaar(0, true, false, 0);
  if (totalOnes <= 14000) {
    tryPaar(1, false, false, 0);
    tryPaar(4, false, false, 0);
  }
  if (totalOnes <= 11000 && slack == 0) tryPaar(1, true, false, 0);
  if (totalOnes <= 5000) { tryPaar(3, false, true, 0); tryPaar(0, false, true, 0); }
  if (uRows.size() <= 64 && n <= 64 && totalOnes <= 1200) {
    for (uint32_t s = 1; s <= 32; s++) tryPaar(5, false, true, s * 2654435761U);
  }
  tryAllComplement(cand, uRows, r2u, sBit);
  tryLeaveOneOut(cand, uRows, r2u, sBit);
  tryRowDiffMst(cand, uRows, r2u, sBit);
  tryLowRankFactor(cand, uRows, r2u, sBit);
  if (totalOnes <= 14000 || (int)targets.size() != n) tryTransposePaar(cand);
  return cand.bestCircuit;
}

int main() {
  FastInput input; input.readAll();
  FastOutput output;
  int caseCount = input.nextInt();
  for (int i = 0; i < caseCount; i++) {
    int n = input.nextInt(), m = input.nextInt(), d = input.nextInt();
    vector<Vec256> rows(m);
    for (int r = 0; r < m; r++) rows[r] = input.nextRow(n);
    output.writeCircuit(solveCase(n, rows, d));
  }
  output.flush(true);
  return 0;
}
