#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>

const int MAX_WORDS = 512;
const int MAX_WORD_LEN = 12;
const int MAX_TAPE_LEN = MAX_WORDS * MAX_WORD_LEN + 64;
const int HASH_SIZE = 2048;
const int HASH_MASK = HASH_SIZE - 1;
const int DIR_SIZE = 4096;
const int READ_BUF_CAP = 1 << 18;
const int WRITE_BUF_CAP = 1 << 18;
const int MAX_SPARSE_EDGES = MAX_WORDS * 64;
const char ALPHABET[4] = {'a', 'b', 'c', 'd'};
const int EDGE_PENALTY[MAX_WORD_LEN] = {4096, 1024, 256, 64, 16, 4, 2, 1, 0, 0, 0, 0};

char readBuf[READ_BUF_CAP], writeBuf[WRITE_BUF_CAP];
int readPos, readLen, writePos;

inline int readByte() {
  if (readPos >= readLen) {
    readLen = (int)std::fread(readBuf, 1, READ_BUF_CAP, stdin);
    readPos = 0;
    if (!readLen) return -1;
  }
  return (unsigned char)readBuf[readPos++];
}

inline bool readInt(int &value) {
  int ch = readByte();
  while (ch >= 0 && ch <= 32) ch = readByte();
  if (ch < 0) return false;
  bool neg = false;
  if (ch == '-') { neg = true; ch = readByte(); }
  int acc = 0;
  while (ch >= '0' && ch <= '9') { acc = acc * 10 + (ch - '0'); ch = readByte(); }
  value = neg ? -acc : acc;
  return true;
}

inline void readWord(uint8_t *dst, int &length) {
  int ch = readByte();
  while (ch >= 0 && ch <= 32) ch = readByte();
  int len = 0;
  while (ch > 32) {
    if (ch >= 'a' && ch <= 'd' && len < MAX_WORD_LEN) dst[len++] = (uint8_t)(ch - 'a');
    ch = readByte();
  }
  length = len;
}

inline void flushOut() {
  if (writePos > 0) { std::fwrite(writeBuf, 1, (size_t)writePos, stdout); writePos = 0; }
}

inline void writeChar(char ch) {
  if (writePos >= WRITE_BUF_CAP) flushOut();
  writeBuf[writePos++] = ch;
}

inline void writeStr(const char *text, int len) {
  if (writePos + len > WRITE_BUF_CAP) flushOut();
  std::memcpy(writeBuf + writePos, text, (size_t)len);
  writePos += len;
}

inline void writeInt(int value) {
  char digits[16];
  int cnt = 0;
  if (value == 0) { writeChar('0'); return; }
  if (value < 0) { writeChar('-'); value = -value; }
  while (value > 0) { digits[cnt++] = (char)('0' + value % 10); value /= 10; }
  if (writePos + cnt > WRITE_BUF_CAP) flushOut();
  while (cnt > 0) writeBuf[writePos++] = digits[--cnt];
}

inline uint32_t maskForLen(int len) { return (1u << (len << 1)) - 1u; }

uint32_t rngState = 2463534242u;
inline uint32_t nextRand() {
  uint32_t state = rngState;
  state ^= state << 13;
  state ^= state >> 17;
  state ^= state << 5;
  return rngState = state;
}

uint8_t wordCh[MAX_WORDS][MAX_WORD_LEN];
int wordLen[MAX_WORDS], wordOrder[MAX_WORDS], wordTotalLen, numWords, capK = 1;
uint32_t wordCode[MAX_WORDS];

int bestLen, curLen, trialLen;
uint8_t bestStr[MAX_TAPE_LEN], curStr[MAX_TAPE_LEN], trialStr[MAX_TAPE_LEN];
int bestPos[MAX_WORDS], curPos[MAX_WORDS], trialPos[MAX_WORDS];

bool bAlive[MAX_WORDS], bExcluded[MAX_WORDS], groupSeen[MAX_WORDS];
int bPar[MAX_WORDS], bDelta[MAX_WORDS], bLen[MAX_WORDS], bWordCnt[MAX_WORDS];
uint8_t bPrefCh[MAX_WORDS][MAX_WORD_LEN], bSuffCh[MAX_WORDS][MAX_WORD_LEN];
uint16_t bPrefDp[MAX_WORDS][MAX_WORD_LEN], bSuffDp[MAX_WORDS][MAX_WORD_LEN];
int bPrefLen[MAX_WORDS], bSuffLen[MAX_WORDS];
uint32_t bPrefCode[MAX_WORDS], bSuffCode[MAX_WORDS];
uint16_t bPrefMax[MAX_WORDS], bSuffMax[MAX_WORDS];

int activeList[MAX_WORDS], activeCnt, deferredList[MAX_WORDS], deferredCnt, blockBase[MAX_WORDS];
uint8_t tapeCh[MAX_TAPE_LEN], newTapeCh[MAX_TAPE_LEN];
uint16_t tapeDp[MAX_TAPE_LEN], newTapeDp[MAX_TAPE_LEN];
int tapeBlock[MAX_TAPE_LEN], tapeEnd[MAX_TAPE_LEN], tapeLen;
bool tapeDirty = true;

int htStamp[HASH_SIZE], htHead[HASH_SIZE], dirStamp[DIR_SIZE], dirHead[DIR_SIZE], curStamp;
uint32_t htKey[HASH_SIZE];
int bktNext[MAX_WORDS];

int compactPref[MAX_TAPE_LEN + 1], crossCnt[MAX_TAPE_LEN + 1];
int tmpStack[MAX_WORDS], sortBuf[MAX_WORDS];

int keptIds[MAX_WORDS], remIds[MAX_WORDS];
int scsOut[MAX_WORDS], scsIn[MAX_WORDS], scsHead[MAX_WORDS], scsTail[MAX_WORDS];
int scsPath[MAX_WORDS], scsPathPos[MAX_WORDS], scsSeg[MAX_WORDS], scsOutDeg[MAX_WORDS];
int outCandHead[MAX_WORDS], inCandHead[MAX_WORDS];
int outCandNext[MAX_SPARSE_EDGES], outCandTo[MAX_SPARSE_EDGES];
int inCandNext[MAX_SPARSE_EDGES], inCandFrom[MAX_SPARSE_EDGES];
int outEdgeCnt, inEdgeCnt;

struct KmerIndex {
  int span;
  int curStamp;
  int stamp[DIR_SIZE];
  int head[DIR_SIZE];
  int prev[MAX_TAPE_LEN];
  int next[MAX_TAPE_LEN];

  inline int keyAt(const uint8_t *str) const {
    int key = str[0] | (str[1] << 2) | (str[2] << 4) | (str[3] << 6);
    if (span == 6) key |= (str[4] << 8) | (str[5] << 10);
    return key;
  }

  inline bool saturatedAt(const uint16_t *dp, uint16_t kLimit) const {
    if (dp[0] >= kLimit || dp[1] >= kLimit || dp[2] >= kLimit || dp[3] >= kLimit) return true;
    return span == 6 && (dp[4] >= kLimit || dp[5] >= kLimit);
  }

  void build(const uint8_t *str, const uint16_t *dp, int len, bool checkBlockEnd) {
    ++curStamp;
    uint16_t kLimit = (uint16_t)capK;
    for (int pos = 0; pos + span <= len; ++pos) {
      if (checkBlockEnd && pos + span > tapeEnd[pos]) continue;
      if (saturatedAt(dp + pos, kLimit)) continue;
      int key = keyAt(str + pos);
      int oldHead = (stamp[key] == curStamp) ? head[key] : -1;
      stamp[key] = curStamp;
      head[key] = pos;
      next[pos] = oldHead;
      prev[pos] = -1;
      if (oldHead >= 0) prev[oldHead] = pos;
    }
  }

  inline void unlink(int key, int pos) {
    int pr = prev[pos], nx = next[pos];
    if (pr >= 0) next[pr] = nx; else head[key] = nx;
    if (nx >= 0) prev[nx] = pr;
  }
};

KmerIndex kmer4{4, 0, {}, {}, {}, {}};
KmerIndex kmer6{6, 0, {}, {}, {}, {}};

inline int findRoot(int node) {
  int cur = node, top = 0;
  while (bPar[cur] != cur) { tmpStack[top++] = cur; cur = bPar[cur]; }
  int root = cur;
  while (top > 0) {
    int child = tmpStack[--top];
    bDelta[child] += bDelta[bPar[child]];
    bPar[child] = root;
  }
  return root;
}

inline void updatePrefStats(int blk) {
  int pl = bPrefLen[blk];
  uint32_t code = 0;
  uint16_t maxD = 0;
  for (int j = 0; j < pl; ++j) {
    code |= (uint32_t)bPrefCh[blk][j] << (j << 1);
    if (bPrefDp[blk][j] > maxD) maxD = bPrefDp[blk][j];
  }
  bPrefCode[blk] = code;
  bPrefMax[blk] = maxD;
}

inline void updateSuffStats(int blk) {
  int sl = bSuffLen[blk];
  uint32_t code = 0;
  uint16_t maxD = 0;
  for (int j = 0; j < sl; ++j) {
    code |= (uint32_t)bSuffCh[blk][j] << (j << 1);
    if (bSuffDp[blk][j] > maxD) maxD = bSuffDp[blk][j];
  }
  bSuffCode[blk] = code;
  bSuffMax[blk] = maxD;
}

inline uint16_t prefixMaxForOv(int blk, int ov) {
  if (ov == bPrefLen[blk]) return bPrefMax[blk];
  uint16_t maxD = 0;
  for (int j = 0; j < ov; ++j) if (bPrefDp[blk][j] > maxD) maxD = bPrefDp[blk][j];
  return maxD;
}

inline uint16_t suffixMaxForOv(int blk, int ov) {
  int sl = bSuffLen[blk];
  if (ov == sl) return bSuffMax[blk];
  uint16_t maxD = 0;
  for (int j = sl - ov; j < sl; ++j) if (bSuffDp[blk][j] > maxD) maxD = bSuffDp[blk][j];
  return maxD;
}

inline bool canOverlapExact(int leftBlk, int rightBlk, int ov) {
  int leftOff = bSuffLen[leftBlk] - ov;
  uint16_t kLimit = (uint16_t)capK;
  for (int j = 0; j < ov; ++j) {
    if (bSuffDp[leftBlk][leftOff + j] + bPrefDp[rightBlk][j] > kLimit) return false;
  }
  return true;
}

inline void htInsert(uint32_t key, int node) {
  int slot = (int)((key * 2654435761u) >> 21) & HASH_MASK;
  while (htStamp[slot] == curStamp && htKey[slot] != key) slot = (slot + 1) & HASH_MASK;
  if (htStamp[slot] != curStamp) {
    htStamp[slot] = curStamp;
    htKey[slot] = key;
    htHead[slot] = node;
    bktNext[node] = -1;
  } else {
    bktNext[node] = htHead[slot];
    htHead[slot] = node;
  }
}

inline int htFindSlot(uint32_t key) {
  int slot = (int)((key * 2654435761u) >> 21) & HASH_MASK;
  while (htStamp[slot] == curStamp) {
    if (htKey[slot] == key) return slot;
    slot = (slot + 1) & HASH_MASK;
  }
  return -1;
}

inline void bucketInsert(bool useDirect, uint32_t key, int node) {
  if (useDirect) {
    if (dirStamp[key] != curStamp) {
      dirStamp[key] = curStamp;
      dirHead[key] = node;
      bktNext[node] = -1;
    } else {
      bktNext[node] = dirHead[key];
      dirHead[key] = node;
    }
  } else {
    htInsert(key, node);
  }
}

inline int bucketHead(bool useDirect, uint32_t key, int &slot) {
  if (useDirect) {
    slot = (int)key;
    return (dirStamp[key] == curStamp) ? dirHead[key] : -1;
  }
  slot = htFindSlot(key);
  return (slot >= 0) ? htHead[slot] : -1;
}

inline void setBucketHead(bool useDirect, int slot, int node) {
  if (useDirect) dirHead[slot] = node; else htHead[slot] = node;
}

inline void keepIfBetter(int len, const uint8_t *str, const int *pos) {
  if (len < bestLen) {
    bestLen = len;
    std::memcpy(bestStr, str, (size_t)len);
    std::memcpy(bestPos, pos, (size_t)numWords * sizeof(int));
  }
}

void initBlocks(const int *orderArr) {
  for (int i = 0; i < numWords; ++i) {
    bAlive[i] = true;
    bExcluded[i] = false;
    bPar[i] = i;
    bDelta[i] = 0;
    int wl = wordLen[i];
    bLen[i] = bPrefLen[i] = bSuffLen[i] = wl;
    bWordCnt[i] = 1;
    for (int j = 0; j < wl; ++j) {
      bPrefCh[i][j] = bSuffCh[i][j] = wordCh[i][j];
      bPrefDp[i][j] = bSuffDp[i][j] = 1;
    }
    bPrefCode[i] = bSuffCode[i] = wordCode[i];
    bPrefMax[i] = bSuffMax[i] = 1;
    wordOrder[i] = orderArr[i];
  }
  tapeDirty = true;
}

void prestackDuplicates() {
  for (int i = 0; i < numWords; ++i) groupSeen[i] = false;
  for (int i = 0; i < numWords; ++i) {
    if (groupSeen[i] || bExcluded[i]) continue;
    groupSeen[i] = true;
    int root = i, cnt = 1, wl = wordLen[i];
    uint32_t code = wordCode[i];
    for (int j = i + 1; j < numWords; ++j) {
      if (!groupSeen[j] && !bExcluded[j] && wordLen[j] == wl && wordCode[j] == code) {
        groupSeen[j] = true;
        if (cnt < capK) {
          bPar[j] = root;
          bDelta[j] = 0;
          bAlive[j] = false;
          ++cnt;
          ++bWordCnt[root];
          for (int p = 0; p < wl; ++p) { ++bPrefDp[root][p]; ++bSuffDp[root][p]; }
          bPrefMax[root] = bSuffMax[root] = (uint16_t)cnt;
        } else {
          root = j;
          cnt = 1;
        }
      }
    }
  }
  tapeDirty = true;
}

void rebuildTape() {
  activeCnt = 0;
  int total = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int blk = wordOrder[idx];
    if (bAlive[blk] && !bExcluded[blk]) {
      activeList[activeCnt++] = blk;
      blockBase[blk] = total;
      int blkLen = bLen[blk];
      for (int j = 0; j < blkLen; ++j) {
        tapeDp[total + j] = 0;
        tapeBlock[total + j] = blk;
        tapeEnd[total + j] = total + blkLen;
      }
      total += blkLen;
    }
  }
  tapeLen = total;
  for (int i = 0; i < numWords; ++i) {
    if (bExcluded[i]) continue;
    int start = blockBase[findRoot(i)] + bDelta[i];
    int wl = wordLen[i];
    for (int j = 0; j < wl; ++j) { tapeCh[start + j] = wordCh[i][j]; ++tapeDp[start + j]; }
  }
  for (int ai = 0; ai < activeCnt; ++ai) {
    int blk = activeList[ai], base = blockBase[blk], blkLen = bLen[blk];
    int pl = blkLen < MAX_WORD_LEN ? blkLen : MAX_WORD_LEN;
    bPrefLen[blk] = bSuffLen[blk] = pl;
    int suffOff = base + blkLen - pl;
    for (int j = 0; j < pl; ++j) {
      bPrefCh[blk][j] = tapeCh[base + j];
      bPrefDp[blk][j] = tapeDp[base + j];
      bSuffCh[blk][j] = tapeCh[suffOff + j];
      bSuffDp[blk][j] = tapeDp[suffOff + j];
    }
    updatePrefStats(blk);
    updateSuffStats(blk);
  }
  tapeDirty = false;
}

int scorePlacement(int off, int wl, int blkLen, const uint16_t *dpPtr, int mode) {
  int maxD = 0, sumD = 0, satEdge = 0;
  for (int j = 0; j < wl; ++j) {
    int depth = dpPtr[j];
    if (depth > maxD) maxD = depth;
    sumD += depth;
    if (depth + 1 == capK) {
      int posInBlk = off + j;
      int dist = posInBlk < blkLen - 1 - posInBlk ? posInBlk : blkLen - 1 - posInBlk;
      satEdge += dist < MAX_WORD_LEN ? EDGE_PENALTY[dist] : 1;
    }
  }
  int edgeBase = (off == 0 ? 200 : 0) + (off + wl == blkLen ? 200 : 0);
  if (mode == 2) return satEdge * 2 + edgeBase - sumD * 8 - maxD * 16;
  return satEdge * 2 + edgeBase + maxD * 32 + sumD * 4;
}

int findSlotInIndex(KmerIndex &idx, const uint8_t *str, uint16_t *dp, int len, int wl,
                    const uint8_t *wch, int skipBlock, int avoidStart, int avoidEnd,
                    int embedMode, int maxProbes, bool isBlockTape) {
  uint16_t kLimit = (uint16_t)capK;
  int key = idx.keyAt(wch);
  if (idx.stamp[key] != idx.curStamp) return -1;
  int bestPosFound = -1, bestScore = 2000000000, probes = 0;
  int pos = idx.head[key];
  while (pos >= 0) {
    int nextPos = idx.next[pos];
    bool disjoint = (avoidEnd <= avoidStart) || (pos + wl <= avoidStart || pos >= avoidEnd);
    if (disjoint && ((isBlockTape && !bAlive[tapeBlock[pos]]) || idx.saturatedAt(dp + pos, kLimit))) {
      idx.unlink(key, pos);
      pos = nextPos;
      continue;
    }
    bool inside = isBlockTape ? (tapeBlock[pos] != skipBlock && pos + wl <= tapeEnd[pos])
                              : (disjoint && pos + wl <= len);
    if (inside) {
      bool match = true;
      int maxD = 0, sumD = 0;
      for (int j = 0; j < wl; ++j) {
        if (str[pos + j] != wch[j] || dp[pos + j] >= kLimit) { match = false; break; }
        if (dp[pos + j] > maxD) maxD = dp[pos + j];
        sumD += dp[pos + j];
      }
      if (match) {
        if (embedMode == 0) return pos;
        int sc;
        if (isBlockTape) {
          int host = tapeBlock[pos];
          sc = scorePlacement(pos - blockBase[host], wl, bLen[host], dp + pos, embedMode);
        } else if (embedMode == 3) {
          sc = maxD * 64 + sumD;
        } else {
          sc = (embedMode == 2) ? -sumD : sumD;
        }
        if (sc < bestScore) { bestScore = sc; bestPosFound = pos; }
        if (++probes >= maxProbes) break;
      }
    }
    pos = nextPos;
  }
  return bestPosFound;
}

bool embedWordFromIndex(int wordIdx, int embedMode) {
  int wl = wordLen[wordIdx];
  KmerIndex &idx = (wl >= 6) ? kmer6 : kmer4;
  int maxProbes = (embedMode == 0) ? 1 : 16;
  int bestSlot = findSlotInIndex(idx, tapeCh, tapeDp, tapeLen, wl, wordCh[wordIdx],
                                 wordIdx, 0, 0, embedMode, maxProbes, true);
  if (bestSlot < 0) return false;
  int host = tapeBlock[bestSlot];
  for (int j = 0; j < wl; ++j) ++tapeDp[bestSlot + j];
  int off = bestSlot - blockBase[host];
  bPar[wordIdx] = host;
  bDelta[wordIdx] = off;
  bAlive[wordIdx] = false;
  bExcluded[wordIdx] = false;
  bWordCnt[host] += bWordCnt[wordIdx];
  int pl = bPrefLen[host];
  if (off < pl) {
    int lim = off + wl < pl ? off + wl : pl;
    for (int j = off; j < lim; ++j) bPrefDp[host][j] = tapeDp[blockBase[host] + j];
    updatePrefStats(host);
  }
  int suffStart = bLen[host] - bSuffLen[host];
  if (off + wl > suffStart) {
    int st = off > suffStart ? off : suffStart;
    int en = off + wl < bLen[host] ? off + wl : bLen[host];
    for (int j = st; j < en; ++j) bSuffDp[host][j - suffStart] = tapeDp[blockBase[host] + j];
    updateSuffStats(host);
  }
  return true;
}

void embedAllWithLength(int targetLen, int embedMode) {
  bool needK4 = false, needK6 = false, hasCand = false;
  for (int idx = 0; idx < numWords; ++idx) {
    int w = wordOrder[idx];
    if (bAlive[w] && !bExcluded[w] && bWordCnt[w] == 1 && (!targetLen || wordLen[w] == targetLen)) {
      hasCand = true;
      if (wordLen[w] >= 6) needK6 = true; else needK4 = true;
    }
  }
  if (!hasCand) return;
  if (tapeDirty) rebuildTape();
  if (needK4) kmer4.build(tapeCh, tapeDp, tapeLen, true);
  if (needK6) kmer6.build(tapeCh, tapeDp, tapeLen, true);
  for (int ai = 0; ai < activeCnt; ++ai) {
    int w = activeList[ai];
    if (bAlive[w] && bWordCnt[w] == 1 && (!targetLen || wordLen[w] == targetLen)) {
      embedWordFromIndex(w, embedMode);
    }
  }
}

void embedDeferredWords(int embedMode) {
  if (!deferredCnt) return;
  rebuildTape();
  kmer4.build(tapeCh, tapeDp, tapeLen, true);
  kmer6.build(tapeCh, tapeDp, tapeLen, true);
  for (int di = 0; di < deferredCnt; ++di) {
    int w = deferredList[di];
    if (!embedWordFromIndex(w, embedMode)) { bExcluded[w] = false; bAlive[w] = true; }
  }
  tapeDirty = true;
}

void mergeBlocks(int leftBlk, int rightBlk, int ov) {
  int leftLen = bLen[leftBlk], rightLen = bLen[rightBlk];
  int shift = leftLen - ov, newLen = leftLen + rightLen - ov;
  int newPL = newLen < MAX_WORD_LEN ? newLen : MAX_WORD_LEN;
  uint8_t npCh[MAX_WORD_LEN], nsCh[MAX_WORD_LEN];
  uint16_t npDp[MAX_WORD_LEN], nsDp[MAX_WORD_LEN];
  for (int j = 0; j < newPL; ++j) {
    if (j < leftLen) {
      npCh[j] = bPrefCh[leftBlk][j];
      npDp[j] = (uint16_t)(bPrefDp[leftBlk][j] + (j >= shift ? bPrefDp[rightBlk][j - shift] : 0));
    } else {
      npCh[j] = bPrefCh[rightBlk][j - shift];
      npDp[j] = bPrefDp[rightBlk][j - shift];
    }
  }
  int newSuffStart = newLen - newPL;
  int rightSuffStart = rightLen - bSuffLen[rightBlk];
  int leftSuffStart = leftLen - bSuffLen[leftBlk];
  for (int j = 0; j < newPL; ++j) {
    int pos = newSuffStart + j;
    if (pos >= shift) {
      int rj = pos - shift - rightSuffStart;
      nsCh[j] = bSuffCh[rightBlk][rj];
      nsDp[j] = (uint16_t)(bSuffDp[rightBlk][rj] + (pos < leftLen ? bSuffDp[leftBlk][pos - leftSuffStart] : 0));
    } else {
      nsCh[j] = bSuffCh[leftBlk][pos - leftSuffStart];
      nsDp[j] = bSuffDp[leftBlk][pos - leftSuffStart];
    }
  }
  for (int j = 0; j < newPL; ++j) {
    bPrefCh[leftBlk][j] = npCh[j];
    bPrefDp[leftBlk][j] = npDp[j];
    bSuffCh[leftBlk][j] = nsCh[j];
    bSuffDp[leftBlk][j] = nsDp[j];
  }
  bPrefLen[leftBlk] = bSuffLen[leftBlk] = newPL;
  updatePrefStats(leftBlk);
  updateSuffStats(leftBlk);
  bLen[leftBlk] = newLen;
  bWordCnt[leftBlk] += bWordCnt[rightBlk];
  bPar[rightBlk] = leftBlk;
  bDelta[rightBlk] = shift;
  bAlive[rightBlk] = false;
  tapeDirty = true;
}

void mergeAtOverlap(int ov, int mergeMode, bool roundRobin) {
  uint16_t kLimit = (uint16_t)capK;
  uint32_t mask = maskForLen(ov);
  activeCnt = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int blk = wordOrder[idx];
    if (bAlive[blk] && !bExcluded[blk] && bLen[blk] >= ov) activeList[activeCnt++] = blk;
  }
  if (activeCnt <= 1) return;
  bool useDirect = ov <= 6;
  ++curStamp;
  for (int ai = 0; ai < activeCnt; ++ai) {
    int blk = activeList[ai];
    if (prefixMaxForOv(blk, ov) < kLimit) bucketInsert(useDirect, bPrefCode[blk] & mask, blk);
  }
  int maxProbes = (mergeMode == 0) ? 1 : (capK <= 6 ? 24 : 12);
  bool anyMerged = true;
  while (anyMerged) {
    anyMerged = false;
    for (int ai = 0; ai < activeCnt; ++ai) {
      int leftBlk = activeList[ai];
      do {
        if (!bAlive[leftBlk] || bLen[leftBlk] < ov) break;
        uint16_t suffMax = suffixMaxForOv(leftBlk, ov);
        if (suffMax >= kLimit) break;
        int sl = bSuffLen[leftBlk], slot = -1;
        uint32_t key = (bSuffCode[leftBlk] >> ((sl - ov) << 1)) & mask;
        int rightBlk = bucketHead(useDirect, key, slot);
        if (rightBlk < 0) break;
        int prevBlk = -1, chosenBlk = -1, chosenPrev = -1;
        int bestMetric = (mergeMode == 2) ? -1 : 2000000000;
        int probes = 0, failProbes = 0, leftOff = sl - ov;
        while (rightBlk >= 0) {
          int nextBlk = bktNext[rightBlk];
          if (!bAlive[rightBlk] || bLen[rightBlk] < ov || prefixMaxForOv(rightBlk, ov) >= kLimit) {
            if (prevBlk >= 0) bktNext[prevBlk] = nextBlk; else setBucketHead(useDirect, slot, nextBlk);
            rightBlk = nextBlk;
            continue;
          }
          if (rightBlk != leftBlk) {
            uint16_t prefMax = prefixMaxForOv(rightBlk, ov);
            if (suffMax + prefMax <= kLimit || canOverlapExact(leftBlk, rightBlk, ov)) {
              if (mergeMode == 0) { chosenBlk = rightBlk; chosenPrev = prevBlk; break; }
              int satCnt = 0, maxComb = 0, sumComb = 0;
              for (int j = 0; j < ov; ++j) {
                int comb = bSuffDp[leftBlk][leftOff + j] + bPrefDp[rightBlk][j];
                if (comb == kLimit) ++satCnt;
                if (comb > maxComb) maxComb = comb;
                sumComb += comb;
              }
              int tailPen = (int)suffixMaxForOv(rightBlk, bSuffLen[rightBlk] < 4 ? bSuffLen[rightBlk] : 4);
              if (mergeMode == 2) {
                int metric = satCnt * 128 + maxComb * 16 + sumComb * 2 + tailPen;
                if (metric > bestMetric) { bestMetric = metric; chosenBlk = rightBlk; chosenPrev = prevBlk; }
              } else {
                int metric = satCnt * 128 + maxComb * 16 + sumComb * 2 + tailPen * 8;
                if (metric < bestMetric) { bestMetric = metric; chosenBlk = rightBlk; chosenPrev = prevBlk; }
              }
              if (++probes >= maxProbes) break;
            } else if (++failProbes >= 32) {
              break;
            }
          }
          prevBlk = rightBlk;
          rightBlk = nextBlk;
        }
        if (chosenBlk < 0) break;
        int nextChosen = bktNext[chosenBlk];
        if (chosenPrev >= 0) bktNext[chosenPrev] = nextChosen; else setBucketHead(useDirect, slot, nextChosen);
        mergeBlocks(leftBlk, chosenBlk, ov);
        anyMerged = true;
      } while (!roundRobin);
    }
    if (!roundRobin) break;
  }
}

void materializeCurrent() {
  int total = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int blk = wordOrder[idx];
    if (bAlive[blk] && !bExcluded[blk]) { blockBase[blk] = total; total += bLen[blk]; }
  }
  curLen = total;
  for (int i = 0; i < numWords; ++i) {
    int pos = blockBase[findRoot(i)] + bDelta[i];
    curPos[i] = pos;
    for (int j = 0; j < wordLen[i]; ++j) curStr[pos + j] = wordCh[i][j];
  }
}

void buildDpAndCross(const int *posArr, int len) {
  for (int p = 0; p <= len; ++p) { tapeDp[p] = 0; crossCnt[p] = 0; }
  for (int i = 0; i < numWords; ++i) {
    int pos = posArr[i], wl = wordLen[i];
    for (int j = 0; j < wl; ++j) ++tapeDp[pos + j];
    for (int j = 1; j < wl; ++j) ++crossCnt[pos + j];
  }
}

void compactHolesInCur() {
  int len = curLen, newLen = 0;
  compactPref[0] = 0;
  for (int p = 0; p < len; ++p) {
    if (tapeDp[p] > 0) { newTapeCh[newLen] = curStr[p]; newTapeDp[newLen] = tapeDp[p]; ++newLen; }
    compactPref[p + 1] = newLen;
  }
  if (newLen == len) return;
  std::memcpy(curStr, newTapeCh, (size_t)newLen);
  std::memcpy(tapeDp, newTapeDp, (size_t)newLen * sizeof(uint16_t));
  for (int i = 0; i < numWords; ++i) curPos[i] = compactPref[curPos[i]];
  curLen = newLen;
}

bool relocateRefine(int maxPasses, int embedMode) {
  bool anyMoved = false;
  for (int pass = 0; pass < maxPasses; ++pass) {
    buildDpAndCross(curPos, curLen);
    kmer4.build(curStr, tapeDp, curLen, false);
    kmer6.build(curStr, tapeDp, curLen, false);
    bool moved = false;
    for (int idx = 0; idx < numWords; ++idx) {
      int w = wordOrder[idx], wl = wordLen[w], oldPos = curPos[w], excl = 0;
      for (int j = 0; j < wl; ++j) if (--tapeDp[oldPos + j] == 0) ++excl;
      if (excl > 0) {
        KmerIndex &kidx = (wl >= 6) ? kmer6 : kmer4;
        int cand = findSlotInIndex(kidx, curStr, tapeDp, curLen, wl, wordCh[w], -1,
                                   oldPos, oldPos + wl, embedMode, 12, false);
        if (cand >= 0) {
          curPos[w] = cand;
          for (int j = 0; j < wl; ++j) ++tapeDp[cand + j];
          moved = anyMoved = true;
          continue;
        }
      }
      for (int j = 0; j < wl; ++j) ++tapeDp[oldPos + j];
    }
    if (!moved) break;
    compactHolesInCur();
  }
  return anyMoved;
}

bool remergeCutBlocks(int mergeMode) {
  buildDpAndCross(curPos, curLen);
  int segStart[MAX_WORDS], segLenArr[MAX_WORDS], segCount = 0, start = 0;
  for (int p = 1; p < curLen; ++p) {
    if (crossCnt[p] == 0) {
      if (segCount >= MAX_WORDS) return false;
      segStart[segCount] = start;
      segLenArr[segCount++] = p - start;
      start = p;
    }
  }
  if (segCount >= MAX_WORDS) return false;
  segStart[segCount] = start;
  segLenArr[segCount++] = curLen - start;
  if (segCount <= 1) return false;

  int savedWords = numWords, oldLen = curLen;
  static int origPos[MAX_WORDS], wordSeg[MAX_WORDS];
  std::memcpy(origPos, curPos, (size_t)savedWords * sizeof(int));
  for (int i = 0; i < savedWords; ++i) {
    int p = origPos[i], lo = 0, hi = segCount - 1;
    while (lo < hi) {
      int mid = (lo + hi + 1) >> 1;
      if (segStart[mid] <= p) lo = mid; else hi = mid - 1;
    }
    wordSeg[i] = lo;
  }
  for (int seg = 0; seg < segCount; ++seg) {
    int left = segStart[seg], segLen = segLenArr[seg], right = left + segLen;
    int pl = segLen < MAX_WORD_LEN ? segLen : MAX_WORD_LEN;
    bAlive[seg] = true;
    bExcluded[seg] = false;
    bPar[seg] = seg;
    bDelta[seg] = 0;
    bLen[seg] = segLen;
    bWordCnt[seg] = 1;
    bPrefLen[seg] = bSuffLen[seg] = pl;
    for (int j = 0; j < pl; ++j) {
      bPrefCh[seg][j] = curStr[left + j];
      bPrefDp[seg][j] = tapeDp[left + j];
      bSuffCh[seg][j] = curStr[right - pl + j];
      bSuffDp[seg][j] = tapeDp[right - pl + j];
    }
    updatePrefStats(seg);
    updateSuffStats(seg);
    wordOrder[seg] = seg;
  }
  numWords = segCount;
  for (int ov = MAX_WORD_LEN - 1; ov >= 1; --ov) mergeAtOverlap(ov, mergeMode, false);
  int total = 0;
  for (int seg = 0; seg < segCount; ++seg) {
    if (bAlive[seg]) { blockBase[seg] = total; total += bLen[seg]; }
  }
  bool improved = total < oldLen;
  if (improved) {
    trialLen = total;
    for (int i = 0; i < savedWords; ++i) {
      int seg = wordSeg[i];
      int pos = blockBase[findRoot(seg)] + bDelta[seg] + (origPos[i] - segStart[seg]);
      trialPos[i] = pos;
      for (int j = 0; j < wordLen[i]; ++j) trialStr[pos + j] = wordCh[i][j];
    }
    curLen = trialLen;
    std::memcpy(curStr, trialStr, (size_t)curLen);
    std::memcpy(curPos, trialPos, (size_t)savedWords * sizeof(int));
  }
  numWords = savedWords;
  return improved;
}

void buildDescendingOrder(int *outOrder) {
  int cnt = 0;
  for (int ln = MAX_WORD_LEN; ln >= 4; --ln) {
    for (int i = 0; i < numWords; ++i) if (wordLen[i] == ln) outOrder[cnt++] = i;
  }
}

void buildShuffledOrder(int *outOrder) {
  for (int i = 0; i < numWords; ++i) outOrder[i] = i;
  for (int i = numWords - 1; i > 0; --i) {
    int j = (int)(nextRand() % (uint32_t)(i + 1));
    std::swap(outOrder[i], outOrder[j]);
  }
}

void runBlockMerge(int mergeMode, int embedMode, bool roundRobin, bool usePrestack, int orderMode, bool forceRefine) {
  if (orderMode == 0) buildDescendingOrder(sortBuf); else buildShuffledOrder(sortBuf);
  initBlocks(sortBuf);
  deferredCnt = 0;
  if (usePrestack) prestackDuplicates();
  int maxL = 0;
  for (int i = 0; i < numWords; ++i) if (wordLen[i] > maxL) maxL = wordLen[i];
  for (int ov = maxL; ov >= 1; --ov) {
    if (ov >= 4) embedAllWithLength(ov, embedMode);
    mergeAtOverlap(ov, mergeMode, roundRobin);
  }
  materializeCurrent();
  if (forceRefine || curLen <= bestLen + 16) relocateRefine(2, embedMode);
  keepIfBetter(curLen, curStr, curPos);
}

void runDeferMode(int deferLimit, int mergeMode, int embedMode) {
  buildDescendingOrder(sortBuf);
  initBlocks(sortBuf);
  deferredCnt = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int blk = wordOrder[idx];
    if (wordLen[blk] <= deferLimit) {
      bExcluded[blk] = true;
      bAlive[blk] = false;
      deferredList[deferredCnt++] = blk;
    }
  }
  if (!deferredCnt || deferredCnt == numWords) return;
  int maxL = 0;
  for (int i = 0; i < numWords; ++i) if (!bExcluded[i] && wordLen[i] > maxL) maxL = wordLen[i];
  for (int ov = maxL; ov >= 1; --ov) {
    if (ov >= 4) embedAllWithLength(ov, embedMode);
    mergeAtOverlap(ov, mergeMode, false);
  }
  embedDeferredWords(embedMode);
  int leftMax = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int blk = wordOrder[idx];
    if (bAlive[blk] && !bExcluded[blk] && bLen[blk] > leftMax) leftMax = bLen[blk];
  }
  if (leftMax > MAX_WORD_LEN) leftMax = MAX_WORD_LEN;
  for (int ov = leftMax; ov >= 1; --ov) mergeAtOverlap(ov, mergeMode, false);
  materializeCurrent();
  if (curLen <= bestLen + 24) relocateRefine(2, embedMode);
  keepIfBetter(curLen, curStr, curPos);
}

inline int keptOverlap(int leftIdx, int rightIdx) {
  if (leftIdx == rightIdx) return 0;
  int lw = keptIds[leftIdx], rw = keptIds[rightIdx];
  int ll = wordLen[lw], rl = wordLen[rw];
  uint32_t lc = wordCode[lw], rc = wordCode[rw];
  int maxOv = (ll < rl ? ll : rl) - 1;
  for (int ov = maxOv; ov >= 1; --ov) {
    uint32_t mask = maskForLen(ov);
    if (((lc >> ((ll - ov) << 1)) & mask) == (rc & mask)) return ov;
  }
  return 0;
}

inline void linkScsEdge(int leftIdx, int rightIdx) {
  scsOut[leftIdx] = rightIdx;
  scsIn[rightIdx] = leftIdx;
  int headLeft = scsHead[leftIdx], tailRight = scsTail[rightIdx];
  scsTail[headLeft] = tailRight;
  scsHead[tailRight] = headLeft;
}

void runScsMode(bool degreeFirst) {
  buildDescendingOrder(sortBuf);
  int keptCnt = 0, remCnt = 0;
  for (int idx = 0; idx < numWords; ++idx) {
    int w = sortBuf[idx], wl = wordLen[w];
    uint32_t code = wordCode[w], mask = maskForLen(wl);
    bool isSub = false;
    for (int ki = 0; ki < keptCnt && !isSub; ++ki) {
      int host = keptIds[ki], hl = wordLen[host];
      if (hl < wl) break;
      uint32_t hCode = wordCode[host];
      for (int sh = 0; sh + wl <= hl; ++sh) {
        if (((hCode >> (sh << 1)) & mask) == code) { isSub = true; break; }
      }
    }
    if (isSub) remIds[remCnt++] = w; else keptIds[keptCnt++] = w;
  }
  if (keptCnt <= 1) return;

  for (int i = 0; i < keptCnt; ++i) {
    scsOut[i] = scsIn[i] = outCandHead[i] = inCandHead[i] = -1;
    scsHead[i] = scsTail[i] = i;
  }
  outEdgeCnt = inEdgeCnt = 0;

  for (int ov = MAX_WORD_LEN - 1; ov >= 1; --ov) {
    uint32_t mask = maskForLen(ov);
    bool useDirect = ov <= 6;
    ++curStamp;
    for (int i = 0; i < keptCnt; ++i) {
      if (scsIn[i] == -1 && wordLen[keptIds[i]] > ov) bucketInsert(useDirect, wordCode[keptIds[i]] & mask, i);
    }
    if (degreeFirst && ov >= 3) {
      for (int u = 0; u < keptCnt; ++u) scsOutDeg[u] = 0;
      for (int u = 0; u < keptCnt; ++u) {
        if (scsOut[u] != -1 || wordLen[keptIds[u]] <= ov) continue;
        int slot = -1, lu = wordLen[keptIds[u]];
        uint32_t key = (wordCode[keptIds[u]] >> ((lu - ov) << 1)) & mask;
        for (int v = bucketHead(useDirect, key, slot); v >= 0; v = bktNext[v]) {
          if (v != u && scsIn[v] == -1 && scsHead[u] != v) ++scsOutDeg[u];
        }
      }
      for (int u = 0; u < keptCnt; ++u) {
        if (scsOut[u] != -1 || scsOutDeg[u] != 1) continue;
        int slot = -1, lu = wordLen[keptIds[u]];
        uint32_t key = (wordCode[keptIds[u]] >> ((lu - ov) << 1)) & mask;
        for (int v = bucketHead(useDirect, key, slot); v >= 0; v = bktNext[v]) {
          if (v != u && scsIn[v] == -1 && scsHead[u] != v) { linkScsEdge(u, v); break; }
        }
      }
    }
    for (int u = 0; u < keptCnt; ++u) {
      int lu = wordLen[keptIds[u]];
      if (lu <= ov) continue;
      bool needMatch = scsOut[u] == -1;
      bool needSparse = ov >= 3 && outEdgeCnt < MAX_SPARSE_EDGES - 16;
      if (!needMatch && !needSparse) continue;
      int slot = -1;
      uint32_t key = (wordCode[keptIds[u]] >> ((lu - ov) << 1)) & mask;
      for (int v = bucketHead(useDirect, key, slot); v >= 0; v = bktNext[v]) {
        if (v == u) continue;
        if (needMatch && scsIn[v] == -1 && scsHead[u] != v) {
          linkScsEdge(u, v);
          needMatch = false;
          if (!needSparse) break;
        }
        if (needSparse && outEdgeCnt < MAX_SPARSE_EDGES && inEdgeCnt < MAX_SPARSE_EDGES) {
          outCandTo[outEdgeCnt] = v;
          outCandNext[outEdgeCnt] = outCandHead[u];
          outCandHead[u] = outEdgeCnt++;
          inCandFrom[inEdgeCnt] = u;
          inCandNext[inEdgeCnt] = inCandHead[v];
          inCandHead[v] = inEdgeCnt++;
        }
      }
    }
  }

  int pathLen = 0;
  for (int i = 0; i < keptCnt; ++i) {
    if (scsIn[i] == -1) {
      for (int cur = i; cur != -1; cur = scsOut[cur]) scsPath[pathLen++] = cur;
    }
  }

  for (int iter = 0; iter < 8; ++iter) {
    bool improved = false;
    for (int i = 0; i < pathLen; ++i) scsPathPos[scsPath[i]] = i;
    for (int segLen = 1; segLen <= 6 && !improved; ++segLen) {
      for (int left = 0; left + segLen <= pathLen && !improved; ++left) {
        int right = left + segLen - 1;
        int firstNode = scsPath[left], lastNode = scsPath[right], loss = 0;
        if (left > 0) loss += keptOverlap(scsPath[left - 1], firstNode);
        if (right + 1 < pathLen) loss += keptOverlap(lastNode, scsPath[right + 1]);
        if (left > 0 && right + 1 < pathLen) loss -= keptOverlap(scsPath[left - 1], scsPath[right + 1]);
        int bestGain = 0, bestIns = -1;
        for (int e = inCandHead[firstNode]; e >= 0; e = inCandNext[e]) {
          int prevNode = inCandFrom[e], insPos = scsPathPos[prevNode] + 1;
          if (insPos >= left && insPos <= right + 1) continue;
          int gain = keptOverlap(prevNode, firstNode);
          if (insPos < pathLen) gain += keptOverlap(lastNode, scsPath[insPos]) - keptOverlap(prevNode, scsPath[insPos]);
          if (gain - loss > bestGain) { bestGain = gain - loss; bestIns = insPos; }
        }
        for (int e = outCandHead[lastNode]; e >= 0; e = outCandNext[e]) {
          int nextNode = outCandTo[e], insPos = scsPathPos[nextNode];
          if (insPos >= left && insPos <= right + 1) continue;
          int gain = keptOverlap(lastNode, nextNode);
          if (insPos > 0) gain += keptOverlap(scsPath[insPos - 1], firstNode) - keptOverlap(scsPath[insPos - 1], nextNode);
          if (gain - loss > bestGain) { bestGain = gain - loss; bestIns = insPos; }
        }
        if (bestIns >= 0) {
          for (int k = 0; k < segLen; ++k) scsSeg[k] = scsPath[left + k];
          if (bestIns > right + 1) {
            int target = bestIns - segLen;
            for (int k = left; k < target; ++k) scsPath[k] = scsPath[k + segLen];
            for (int k = 0; k < segLen; ++k) scsPath[target + k] = scsSeg[k];
          } else {
            for (int k = right; k >= bestIns + segLen; --k) scsPath[k] = scsPath[k - segLen];
            for (int k = 0; k < segLen; ++k) scsPath[bestIns + k] = scsSeg[k];
          }
          improved = true;
        }
      }
    }
    if (!improved) break;
  }

  uint16_t kLimit = (uint16_t)capK;
  int len = 0;
  auto appendWord = [&](int w) {
    int wl = wordLen[w], ov = 0, maxOv = (wl - 1 < len) ? wl - 1 : len;
    const uint8_t *wch = wordCh[w];
    for (int candOv = maxOv; candOv >= 1; --candOv) {
      bool match = true;
      for (int j = 0; j < candOv; ++j) {
        if (curStr[len - candOv + j] != wch[j] || tapeDp[len - candOv + j] >= kLimit) { match = false; break; }
      }
      if (match) { ov = candOv; break; }
    }
    int startPos = len - ov;
    for (int j = 0; j < wl; ++j) {
      if (startPos + j < len) ++tapeDp[startPos + j];
      else { curStr[startPos + j] = wch[j]; tapeDp[startPos + j] = 1; }
    }
    curPos[w] = startPos;
    len = startPos + wl;
  };
  for (int idx = 0; idx < pathLen; ++idx) appendWord(keptIds[scsPath[idx]]);
  curLen = len;

  if (remCnt > 0) {
    kmer4.build(curStr, tapeDp, curLen, false);
    kmer6.build(curStr, tapeDp, curLen, false);
    int unplacedCnt = 0;
    for (int ri = 0; ri < remCnt; ++ri) {
      int w = remIds[ri], wl = wordLen[w];
      KmerIndex &kidx = (wl >= 6) ? kmer6 : kmer4;
      int slot = findSlotInIndex(kidx, curStr, tapeDp, curLen, wl, wordCh[w], -1, 0, 0, 3, 16, false);
      if (slot >= 0) {
        curPos[w] = slot;
        for (int j = 0; j < wl; ++j) ++tapeDp[slot + j];
      } else {
        remIds[unplacedCnt++] = w;
      }
    }
    len = curLen;
    for (int ui = 0; ui < unplacedCnt; ++ui) appendWord(remIds[ui]);
    curLen = len;
  }
  keepIfBetter(curLen, curStr, curPos);
}

void solveCase(int caseIdx) {
  bestLen = wordTotalLen;
  int offset = 0;
  for (int i = 0; i < numWords; ++i) {
    bestPos[i] = offset;
    for (int j = 0; j < wordLen[i]; ++j) bestStr[offset + j] = wordCh[i][j];
    offset += wordLen[i];
  }
  if (capK > 1 && numWords > 1) {
    int minLen = MAX_WORD_LEN, maxLen = 0;
    for (int i = 0; i < numWords; ++i) {
      if (wordLen[i] < minLen) minLen = wordLen[i];
      if (wordLen[i] > maxLen) maxLen = wordLen[i];
    }
    bool hasDups = false;
    ++curStamp;
    for (int i = 0; i < numWords; ++i) {
      uint32_t key = wordCode[i] | ((uint32_t)wordLen[i] << 24);
      if (htFindSlot(key) >= 0) { hasDups = true; break; }
      htInsert(key, i);
    }
    rngState = 2463534242u ^ (uint32_t)(numWords * 1315423911u + capK * 2654435761u);

    runBlockMerge(0, 0, false, false, 0, true);
    runBlockMerge(1, 1, false, false, 0, true);
    if (capK <= 8 || hasDups) runBlockMerge(2, 2, true, hasDups, 0, false);
    if (hasDups && capK <= 6) runBlockMerge(1, 1, true, true, 0, false);
    if (capK >= 4) {
      runScsMode(true);
      if (numWords <= 256) runScsMode(false);
    }
    if (minLen <= 5 && maxLen >= 7 && capK <= 8) runDeferMode(5, 1, 1);

    int extraStarts = 3;
    if (numWords <= 64) extraStarts = 32;
    else if (numWords <= 128) extraStarts = 20;
    else if (numWords <= 256) extraStarts = 12;
    else if (capK <= 3) extraStarts = 14;
    else if (capK <= 6) extraStarts = 9;
    else if (capK <= 12) extraStarts = 4;

    for (int rs = 0; rs < extraStarts; ++rs) {
      int mMode = (rs % 3 == 0) ? 1 : ((rs % 3 == 1 && capK <= 6) ? 2 : 0);
      int eMode = (mMode == 2) ? 2 : 1;
      runBlockMerge(mMode, eMode, (rs & 1) != 0, hasDups && (rs % 4 == 2), 2, false);
    }

    curLen = bestLen;
    std::memcpy(curStr, bestStr, (size_t)bestLen);
    std::memcpy(curPos, bestPos, (size_t)numWords * sizeof(int));
    buildDescendingOrder(wordOrder);
    bool improved = true;
    for (int round = 0; improved && round < 3; ++round) {
      improved = relocateRefine(3, 1);
      if (remergeCutBlocks(1)) improved = true;
      if (capK <= 6 && remergeCutBlocks(2)) improved = true;
    }
    keepIfBetter(curLen, curStr, curPos);
  }
  writeStr("case ", 5);
  writeInt(caseIdx);
  writeStr(" Y\n", 3);
  if (writePos + bestLen + 1 > WRITE_BUF_CAP) flushOut();
  for (int i = 0; i < bestLen; ++i) writeBuf[writePos++] = ALPHABET[bestStr[i]];
  writeChar('\n');
  for (int i = 0; i < numWords; ++i) { writeInt(bestPos[i] + 1); writeChar('\n'); }
}

int main() {
  int totalCases = 0;
  if (!readInt(totalCases)) return 0;
  for (int tc = 1; tc <= totalCases; ++tc) {
    int wordCount = 0, copyLimit = 0;
    if (!readInt(wordCount) || !readInt(copyLimit)) break;
    numWords = wordCount;
    capK = copyLimit;
    wordTotalLen = 0;
    for (int i = 0; i < wordCount; ++i) {
      int wl = 0;
      readWord(wordCh[i], wl);
      wordLen[i] = wl;
      uint32_t code = 0;
      for (int j = 0; j < wl; ++j) code |= (uint32_t)wordCh[i][j] << (j << 1);
      wordCode[i] = code;
      wordTotalLen += wl;
    }
    solveCase(tc);
  }
  flushOut();
  return 0;
}
