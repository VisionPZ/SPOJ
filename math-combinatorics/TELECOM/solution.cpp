#include <cstdint>
#include <cstdio>
#include <string>

using Wide = unsigned __int128;
using Small = unsigned long long;

const int codeLength = 71;
const int flushBlockBytes = 1 << 18;

static bool isParityPosition(int position) {
  return (position & (position - 1)) == 0;
}

int main() {
  std::string inputData;
  char chunk[1 << 16];
  size_t got = 0;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }

  size_t scanPos = 0;
  size_t inputLength = inputData.size();
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 64);

  while (scanPos < inputLength) {
    while (scanPos < inputLength &&
           (inputData[scanPos] < '0' || inputData[scanPos] > '9') &&
           inputData[scanPos] != '-') {
      scanPos++;
    }
    if (scanPos >= inputLength) break;
    if (inputData[scanPos] == '-') break;
    Wide received = 0;
    while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
      received = received * 10 + (Wide)(inputData[scanPos] - '0');
      scanPos++;
    }
    Wide syndrome = 0;
    int position = 1;
    Wide remaining = received;
    while (remaining) {
      if (remaining & 1) syndrome ^= (Wide)position;
      remaining >>= 1;
      position++;
    }
    if (syndrome != 0 && syndrome <= (Wide)codeLength) {
      received ^= (Wide)1 << (syndrome - 1);
    }
    Small message = 0;
    int dataIndex = 0;
    for (int codePosition = 1; codePosition <= codeLength; codePosition++) {
      if (!isParityPosition(codePosition)) {
        if ((received >> (codePosition - 1)) & 1) {
          message |= (Small)1 << dataIndex;
        }
        dataIndex++;
      }
    }
    char digits[24];
    int digitCount = 0;
    if (message == 0) {
      digits[digitCount++] = '0';
    } else {
      while (message) {
        digits[digitCount++] = (char)('0' + (int)(message % 10));
        message /= 10;
      }
    }
    while (digitCount > 0) {
      outputBuffer.push_back(digits[--digitCount]);
    }
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= (size_t)flushBlockBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  if (!outputBuffer.empty()) {
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
