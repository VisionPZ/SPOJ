#include <cstddef>
#include <cstdio>
#include <vector>

namespace {

constexpr int kBufferSize = 1 << 16;
char buffer[kBufferSize];
int bufferLength = 0;
int bufferPosition = 0;

bool refill() {
  bufferLength = static_cast<int>(std::fread(buffer, 1, kBufferSize, stdin));
  bufferPosition = 0;
  return bufferLength > 0;
}

bool nextInt(int& value) {
  int ch = 0;
  while (true) {
    if (bufferPosition >= bufferLength && !refill()) return false;
    ch = buffer[bufferPosition];
    if (ch > ' ') break;
    ++bufferPosition;
  }
  bool negative = false;
  if (ch == '-') {
    negative = true;
    ++bufferPosition;
  }
  long long magnitude = 0;
  while (true) {
    if (bufferPosition >= bufferLength && !refill()) break;
    ch = buffer[bufferPosition];
    if (ch < '0' || ch > '9') break;
    magnitude = magnitude * 10 + (ch - '0');
    ++bufferPosition;
  }
  value = static_cast<int>(negative ? -magnitude : magnitude);
  return true;
}

bool redundant(long long firstSlope, long long firstIntercept,
               long long secondSlope, long long secondIntercept,
               long long thirdSlope, long long thirdIntercept) {
  return static_cast<__int128>(firstIntercept - secondIntercept) *
             (thirdSlope - secondSlope) >=
         static_cast<__int128>(secondIntercept - thirdIntercept) *
             (secondSlope - firstSlope);
}

}

int main() {
  int cases = 0;
  if (!nextInt(cases)) return 0;
  std::vector<long long> slopes;
  std::vector<long long> intercepts;
  slopes.reserve(1000001);
  intercepts.reserve(1000001);
  while (cases-- > 0) {
    int n = 0;
    int a = 0;
    int b = 0;
    int c = 0;
    if (!nextInt(n) || !nextInt(a) || !nextInt(b) || !nextInt(c)) return 0;
    slopes.clear();
    intercepts.clear();
    slopes.push_back(0);
    intercepts.push_back(0);
    std::size_t head = 0;
    long long prefix = 0;
    long long answer = 0;
    for (int index = 0; index < n; ++index) {
      int effectiveness = 0;
      if (!nextInt(effectiveness)) return 0;
      prefix += effectiveness;
      while (head + 1 < slopes.size() &&
             slopes[head] * prefix + intercepts[head] <=
                 slopes[head + 1] * prefix + intercepts[head + 1]) {
        ++head;
      }
      const long long square = prefix * prefix;
      const long long base = static_cast<long long>(a) * square +
                             static_cast<long long>(b) * prefix + c;
      answer = base + slopes[head] * prefix + intercepts[head];
      const long long nextSlope = -2LL * a * prefix;
      const long long nextIntercept = answer + static_cast<long long>(a) * square -
                                      static_cast<long long>(b) * prefix;
      while (slopes.size() - head >= 2 &&
             redundant(slopes[slopes.size() - 2],
                       intercepts[intercepts.size() - 2], slopes.back(),
                       intercepts.back(), nextSlope, nextIntercept)) {
        slopes.pop_back();
        intercepts.pop_back();
      }
      slopes.push_back(nextSlope);
      intercepts.push_back(nextIntercept);
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
