#include <cstdio>
#include <vector>

int main() {
  static char inputBuffer[100005];
  std::size_t inputLength = std::fread(inputBuffer, 1, sizeof(inputBuffer) - 1, stdin);
  inputBuffer[inputLength] = '\0';
  std::size_t scanPosition = 0;
  while (scanPosition < inputLength && (inputBuffer[scanPosition] < 'a' || inputBuffer[scanPosition] > 'z')) {
    scanPosition++;
  }
  std::size_t stringStart = scanPosition;
  while (scanPosition < inputLength && inputBuffer[scanPosition] >= 'a' && inputBuffer[scanPosition] <= 'z') {
    scanPosition++;
  }
  const char* text = inputBuffer + stringStart;
  int length = static_cast<int>(scanPosition - stringStart);
  if (length == 0) {
    std::printf("0\n");
    return 0;
  }
  std::vector<int> failure(2 * length, -1);
  int rotationStart = 0;
  for (int position = 1; position < 2 * length; position++) {
    int candidate = position % length;
    int matchLength = failure[position - rotationStart - 1];
    while (matchLength != -1 && text[candidate] != text[(rotationStart + matchLength + 1) % length]) {
      if (text[candidate] < text[(rotationStart + matchLength + 1) % length]) {
        rotationStart = position - matchLength - 1;
      }
      matchLength = failure[matchLength];
    }
    int matched = (rotationStart + matchLength + 1) % length;
    if (matchLength == -1 && text[candidate] != text[matched]) {
      if (text[candidate] < text[matched]) {
        rotationStart = position;
      }
      failure[position - rotationStart] = -1;
    } else {
      failure[position - rotationStart] = matchLength + 1;
    }
  }
  std::printf("%d\n", rotationStart);
  return 0;
}
