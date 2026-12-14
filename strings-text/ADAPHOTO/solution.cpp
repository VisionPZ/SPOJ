#include <cstdio>
#include <cstring>

namespace {

constexpr int MAX_LENGTH = 1000000;
constexpr int MAX_STATES = 2 * MAX_LENGTH + 1;

char firstString[MAX_LENGTH + 2];
char secondString[MAX_LENGTH + 2];
int stateLength[MAX_STATES];
int suffixLink[MAX_STATES];
int transitions[MAX_STATES][4];
int stateCount = 0;
int lastState = 0;

int symbol(char value) {
  if (value == '^') return 0;
  if (value == 'v') return 1;
  if (value == '-') return 2;
  return 3;
}

void resetAutomaton() {
  stateCount = 1;
  lastState = 0;
  stateLength[0] = 0;
  suffixLink[0] = -1;
  std::memset(transitions[0], -1, sizeof transitions[0]);
}

void extend(int value) {
  int current = stateCount++;
  stateLength[current] = stateLength[lastState] + 1;
  std::memset(transitions[current], -1, sizeof transitions[current]);
  int position = lastState;
  while (position != -1 && transitions[position][value] == -1) {
    transitions[position][value] = current;
    position = suffixLink[position];
  }
  if (position == -1) {
    suffixLink[current] = 0;
  } else {
    int target = transitions[position][value];
    if (stateLength[position] + 1 == stateLength[target]) {
      suffixLink[current] = target;
    } else {
      int clone = stateCount++;
      stateLength[clone] = stateLength[position] + 1;
      suffixLink[clone] = suffixLink[target];
      std::memcpy(transitions[clone], transitions[target], sizeof transitions[target]);
      while (position != -1 && transitions[position][value] == target) {
        transitions[position][value] = clone;
        position = suffixLink[position];
      }
      suffixLink[target] = clone;
      suffixLink[current] = clone;
    }
  }
  lastState = current;
}

int longestCommon() {
  resetAutomaton();
  for (int index = 0; firstString[index] != '\0'; index++) {
    extend(symbol(firstString[index]));
  }
  int state = 0;
  int length = 0;
  int best = 0;
  for (int index = 0; secondString[index] != '\0'; index++) {
    int value = symbol(secondString[index]);
    while (state != 0 && transitions[state][value] == -1) {
      state = suffixLink[state];
      length = stateLength[state];
    }
    if (transitions[state][value] != -1) {
      state = transitions[state][value];
      length++;
    } else {
      state = 0;
      length = 0;
    }
    if (length > best) best = length;
  }
  return best;
}

char inputBuffer[1 << 16];
int inputPosition = 0;
int inputLength = 0;

int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof inputBuffer, stdin));
    inputPosition = 0;
    if (inputLength == 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool readToken(char *destination, int capacity) {
  int value = nextChar();
  while (value != -1 && (value == ' ' || value == '\n' || value == '\r' || value == '\t')) {
    value = nextChar();
  }
  int length = 0;
  while (value != -1 && value != ' ' && value != '\n' && value != '\r' && value != '\t') {
    if (length < capacity) destination[length] = static_cast<char>(value);
    length++;
    value = nextChar();
  }
  if (length > capacity) length = capacity;
  destination[length] = '\0';
  return length > 0;
}

}

int main() {
  while (readToken(firstString, MAX_LENGTH) && readToken(secondString, MAX_LENGTH)) {
    std::printf("%d\n", longestCommon());
  }
  return 0;
}
