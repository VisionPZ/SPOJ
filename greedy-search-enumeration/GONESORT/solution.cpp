#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

constexpr int kBufferSize = 1 << 20;
constexpr int kBucketShift = 12;
constexpr int kMaxValue = 10000000;
constexpr int kBucketCount = (kMaxValue >> kBucketShift) + 1;

char gBuffer[kBufferSize];
std::size_t gLength = 0;
std::size_t gPosition = 0;

int nextChar() {
  if (gPosition == gLength) {
    gLength = std::fread(gBuffer, 1, kBufferSize, stdin);
    gPosition = 0;
    if (gLength == 0) return -1;
  }
  return static_cast<unsigned char>(gBuffer[gPosition++]);
}

bool readInt(int &value) {
  int c = nextChar();
  while (c != -1 && (c < '0' || c > '9') && c != '-') c = nextChar();
  if (c == -1) return false;
  bool negative = false;
  if (c == '-') {
    negative = true;
    c = nextChar();
  }
  long long result = 0;
  while (c >= '0' && c <= '9') {
    result = result * 10 + (c - '0');
    c = nextChar();
  }
  value = static_cast<int>(negative ? -result : result);
  return true;
}

}

int main() {
  int testCount = 0;
  if (!readInt(testCount)) return 0;
  std::vector<int> bucketStart(static_cast<std::size_t>(kBucketCount));
  while (testCount-- > 0) {
    int bookCount = 0;
    if (!readInt(bookCount)) return 0;
    std::vector<int> books(static_cast<std::size_t>(bookCount));
    for (int i = 0; i < bookCount; i++) {
      if (!readInt(books[static_cast<std::size_t>(i)])) return 0;
    }
    if (bookCount <= 1) {
      std::printf("0\n");
      continue;
    }
    std::vector<int> values = books;
    std::sort(values.begin(), values.end());
    values.erase(std::unique(values.begin(), values.end()), values.end());
    const int distinct = static_cast<int>(values.size());
    for (int bucket = 0; bucket < kBucketCount; bucket++) {
      bucketStart[static_cast<std::size_t>(bucket)] = static_cast<int>(
          std::lower_bound(values.begin(), values.end(), bucket << kBucketShift) - values.begin());
    }
    std::vector<int> rank(static_cast<std::size_t>(bookCount));
    for (int i = 0; i < bookCount; i++) {
      const int value = books[static_cast<std::size_t>(i)];
      int index = bucketStart[static_cast<std::size_t>(value >> kBucketShift)];
      while (values[static_cast<std::size_t>(index)] < value) index++;
      rank[static_cast<std::size_t>(i)] = index;
    }
    std::vector<int> count(static_cast<std::size_t>(distinct), 0);
    for (int i = 0; i < bookCount; i++) count[static_cast<std::size_t>(rank[static_cast<std::size_t>(i)])]++;
    std::vector<int> offset(static_cast<std::size_t>(distinct) + 1, 0);
    for (int v = 0; v < distinct; v++) {
      offset[static_cast<std::size_t>(v) + 1] =
          offset[static_cast<std::size_t>(v)] + count[static_cast<std::size_t>(v)];
    }
    std::vector<int> flat(static_cast<std::size_t>(bookCount));
    std::vector<int> cursor(offset.begin(), offset.end() - 1);
    for (int i = 0; i < bookCount; i++) {
      const int index = rank[static_cast<std::size_t>(i)];
      flat[static_cast<std::size_t>(cursor[static_cast<std::size_t>(index)]++)] = i;
    }
    if (distinct == bookCount) {
      int best = 1;
      int run = 1;
      for (int v = 1; v < distinct; v++) {
        run = flat[static_cast<std::size_t>(v) - 1] < flat[static_cast<std::size_t>(v)] ? run + 1 : 1;
        best = std::max(best, run);
      }
      std::printf("%d\n", bookCount - best);
      continue;
    }
    std::vector<int> first(static_cast<std::size_t>(distinct));
    std::vector<int> last(static_cast<std::size_t>(distinct));
    std::vector<int> prefix(static_cast<std::size_t>(distinct) + 1, 0);
    for (int v = 0; v < distinct; v++) {
      first[static_cast<std::size_t>(v)] = flat[static_cast<std::size_t>(offset[static_cast<std::size_t>(v)])];
      last[static_cast<std::size_t>(v)] = flat[static_cast<std::size_t>(offset[static_cast<std::size_t>(v) + 1]) - 1];
      prefix[static_cast<std::size_t>(v) + 1] =
          prefix[static_cast<std::size_t>(v)] + count[static_cast<std::size_t>(v)];
    }
    std::vector<char> chain(static_cast<std::size_t>(distinct), 0);
    for (int v = 1; v < distinct; v++) {
      chain[static_cast<std::size_t>(v)] =
          first[static_cast<std::size_t>(v)] > last[static_cast<std::size_t>(v) - 1] ? 1 : 0;
    }
    std::vector<int> reach(static_cast<std::size_t>(distinct), 0);
    reach[static_cast<std::size_t>(distinct) - 1] =
        chain[static_cast<std::size_t>(distinct) - 1] ? distinct - 1 : distinct - 2;
    for (int v = distinct - 2; v >= 1; v--) {
      reach[static_cast<std::size_t>(v)] =
          chain[static_cast<std::size_t>(v)] ? reach[static_cast<std::size_t>(v) + 1] : v - 1;
    }
    int best = 0;
    for (int start = 0; start < distinct; start++) {
      const int begin = offset[static_cast<std::size_t>(start)];
      const int stopAt = offset[static_cast<std::size_t>(start) + 1];
      for (int taken = 1; taken <= stopAt - begin; taken++) {
        const int end = flat[static_cast<std::size_t>(begin + taken) - 1];
        best = std::max(best, taken);
        if (start + 1 >= distinct) continue;
        const int nextBegin = offset[static_cast<std::size_t>(start) + 1];
        const int nextEnd = offset[static_cast<std::size_t>(start) + 2];
        if (first[static_cast<std::size_t>(start) + 1] > end) {
          int stop = start + 2 < distinct ? reach[static_cast<std::size_t>(start) + 2] : start + 1;
          if (stop < start + 1) stop = start + 1;
          int total = taken + prefix[static_cast<std::size_t>(stop) + 1] -
                      prefix[static_cast<std::size_t>(start) + 1];
          if (stop + 1 < distinct) {
            const int tailBegin = offset[static_cast<std::size_t>(stop) + 1];
            const int tailEnd = offset[static_cast<std::size_t>(stop) + 2];
            total += tailEnd - tailBegin -
                     static_cast<int>(std::upper_bound(flat.begin() + tailBegin,
                                                      flat.begin() + tailEnd,
                                                      last[static_cast<std::size_t>(stop)]) -
                                      (flat.begin() + tailBegin));
          }
          best = std::max(best, total);
        } else {
          const int extra =
              nextEnd - nextBegin -
              static_cast<int>(std::upper_bound(flat.begin() + nextBegin,
                                                flat.begin() + nextEnd, end) -
                               (flat.begin() + nextBegin));
          best = std::max(best, taken + extra);
        }
      }
    }
    std::printf("%d\n", bookCount - best);
  }
  return 0;
}
