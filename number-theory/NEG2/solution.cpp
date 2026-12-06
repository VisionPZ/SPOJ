#include <cstdio>
#include <cstdlib>

int main() {
  char outputBuffer[64];
  int outputLength = 0;
  int value;
  if (fscanf(stdin, "%d", &value) != 1) return 0;
  if (value == 0) {
    outputBuffer[outputLength++] = '0';
  } else {
    while (value != 0) {
      int remainder = value % -2;
      value = value / -2;
      if (remainder < 0) {
        remainder += 2;
        value += 1;
      }
      outputBuffer[outputLength++] = char('0' + remainder);
    }
    int i = 0;
    int j = outputLength - 1;
    while (i < j) {
      char swapValue = outputBuffer[i];
      outputBuffer[i] = outputBuffer[j];
      outputBuffer[j] = swapValue;
      i += 1;
      j -= 1;
    }
  }
  outputBuffer[outputLength++] = '\n';
  fwrite(outputBuffer, 1, size_t(outputLength), stdout);
  return 0;
}