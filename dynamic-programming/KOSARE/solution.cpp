#include <cstdio>
#include <vector>

namespace {
const int MOD = 1000000007;
const int BUFFER_SIZE = 1 << 22;
char buffer[BUFFER_SIZE];
int bufferLength = 0;
int bufferPosition = 0;

int readByte() {
  if (bufferPosition == bufferLength) {
    bufferLength = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
    bufferPosition = 0;
    if (bufferLength <= 0) return -1;
  }
  return static_cast<unsigned char>(buffer[bufferPosition++]);
}

bool readInt(int &value) {
  int c = readByte();
  while (c >= 0 && c <= ' ') c = readByte();
  if (c < 0) return false;
  int result = 0;
  while (c > ' ') {
    result = result * 10 + (c - '0');
    c = readByte();
  }
  value = result;
  return true;
}
}

int main() {
  int n, m;
  if (!readInt(n) || !readInt(m)) return 0;
  int size = 1 << m;
  std::vector<int> count(size, 0);
  for (int i = 0; i < n; i++) {
    int k;
    if (!readInt(k)) return 0;
    int mask = 0;
    for (int j = 0; j < k; j++) {
      int toy;
      if (!readInt(toy)) return 0;
      mask |= 1 << (toy - 1);
    }
    count[mask]++;
  }
  for (int b = 0; b < m; b++) {
    int step = 1 << b;
    for (int base = 0; base < size; base += step << 1) {
      for (int i = base; i < base + step; i++) {
        count[i + step] += count[i];
      }
    }
  }
  std::vector<int> power(n + 1);
  power[0] = 1;
  for (int i = 1; i <= n; i++) {
    power[i] = static_cast<int>(2LL * power[i - 1] % MOD);
  }
  long long answer = 0;
  for (int mask = 0; mask < size; mask++) {
    int term = power[count[mask]];
    if ((m - __builtin_popcount(mask)) & 1) {
      answer -= term;
    } else {
      answer += term;
    }
  }
  answer %= MOD;
  if (answer < 0) answer += MOD;
  std::printf("%lld\n", answer);
  return 0;
}
