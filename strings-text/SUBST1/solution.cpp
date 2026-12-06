#include <cstdio>
#include <cstring>
#include <vector>

using namespace std;

static const int inputChunkBytes = 1 << 20;

struct SuffixAutomaton {
  vector<int> longestLength;
  vector<int> suffixLink;
  vector<int> transitions;
  int alphabetSize;
  int stateCount;
  int lastState;

  void prepare(int textLength, int sigma) {
    int maxStates = 2 * textLength + 2;
    if ((int)longestLength.size() < maxStates) {
      longestLength.resize(maxStates);
      suffixLink.resize(maxStates);
    }
    size_t transitionSlots = (size_t)maxStates * sigma;
    if (transitions.size() < transitionSlots) transitions.resize(transitionSlots);
  }

  void start(int sigma) {
    alphabetSize = sigma;
    stateCount = 1;
    lastState = 0;
    longestLength[0] = 0;
    suffixLink[0] = -1;
    memset(&transitions[0], 0, sizeof(int) * sigma);
  }

  void extend(int symbol) {
    int current = stateCount++;
    longestLength[current] = longestLength[lastState] + 1;
    memset(&transitions[(size_t)current * alphabetSize], 0, sizeof(int) * alphabetSize);
    int p = lastState;
    while (p != -1 && !transitions[(size_t)p * alphabetSize + symbol]) {
      transitions[(size_t)p * alphabetSize + symbol] = current;
      p = suffixLink[p];
    }
    if (p == -1) {
      suffixLink[current] = 0;
    } else {
      int q = transitions[(size_t)p * alphabetSize + symbol];
      if (longestLength[p] + 1 == longestLength[q]) {
        suffixLink[current] = q;
      } else {
        int clone = stateCount++;
        longestLength[clone] = longestLength[p] + 1;
        memcpy(&transitions[(size_t)clone * alphabetSize],
               &transitions[(size_t)q * alphabetSize],
               sizeof(int) * alphabetSize);
        suffixLink[clone] = suffixLink[q];
        while (p != -1 && transitions[(size_t)p * alphabetSize + symbol] == q) {
          transitions[(size_t)p * alphabetSize + symbol] = clone;
          p = suffixLink[p];
        }
        suffixLink[q] = suffixLink[current] = clone;
      }
    }
    lastState = current;
  }

  long long countDistinct() {
    long long total = 0;
    for (int state = 1; state < stateCount; ++state) {
      total += longestLength[state] - longestLength[suffixLink[state]];
    }
    return total;
  }
};

static SuffixAutomaton automaton;
static vector<int> symbols;
static vector<char> inputBuffer;

static bool isSpaceByte(char value) {
  return value == ' ' || value == '\n' || value == '\r' || value == '\t';
}

static void appendNumber(vector<char>& output, long long value) {
  char digits[24];
  int digitCount = 0;
  if (value == 0) digits[digitCount++] = '0';
  while (value > 0) {
    digits[digitCount++] = (char)('0' + (int)(value % 10));
    value /= 10;
  }
  while (digitCount > 0) output.push_back(digits[--digitCount]);
  output.push_back('\n');
}

int main() {
  size_t capacity = inputChunkBytes;
  inputBuffer.resize(capacity);
  size_t inputSize = 0;
  for (;;) {
    if (inputSize == capacity) {
      capacity *= 2;
      inputBuffer.resize(capacity);
    }
    size_t got = fread(&inputBuffer[inputSize], 1, capacity - inputSize, stdin);
    if (got == 0) break;
    inputSize += got;
  }
  size_t scanPos = 0;
  while (scanPos < inputSize && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) ++scanPos;
  int caseCount = 0;
  while (scanPos < inputSize && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    caseCount = caseCount * 10 + (inputBuffer[scanPos] - '0');
    ++scanPos;
  }
  vector<char> output;
  output.reserve((size_t)caseCount * 16);
  int symbolOfByte[256];
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    while (scanPos < inputSize && isSpaceByte(inputBuffer[scanPos])) ++scanPos;
    if (scanPos >= inputSize) break;
    size_t tokenStart = scanPos;
    while (scanPos < inputSize && !isSpaceByte(inputBuffer[scanPos])) ++scanPos;
    int textLength = (int)(scanPos - tokenStart);
    memset(symbolOfByte, -1, sizeof(symbolOfByte));
    symbols.resize(textLength);
    int sigma = 0;
    for (int i = 0; i < textLength; ++i) {
      unsigned char byte = (unsigned char)inputBuffer[tokenStart + i];
      if (symbolOfByte[byte] < 0) symbolOfByte[byte] = sigma++;
      symbols[i] = symbolOfByte[byte];
    }
    automaton.prepare(textLength, sigma);
    automaton.start(sigma);
    const int* text = &symbols[0];
    for (int i = 0; i < textLength; ++i) automaton.extend(text[i]);
    appendNumber(output, automaton.countDistinct());
  }
  if (!output.empty()) fwrite(&output[0], 1, output.size(), stdout);
  return 0;
}
