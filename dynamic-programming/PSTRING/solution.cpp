#include <cstdio>
#include <cstring>
#include <algorithm>

const int maxXLen = 10010;
const int maxYLen = 1010;
const int INF = 1000000000;

char xBuf[maxXLen];
char yBuf[maxYLen];
int prefixFunc[maxYLen];
int transition[maxYLen][26];
int currentDP[maxYLen];
int nextDP[maxYLen];

void buildAutomaton(const char* pattern, int patternLen) {
  for (int idx = 0; idx < patternLen; ++idx) {
    if (idx == 0) {
      prefixFunc[idx] = 0;
      continue;
    }
    int matchLen = prefixFunc[idx - 1];
    while (matchLen > 0 && pattern[idx] != pattern[matchLen]) {
      matchLen = prefixFunc[matchLen - 1];
    }
    if (pattern[idx] == pattern[matchLen]) {
      ++matchLen;
    }
    prefixFunc[idx] = matchLen;
  }
  for (int state = 0; state < patternLen; ++state) {
    for (int letter = 0; letter < 26; ++letter) {
      char ch = 'a' + letter;
      if (ch == pattern[state]) {
        transition[state][letter] = state + 1;
      } else if (state == 0) {
        transition[state][letter] = 0;
      } else {
        int fallback = prefixFunc[state - 1];
        while (fallback > 0 && pattern[fallback] != ch) {
          fallback = prefixFunc[fallback - 1];
        }
        if (pattern[fallback] == ch) {
          ++fallback;
        }
        transition[state][letter] = fallback;
      }
    }
  }
}

int solveOneCase(const char* text, int textLen, const char* pattern, int patternLen) {
  if (patternLen == 0) return 0;
  buildAutomaton(pattern, patternLen);
  for (int state = 0; state < patternLen; ++state) {
    currentDP[state] = INF;
  }
  currentDP[0] = 0;
  for (int idx = 0; idx < textLen; ++idx) {
    int letter = text[idx] - 'a';
    for (int state = 0; state < patternLen; ++state) {
      nextDP[state] = INF;
    }
    for (int state = 0; state < patternLen; ++state) {
      if (currentDP[state] >= INF) continue;
      int keepState = transition[state][letter];
      if (keepState < patternLen) {
        if (currentDP[state] < nextDP[keepState]) {
          nextDP[keepState] = currentDP[state];
        }
      }
      int deleteCost = currentDP[state] + 1;
      if (deleteCost < nextDP[state]) {
        nextDP[state] = deleteCost;
      }
    }
    for (int state = 0; state < patternLen; ++state) {
      currentDP[state] = nextDP[state];
    }
  }
  int answer = INF;
  for (int state = 0; state < patternLen; ++state) {
    if (currentDP[state] < answer) {
      answer = currentDP[state];
    }
  }
  return answer;
}

bool readLine(char* buf, int bufSize) {
  int pos = 0;
  while (true) {
    int ch = getchar();
    if (ch == EOF) {
      buf[pos] = 0;
      return pos > 0;
    }
    if (ch == '\n') {
      buf[pos] = 0;
      return true;
    }
    if (pos < bufSize - 1) {
      buf[pos++] = ch;
    }
  }
}

int main() {
  while (true) {
    if (!readLine(xBuf, maxXLen)) break;
    if (!readLine(yBuf, maxYLen)) break;
    int xLen = strlen(xBuf);
    int yLen = strlen(yBuf);
    int result = solveOneCase(xBuf, xLen, yBuf, yLen);
    printf("%d\n", result);
  }
  return 0;
}