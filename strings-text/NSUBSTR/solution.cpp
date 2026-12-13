#include <cstdio>
#include <cstring>

using namespace std;

static const int alphabetSize = 26;
static const int maxTextLength = 250000;
static const int maxStates = 2 * maxTextLength + 2;

static char text[maxTextLength + 5];
static int longestLength[maxStates];
static int suffixLink[maxStates];
static int occurrence[maxStates];
static int transitions[maxStates * alphabetSize];
static int order[maxStates];
static int bucket[maxTextLength + 2];
static int best[maxTextLength + 2];
static char output[(maxTextLength + 1) * 7];

int main() {
  if (scanf("%250004s", text) != 1) return 0;
  int textLength = (int)strlen(text);
  int stateCount = 1;
  int lastState = 1;
  for (int position = 0; position < textLength; ++position) {
    int symbol = text[position] - 'a';
    int current = ++stateCount;
    longestLength[current] = longestLength[lastState] + 1;
    occurrence[current] = 1;
    int p = lastState;
    while (p != 0 && transitions[p * alphabetSize + symbol] == 0) {
      transitions[p * alphabetSize + symbol] = current;
      p = suffixLink[p];
    }
    if (p == 0) {
      suffixLink[current] = 1;
    } else {
      int q = transitions[p * alphabetSize + symbol];
      if (longestLength[p] + 1 == longestLength[q]) {
        suffixLink[current] = q;
      } else {
        int clone = ++stateCount;
        longestLength[clone] = longestLength[p] + 1;
        memcpy(&transitions[clone * alphabetSize],
               &transitions[q * alphabetSize],
               sizeof(int) * alphabetSize);
        suffixLink[clone] = suffixLink[q];
        while (p != 0 && transitions[p * alphabetSize + symbol] == q) {
          transitions[p * alphabetSize + symbol] = clone;
          p = suffixLink[p];
        }
        suffixLink[q] = clone;
        suffixLink[current] = clone;
      }
    }
    lastState = current;
  }
  for (int state = 1; state <= stateCount; ++state) ++bucket[longestLength[state]];
  for (int length = 1; length <= textLength; ++length) bucket[length] += bucket[length - 1];
  for (int state = stateCount; state >= 1; --state) {
    order[bucket[longestLength[state]]] = state;
    --bucket[longestLength[state]];
  }
  for (int index = stateCount; index >= 1; --index) {
    int state = order[index];
    if (suffixLink[state] != 0) occurrence[suffixLink[state]] += occurrence[state];
  }
  for (int state = 1; state <= stateCount; ++state) {
    int length = longestLength[state];
    if (occurrence[state] > best[length]) best[length] = occurrence[state];
  }
  for (int length = textLength - 1; length >= 1; --length) {
    if (best[length + 1] > best[length]) best[length] = best[length + 1];
  }
  char* cursor = output;
  for (int length = 1; length <= textLength; ++length) {
    int value = best[length];
    char digits[8];
    int digitCount = 0;
    while (value > 0) {
      digits[digitCount++] = (char)('0' + value % 10);
      value /= 10;
    }
    while (digitCount > 0) *cursor++ = digits[--digitCount];
    *cursor++ = '\n';
  }
  if (cursor != output) fwrite(output, 1, (size_t)(cursor - output), stdout);
  return 0;
}
