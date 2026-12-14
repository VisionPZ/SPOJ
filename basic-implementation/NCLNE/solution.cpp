#include <cstdint>
#include <cstdio>

namespace {

constexpr std::size_t kBufferSize = 1U << 20U;
char gBuffer[kBufferSize];
std::size_t gPosition = 0;
std::size_t gLength = 0;

bool refill() {
  gLength = std::fread(gBuffer, 1, kBufferSize, stdin);
  gPosition = 0;
  return gLength != 0;
}

bool nextChar(char &value) {
  if (gPosition == gLength && !refill()) return false;
  value = gBuffer[gPosition];
  ++gPosition;
  return true;
}

bool readUInt(std::uint32_t &value) {
  char current = 0;
  do {
    if (!nextChar(current)) return false;
  } while (current <= ' ');
  std::uint64_t result = 0;
  while (current > ' ') {
    result = result * 10 + static_cast<std::uint64_t>(current - '0');
    if (!nextChar(current)) break;
  }
  value = static_cast<std::uint32_t>(result);
  return true;
}

}

int main() {
  std::uint32_t caseCount = 0;
  if (!readUInt(caseCount)) return 0;
  constexpr std::uint64_t kCap = 1ULL << 40U;
  for (std::uint32_t test = 0; test < caseCount; ++test) {
    std::uint32_t count = 0;
    if (!readUInt(count)) return 0;
    std::uint64_t population = 1;
    bool valid = true;
    for (std::uint32_t index = 0; index < count; ++index) {
      std::uint32_t leaving = 0;
      if (!readUInt(leaving)) return 0;
      if (!valid) continue;
      if (leaving > population) {
        valid = false;
      } else if (index + 1 == count) {
        valid = leaving == population;
      } else {
        population = 2 * (population - leaving);
        if (population > kCap) population = kCap;
      }
    }
    std::puts(valid ? "Yes" : "No");
  }
  return 0;
}
