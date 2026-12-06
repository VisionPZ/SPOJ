const int flushBufferSize = 1 << 17;

#include <cstdio>
#include <cstring>
#include <cmath>
#include <cstdlib>

const int maxN = 125;
const double epsilon = 1e-12;

int testCaseCount;
int instructionCount;
double branchProb;
char targetLabel[12];
char labels[maxN][12];
char branchLabels[maxN][12];
double matrix[maxN][maxN + 1];
double answer[maxN];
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

void writeDouble(double value, int precision) {
  char tmp[512];
  int pos = snprintf(tmp, 32, "%.*f", precision, value);
  if (outputPos + pos >= flushBufferSize) flushOutput();
  for (int i = 0; i < pos; i++) outputBuf[outputPos++] = tmp[i];
}

int findLineByLabel(const char* label) {
  for (int i = 0; i < instructionCount; i++)
    if (strcmp(labels[i], label) == 0) return i;
  return -1;
}

void solveSystem() {
  int n = instructionCount;
  for (int col = 0; col < n; col++) {
    int pivotRow = col;
    double maxAbs = fabs(matrix[col][col]);
    for (int row = col + 1; row < n; row++) {
      if (fabs(matrix[row][col]) > maxAbs) {
        maxAbs = fabs(matrix[row][col]);
        pivotRow = row;
      }
    }
    if (maxAbs < epsilon) continue;
    if (pivotRow != col) {
      for (int j = col; j <= n; j++) {
        double temp = matrix[col][j];
        matrix[col][j] = matrix[pivotRow][j];
        matrix[pivotRow][j] = temp;
      }
    }
    double pivotVal = matrix[col][col];
    for (int j = col; j <= n; j++) matrix[col][j] /= pivotVal;
    for (int row = 0; row < n; row++) {
      if (row == col) continue;
      double factor = matrix[row][col];
      if (fabs(factor) < epsilon) continue;
      for (int j = col; j <= n; j++) matrix[row][j] -= factor * matrix[col][j];
    }
  }
  for (int i = 0; i < n; i++) {
    answer[i] = matrix[i][n];
    if (fabs(answer[i]) < epsilon) answer[i] = 0.0;
  }
}

int main() {
  scanf("%d", &testCaseCount);
  for (int caseIndex = 0; caseIndex < testCaseCount; caseIndex++) {
    scanf("%d %lf %s", &instructionCount, &branchProb, targetLabel);
    for (int i = 0; i < instructionCount; i++)
      scanf("%s %s", labels[i], branchLabels[i]);
    for (int i = 0; i < instructionCount; i++)
      for (int j = 0; j <= instructionCount; j++)
        matrix[i][j] = 0.0;
    for (int i = 0; i < instructionCount; i++) {
      if (strcmp(labels[i], "end") == 0) {
        matrix[i][i] = 1.0;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
      } else if (strcmp(labels[i], "start") == 0) {
        matrix[i][i] = 1.0;
        if (i + 1 < instructionCount) matrix[i][i + 1] = -1.0;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
      } else {
        matrix[i][i] = 1.0;
        int branchIndex = findLineByLabel(branchLabels[i]);
        if (branchIndex >= 0) matrix[i][branchIndex] -= branchProb;
        if (i + 1 < instructionCount) matrix[i][i + 1] -= 1.0 - branchProb;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
      }
    }
    solveSystem();
    int startIndex = findLineByLabel("start");
    int targetIndex = findLineByLabel(targetLabel);
    double result = 0.0;
    if (startIndex >= 0 && targetIndex >= 0) result = answer[startIndex];
    writeString("Expected number of times label ");
    writeString(targetLabel);
    writeString(" is executed is ");
    writeDouble(result, 5);
    writeString("\n");
  }
  flushOutput();
  return 0;
}