#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

const int kBufferBytes = 1 << 20;

char inputBuffer[kBufferBytes];
int inputLength = 0;
int inputPosition = 0;

int readByte() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, kBufferBytes, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool readInt(int &value) {
  int byte = readByte();
  while (byte != -1 && (byte < '0' || byte > '9')) byte = readByte();
  if (byte == -1) return false;
  value = 0;
  while (byte >= '0' && byte <= '9') {
    value = value * 10 + (byte - '0');
    byte = readByte();
  }
  return true;
}

bool readCommand(char &command) {
  int byte = readByte();
  while (byte != -1 && byte != 'D' && byte != 'C' && byte != 'Q') byte = readByte();
  if (byte == -1) return false;
  command = static_cast<char>(byte);
  return true;
}

void add(std::vector<int> &tree, int position, int delta) {
  const int size = static_cast<int>(tree.size()) - 1;
  for (; position <= size; position += position & -position) tree[position] += delta;
}

int prefixSum(const std::vector<int> &tree, int position) {
  int total = 0;
  for (; position > 0; position -= position & -position) total += tree[position];
  return total;
}

void appendInt(std::string &output, int value) {
  char digits[12];
  int length = 0;
  if (value == 0) digits[length++] = '0';
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (length > 0) output.push_back(digits[--length]);
  output.push_back('\n');
}

int compressedIndex(const std::vector<int> &coordinates, int value) {
  return static_cast<int>(
      std::lower_bound(coordinates.begin(), coordinates.end(), value) -
      coordinates.begin());
}

}

int main() {
  int operationCount;
  if (!readInt(operationCount)) return 0;
  std::vector<char> commands(operationCount);
  std::vector<int> firstArgument(operationCount);
  std::vector<int> secondArgument(operationCount);
  std::vector<int> coordinates;
  coordinates.reserve(2 * static_cast<size_t>(operationCount));
  for (int index = 0; index < operationCount; index++) {
    char command;
    if (!readCommand(command)) return 0;
    commands[index] = command;
    if (command == 'C') {
      if (!readInt(firstArgument[index])) return 0;
    } else {
      if (!readInt(firstArgument[index]) || !readInt(secondArgument[index])) return 0;
      coordinates.push_back(firstArgument[index]);
      coordinates.push_back(secondArgument[index]);
    }
  }
  std::sort(coordinates.begin(), coordinates.end());
  coordinates.erase(std::unique(coordinates.begin(), coordinates.end()),
                    coordinates.end());
  const int coordinateCount = static_cast<int>(coordinates.size());
  std::vector<int> leftTree(coordinateCount + 1, 0);
  std::vector<int> rightTree(coordinateCount + 1, 0);
  int addedCount = 0;
  for (int index = 0; index < operationCount; index++) {
    if (commands[index] == 'D') addedCount++;
  }
  std::vector<int> segmentLeft(addedCount + 1, 0);
  std::vector<int> segmentRight(addedCount + 1, 0);
  std::string output;
  output.reserve(static_cast<size_t>(operationCount) * 8);
  int added = 0;
  for (int index = 0; index < operationCount; index++) {
    const char command = commands[index];
    if (command == 'D') {
      added++;
      segmentLeft[added] = firstArgument[index];
      segmentRight[added] = secondArgument[index];
      add(leftTree, compressedIndex(coordinates, segmentLeft[added]) + 1, 1);
      add(rightTree, compressedIndex(coordinates, segmentRight[added]) + 1, 1);
    } else if (command == 'C') {
      const int which = firstArgument[index];
      add(leftTree, compressedIndex(coordinates, segmentLeft[which]) + 1, -1);
      add(rightTree, compressedIndex(coordinates, segmentRight[which]) + 1, -1);
    } else {
      const int left = firstArgument[index];
      const int right = secondArgument[index];
      const int rightLimit = static_cast<int>(
          std::upper_bound(coordinates.begin(), coordinates.end(), right) -
          coordinates.begin());
      const int leftLimit = compressedIndex(coordinates, left);
      appendInt(output, prefixSum(leftTree, rightLimit) -
                            prefixSum(rightTree, leftLimit));
    }
  }
  if (std::fwrite(output.data(), 1, output.size(), stdout) != output.size()) return 0;
  return 0;
}
