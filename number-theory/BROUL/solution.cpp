#include <cstdint>
#include <cstdio>
#include <string>

static const int flushBlockBytes = 1 << 17;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static int64_t nextInt64(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  int64_t value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  return value;
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::string outputBuffer;
  char answerText[32];

  while (true) {
    int64_t initialPot = nextInt64(inputData, scanPos);
    int64_t bet = nextInt64(inputData, scanPos);
    int64_t finalPot = nextInt64(inputData, scanPos);
    if (bet == 0) break;

    int64_t difference = finalPot - initialPot;
    if (difference % bet != 0) {
      outputBuffer += "No accounting tablet\n";
    } else {
      int64_t stepCount = difference / bet;
      if (stepCount < 0) stepCount = -stepCount;
      int64_t playerCount = (stepCount + 2) / 3;
      int textLength = snprintf(answerText, sizeof(answerText), "%lld\n",
                                static_cast<long long>(playerCount));
      outputBuffer.append(answerText, static_cast<size_t>(textLength));
    }

    if (outputBuffer.size() >= static_cast<size_t>(flushBlockBytes)) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
