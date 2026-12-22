#include <cstdio>
#include <vector>

static const long long MOD = 20101009LL;
static const long long INV3 = 13400673LL;
static const int SIEVE_CAP = 100000;

static char inputBuffer[65536];
static int inputPos = 0;
static int inputLen = 0;

static unsigned char isComposite[SIEVE_CAP + 1];
static int factorTable[SIEVE_CAP + 1];
static int prefixSum[SIEVE_CAP + 1];
static int sieveLimit = 0;

static int nextChar() {
  if (inputPos >= inputLen) {
    inputLen = (int)fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
    inputPos = 0;
    if (inputLen == 0) {
      return -1;
    }
  }
  return (unsigned char)inputBuffer[inputPos++];
}

static bool readLong(long long& value) {
  int ch = nextChar();
  while (ch != -1 && ch <= ' ') {
    ch = nextChar();
  }
  if (ch == -1) {
    return false;
  }
  long long sign = 1;
  if (ch == '-') {
    sign = -1;
    ch = nextChar();
  } else if (ch == '+') {
    ch = nextChar();
  }
  long long result = 0;
  while (ch >= '0' && ch <= '9') {
    result = result * 10 + (ch - '0');
    ch = nextChar();
  }
  value = result * sign;
  return true;
}

static void writeLong(long long value) {
  char outBuffer[32];
  int outLen = 0;
  if (value == 0) {
    outBuffer[outLen++] = '0';
  } else {
    char digits[32];
    int digitCount = 0;
    long long current = value;
    while (current > 0) {
      digits[digitCount++] = (char)('0' + (current % 10));
      current /= 10;
    }
    while (digitCount > 0) {
      outBuffer[outLen++] = digits[--digitCount];
    }
  }
  outBuffer[outLen++] = '\n';
  fwrite(outBuffer, 1, (size_t)outLen, stdout);
}

static long long triSum(long long count) {
  return (count * (count + 1) / 2) % MOD;
}

static long long squareSum(long long count) {
  long long tri = (count * (count + 1) / 2) % MOD;
  long long odd = (2 * count + 1) % MOD;
  return tri * odd % MOD * INV3 % MOD;
}

static void buildSieve(int limit) {
  sieveLimit = limit;
  std::vector<int> primes;
  primes.reserve(limit / 10 + 16);
  factorTable[1] = 1;
  for (int i = 2; i <= limit; ++i) {
    if (!isComposite[i]) {
      primes.push_back(i);
      factorTable[i] = (int)((1 - i + MOD) % MOD);
    }
    for (size_t j = 0; j < primes.size(); ++j) {
      int prime = primes[j];
      long long product = (long long)i * prime;
      if (product > limit) {
        break;
      }
      isComposite[product] = 1;
      if (i % prime == 0) {
        factorTable[product] = factorTable[i];
        break;
      }
      long long term = (1 - prime + MOD) % MOD;
      factorTable[product] = (int)((long long)factorTable[i] * term % MOD);
    }
  }
  long long running = 0;
  for (int i = 1; i <= limit; ++i) {
    running += (long long)i * factorTable[i] % MOD;
    if (running >= MOD) {
      running -= MOD;
    }
    prefixSum[i] = (int)running;
  }
}

static int prefixAt(long long value, long long base, int* memo, unsigned char* seen) {
  if (value <= sieveLimit) {
    return prefixSum[value];
  }
  int key = (int)(base / value);
  if (seen[key]) {
    return memo[key];
  }
  long long total = triSum(value);
  long long prevSquare = 1;
  for (long long left = 2; left <= value; ) {
    long long quotient = value / left;
    long long right = value / quotient;
    long long curSquare = squareSum(right);
    long long band = curSquare - prevSquare;
    if (band < 0) {
      band += MOD;
    }
    total -= band * prefixAt(quotient, base, memo, seen) % MOD;
    if (total < 0) {
      total += MOD;
    }
    prevSquare = curSquare;
    left = right + 1;
  }
  seen[key] = 1;
  memo[key] = (int)total;
  return (int)total;
}

int main() {
  long long rows = 0;
  long long cols = 0;
  if (!readLong(rows) || !readLong(cols)) {
    return 0;
  }
  if (rows <= 0 || cols <= 0) {
    writeLong(0);
    return 0;
  }
  long long smaller = rows < cols ? rows : cols;
  long long larger = rows < cols ? cols : rows;
  int limit = smaller < SIEVE_CAP ? (int)smaller : SIEVE_CAP;
  buildSieve(limit);
  int memoSize = smaller > limit ? (int)(larger / limit) + 2 : 1;
  std::vector<int> memoRows(memoSize, 0);
  std::vector<int> memoCols(memoSize, 0);
  std::vector<unsigned char> seenRows(memoSize, 0);
  std::vector<unsigned char> seenCols(memoSize, 0);
  long long answer = 0;
  long long prevPrefix = 0;
  for (long long left = 1; left <= smaller; ) {
    long long qRows = smaller / left;
    long long qCols = larger / left;
    long long rRows = smaller / qRows;
    long long rCols = larger / qCols;
    long long right = rRows <= rCols ? rRows : rCols;
    long long curPrefix;
    if (rRows <= rCols) {
      curPrefix = prefixAt(right, smaller, &memoRows[0], &seenRows[0]);
    } else {
      curPrefix = prefixAt(right, larger, &memoCols[0], &seenCols[0]);
    }
    long long diff = curPrefix - prevPrefix;
    if (diff < 0) {
      diff += MOD;
    }
    long long weight = triSum(qRows) * triSum(qCols) % MOD;
    answer += diff * weight % MOD;
    if (answer >= MOD) {
      answer -= MOD;
    }
    prevPrefix = curPrefix;
    left = right + 1;
  }
  writeLong(answer);
  return 0;
}
