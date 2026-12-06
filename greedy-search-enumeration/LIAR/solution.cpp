const int flushBufferSize = 1 << 17;

#include <cstdio>
#include <cstring>
#include <algorithm>

const int maxN = 75;

int testCount;
int studentCount;
char statements[maxN][maxN + 1];
char outputBuf[flushBufferSize];
int outputPos;

void flushOutput() {
  fwrite(outputBuf, 1, outputPos, stdout);
  outputPos = 0;
}

void writeString(const char* text) {
  int len = 0;
  while (text[len]) len++;
  if (outputPos + len >= flushBufferSize) flushOutput();
  for (int i = 0; i < len; i++) outputBuf[outputPos++] = text[i];
}

void writeInt(int value) {
  char tmp[12];
  int pos = 11;
  tmp[11] = 0;
  if (value == 0) tmp[--pos] = '0';
  else while (value) { tmp[--pos] = '0' + (value % 10); value /= 10; }
  int len = 11 - pos;
  if (outputPos + len >= flushBufferSize) flushOutput();
  for (int i = 0; i < len; i++) outputBuf[outputPos++] = tmp[pos + i];
}

int main() {
  scanf("%d", &testCount);
  for (int caseIndex = 1; caseIndex <= testCount; caseIndex++) {
    scanf("%d", &studentCount);
    for (int i = 0; i < studentCount; i++) scanf("%s", statements[i]);

    int minLiars = studentCount;
    int maxLiars = 0;
    bool anySolution = false;

    bool allLiarsPossible = true;
    for (int i = 0; i < studentCount && allLiarsPossible; i++) {
      bool hasTruth = false;
      for (int j = 0; j < studentCount; j++) {
        if (statements[i][j] == 'T') { hasTruth = true; break; }
      }
      if (!hasTruth) allLiarsPossible = false;
    }
    if (allLiarsPossible) {
      anySolution = true;
      minLiars = studentCount;
      maxLiars = studentCount;
    }

    for (int pivot = 0; pivot < studentCount; pivot++) {
      if (statements[pivot][pivot] == 'L') continue;
      bool consistent = true;
      for (int i = 0; i < studentCount && consistent; i++) {
        bool sameRow = true;
        for (int j = 0; j < studentCount; j++) {
          if (statements[i][j] != statements[pivot][j]) { sameRow = false; break; }
        }
        if (sameRow) {
          if (statements[pivot][i] != 'T') consistent = false;
        } else {
          if (statements[pivot][i] != 'L') consistent = false;
        }
      }
      if (consistent) {
        anySolution = true;
        int liarCount = 0;
        for (int k = 0; k < studentCount; k++) {
          if (statements[pivot][k] == 'L') liarCount++;
        }
        if (liarCount < minLiars) minLiars = liarCount;
        if (liarCount > maxLiars) maxLiars = liarCount;
      }
    }

    if (!anySolution) {
      writeString("Class Room#");
      writeInt(caseIndex);
      writeString(" is paradoxical\n");
    } else {
      writeString("Class Room#");
      writeInt(caseIndex);
      writeString(" contains atleast ");
      writeInt(minLiars);
      writeString(" and atmost ");
      writeInt(maxLiars);
      writeString(" liars\n");
    }
  }
  flushOutput();
  return 0;
}