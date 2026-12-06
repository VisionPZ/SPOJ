#include <cstdio>

const int BUF_SIZE = 1 << 17;

char inputBuffer[BUF_SIZE * 16];
char outputBuffer[BUF_SIZE];
int obPos;

void flushOutput() {
  if (obPos) {
    fwrite(outputBuffer, 1, obPos, stdout);
    obPos = 0;
  }
}

void writeChar(char c) {
  outputBuffer[obPos++] = c;
  if (obPos >= BUF_SIZE) {
    flushOutput();
  }
}



int main() {
  size_t inputLen = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  bool processing = true;
  bool boldOn = false;
  bool italicOn = false;
  int pos = 0;
  while (pos < (int)inputLen) {
    char c = inputBuffer[pos];
    if (!processing) {
      if (c == '\\') {
        if (pos + 1 < (int)inputLen && inputBuffer[pos + 1] == '*') {
          processing = true;
          pos += 2;
          continue;
        }
      }
      writeChar(c);
      pos++;
      continue;
    }
    if (c != '\\') {
      writeChar(c);
      pos++;
      continue;
    }
    if (pos + 1 >= (int)inputLen) {
      writeChar('\\');
      pos++;
      continue;
    }
    char next = inputBuffer[pos + 1];
    switch (next) {
      case 'b':
        boldOn = !boldOn;
        pos += 2;
        break;
      case 'i':
        italicOn = !italicOn;
        pos += 2;
        break;
      case 's': {
        int start = pos + 2;
        int end = start;
        bool hasDigit = false;
        bool hasDot = false;
        while (end < (int)inputLen) {
          char d = inputBuffer[end];
          if (d >= '0' && d <= '9') {
            hasDigit = true;
            end++;
          } else if (d == '.' && !hasDot) {
            hasDot = true;
            end++;
          } else {
            break;
          }
        }
        if (hasDigit || hasDot) {
          pos = end;
        } else {
          pos += 2;
        }
        break;
      }
      case '*':
        processing = false;
        pos += 2;
        break;
      default:
        writeChar(next);
        pos += 2;
        break;
    }
  }
  flushOutput();
  return 0;
}