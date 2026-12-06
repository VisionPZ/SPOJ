#include <cstdio>
#include <cstdint>
#include <algorithm>

struct SegNode {
  int64_t total;
  int64_t pref;
  int64_t suff;
  int64_t best;
};

static SegNode combine(const SegNode& leftNode, const SegNode& rightNode) {
  SegNode result;
  result.total = leftNode.total + rightNode.total;
  int64_t prefCand = leftNode.total + rightNode.pref;
  result.pref = leftNode.pref > prefCand ? leftNode.pref : prefCand;
  int64_t suffCand = rightNode.total + leftNode.suff;
  result.suff = rightNode.suff > suffCand ? rightNode.suff : suffCand;
  int64_t maxEnds = leftNode.best > rightNode.best ? leftNode.best : rightNode.best;
  int64_t crossVal = leftNode.suff + rightNode.pref;
  result.best = maxEnds > crossVal ? maxEnds : crossVal;
  return result;
}

struct Scanner {
  char* buffer;
  int pos;
  int length;

  Scanner() : pos(0), length(0) {
    int cap = 1 << 20;
    buffer = new char[cap];
    int totalRead = 0;
    while (true) {
      if (totalRead + (1 << 16) > cap) {
        cap <<= 1;
        char* newBuffer = new char[cap];
        for (int idx = 0; idx < totalRead; idx++) newBuffer[idx] = buffer[idx];
        delete[] buffer;
        buffer = newBuffer;
      }
      int got = fread(buffer + totalRead, 1, cap - totalRead, stdin);
      if (got <= 0) break;
      totalRead += got;
    }
    length = totalRead;
  }

  ~Scanner() {
    delete[] buffer;
  }

  int nextInt() {
    while (pos < length && buffer[pos] != '-' && (buffer[pos] < '0' || buffer[pos] > '9')) {
      pos++;
    }
    bool isNeg = false;
    if (pos < length && buffer[pos] == '-') {
      isNeg = true;
      pos++;
    }
    int val = 0;
    while (pos < length && buffer[pos] >= '0' && buffer[pos] <= '9') {
      val = val * 10 + (buffer[pos] - '0');
      pos++;
    }
    return isNeg ? -val : val;
  }
};

struct Writer {
  static constexpr int bufferSize = 1 << 18;
  char buffer[bufferSize];
  int pos;

  Writer() : pos(0) {}

  void appendInt64(int64_t val) {
    if (pos + 25 > bufferSize) {
      fwrite(buffer, 1, pos, stdout);
      pos = 0;
    }
    if (val == 0) {
      buffer[pos++] = '0';
      return;
    }
    if (val < 0) {
      buffer[pos++] = '-';
      val = -val;
    }
    char digits[20];
    int digitCount = 0;
    while (val > 0) {
      digits[digitCount++] = '0' + (val % 10);
      val /= 10;
    }
    for (int idx = digitCount - 1; idx >= 0; idx--) {
      buffer[pos++] = digits[idx];
    }
  }

  void appendChar(char c) {
    if (pos + 1 > bufferSize) {
      fwrite(buffer, 1, pos, stdout);
      pos = 0;
    }
    buffer[pos++] = c;
  }

  void flush() {
    if (pos > 0) {
      fwrite(buffer, 1, pos, stdout);
      pos = 0;
    }
  }
};

int main() {
  Scanner scanner;
  int elemCount = scanner.nextInt();
  int treeBase = 1;
  while (treeBase < elemCount) {
    treeBase <<= 1;
  }

  SegNode* tree = new SegNode[treeBase * 2];
  for (int idx = 0; idx < elemCount; idx++) {
    int64_t val = scanner.nextInt();
    tree[treeBase + idx] = {val, val, val, val};
  }
  for (int idx = treeBase - 1; idx >= 1; idx--) {
    tree[idx] = combine(tree[idx << 1], tree[(idx << 1) | 1]);
  }

  Writer writer;
  int queryCount = scanner.nextInt();
  for (int qIdx = 0; qIdx < queryCount; qIdx++) {
    int leftPos = scanner.nextInt() - 1 + treeBase;
    int rightPos = scanner.nextInt() - 1 + treeBase;
    bool hasLeft = false;
    bool hasRight = false;
    SegNode leftAcc;
    SegNode rightAcc;

    while (leftPos <= rightPos) {
      if (leftPos & 1) {
        if (!hasLeft) {
          leftAcc = tree[leftPos];
          hasLeft = true;
        } else {
          leftAcc = combine(leftAcc, tree[leftPos]);
        }
        leftPos++;
      }
      if (!(rightPos & 1)) {
        if (!hasRight) {
          rightAcc = tree[rightPos];
          hasRight = true;
        } else {
          rightAcc = combine(tree[rightPos], rightAcc);
        }
        rightPos--;
      }
      leftPos >>= 1;
      rightPos >>= 1;
    }

    int64_t answer;
    if (!hasLeft) {
      answer = rightAcc.best;
    } else if (!hasRight) {
      answer = leftAcc.best;
    } else {
      answer = combine(leftAcc, rightAcc).best;
    }
    writer.appendInt64(answer);
    writer.appendChar('\n');
  }
  writer.flush();

  delete[] tree;
  return 0;
}