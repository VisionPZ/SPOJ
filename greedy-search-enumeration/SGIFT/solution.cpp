#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {

constexpr std::size_t kBufferSize = 1 << 16;
char inputBuffer[kBufferSize];
std::size_t inputLength = 0;
std::size_t inputPosition = 0;

bool readCharacter(char& value) {
  if (inputPosition == inputLength) {
    inputLength = std::fread(inputBuffer, 1, kBufferSize, stdin);
    inputPosition = 0;
    if (inputLength == 0) return false;
  }
  value = inputBuffer[inputPosition++];
  return true;
}

bool readInteger(long long& value) {
  char current = 0;
  do {
    if (!readCharacter(current)) return false;
  } while (current <= ' ');
  bool negative = false;
  if (current == '-') {
    negative = true;
    if (!readCharacter(current)) return false;
  }
  long long result = 0;
  while (current >= '0' && current <= '9') {
    result = result * 10 + (current - '0');
    if (!readCharacter(current)) break;
  }
  value = negative ? -result : result;
  return true;
}

char outputBuffer[kBufferSize];
std::size_t outputLength = 0;

void flushOutput() {
  std::fwrite(outputBuffer, 1, outputLength, stdout);
  outputLength = 0;
}

void writeCharacter(char value) {
  if (outputLength == kBufferSize) flushOutput();
  outputBuffer[outputLength++] = value;
}

void writeInteger(unsigned long long value) {
  char digits[20];
  int count = 0;
  do {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (count > 0) writeCharacter(digits[--count]);
}

}

int main() {
  long long giftCount = 0;
  if (!readInteger(giftCount)) return 0;
  std::vector<long long> prices(static_cast<std::size_t>(giftCount));
  for (long long index = 0; index < giftCount; index++) {
    if (!readInteger(prices[static_cast<std::size_t>(index)])) return 0;
  }
  std::sort(prices.begin(), prices.end());
  std::vector<long long> prefix(prices.size() + 1, 0);
  for (std::size_t index = 0; index < prices.size(); index++) {
    prefix[index + 1] = prefix[index] + prices[index];
  }
  long long queryCount = 0;
  if (!readInteger(queryCount)) return 0;
  while (queryCount-- > 0) {
    long long low = 0;
    long long high = 0;
    if (!readInteger(low) || !readInteger(high)) return 0;
    if (low > high) {
      writeCharacter('0');
      writeCharacter('\n');
      continue;
    }
    std::size_t first = static_cast<std::size_t>(
        std::lower_bound(prices.begin(), prices.end(), low) - prices.begin());
    std::size_t last = static_cast<std::size_t>(
        std::upper_bound(prices.begin(), prices.end(), high) - prices.begin());
    writeInteger(static_cast<unsigned long long>(prefix[last] - prefix[first]));
    writeCharacter('\n');
  }
  flushOutput();
  return 0;
}
