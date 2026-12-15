#include <cstdio>
#include <cstring>

static char inputBuffer[1 << 16];
static int inputLength;
static int inputPosition;

static int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

static bool nextInt(int &value) {
  int character = nextChar();
  while (character != -1 && (character < '0' || character > '9')) character = nextChar();
  if (character == -1) return false;
  value = 0;
  while (character >= '0' && character <= '9') {
    value = value * 10 + (character - '0');
    character = nextChar();
  }
  return true;
}

static int nextMask(int digitCount) {
  int mask = 0;
  int taken = 0;
  while (taken < digitCount) {
    int character = nextChar();
    if (character == -1) return -1;
    if (character < '0' || character > '9') continue;
    mask |= 1 << (character - '0');
    taken++;
  }
  return mask;
}

static bool maskPresent[1024];
static int distinctMasks[1024];
static int distanceFromEmpty[1024];
static int queueBuffer[1024];

int main() {
  int caseCount;
  if (!nextInt(caseCount)) return 0;
  for (int testCase = 0; testCase < caseCount; testCase++) {
    int numberCount;
    int digitCount;
    if (!nextInt(numberCount) || !nextInt(digitCount)) return 0;
    std::memset(maskPresent, 0, sizeof(maskPresent));
    for (int index = 0; index < numberCount; index++) {
      int mask = nextMask(digitCount);
      if (mask < 0) return 0;
      maskPresent[mask] = true;
    }
    int maskCount = 0;
    for (int mask = 0; mask < 1024; mask++) {
      if (maskPresent[mask]) distinctMasks[maskCount++] = mask;
    }
    for (int state = 0; state < 1024; state++) distanceFromEmpty[state] = -1;
    int head = 0;
    int tail = 0;
    distanceFromEmpty[0] = 0;
    queueBuffer[tail++] = 0;
    while (head < tail) {
      int state = queueBuffer[head++];
      if (state == 1023) break;
      for (int index = 0; index < maskCount; index++) {
        int following = state | distinctMasks[index];
        if (distanceFromEmpty[following] < 0) {
          distanceFromEmpty[following] = distanceFromEmpty[state] + 1;
          queueBuffer[tail++] = following;
        }
      }
    }
    std::printf("%d\n", distanceFromEmpty[1023]);
  }
  return 0;
}
