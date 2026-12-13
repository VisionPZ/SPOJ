#include <algorithm>
#include <cstdio>
#include <string>

namespace {

constexpr int kMaxColors = 100000;
constexpr int kMaxDwarfs = 300000;
constexpr int kMaxTree = 524288;

char inputBuffer[1 << 22];
int inputLength = 0;
int inputOffset = 0;

bool refill() {
  inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
  inputOffset = 0;
  return inputLength > 0;
}

bool readInt(int& value) {
  while (true) {
    if (inputOffset >= inputLength && !refill()) return false;
    if (inputBuffer[inputOffset] > ' ') break;
    ++inputOffset;
  }
  value = 0;
  while (inputOffset < inputLength && inputBuffer[inputOffset] > ' ') {
    value = value * 10 + (inputBuffer[inputOffset] - '0');
    ++inputOffset;
  }
  return true;
}

struct Candidate {
  int color;
  int surplus;
};

Candidate combine(const Candidate& first, const Candidate& second) {
  if (first.surplus == 0) return second;
  if (second.surplus == 0) return first;
  if (first.color == second.color) return {first.color, first.surplus + second.surplus};
  if (first.surplus > second.surplus) return {first.color, first.surplus - second.surplus};
  return {second.color, second.surplus - first.surplus};
}

int colorStart[kMaxColors + 2];
int colorCursor[kMaxColors + 2];
int dwarfColor[kMaxDwarfs];
int colorPositions[kMaxDwarfs];
Candidate tree[2 * kMaxTree];

}

int main() {
  int dwarfCount = 0;
  int colorCount = 0;
  if (!readInt(dwarfCount) || !readInt(colorCount)) return 0;
  for (int index = 0; index < dwarfCount; ++index) {
    if (!readInt(dwarfColor[index])) return 0;
    ++colorStart[dwarfColor[index] + 1];
  }
  for (int color = 1; color <= colorCount + 1; ++color) {
    colorStart[color] += colorStart[color - 1];
  }
  for (int color = 0; color <= colorCount + 1; ++color) {
    colorCursor[color] = colorStart[color];
  }
  for (int index = 0; index < dwarfCount; ++index) {
    colorPositions[colorCursor[dwarfColor[index]]++] = index;
  }
  int size = 1;
  while (size < dwarfCount) size <<= 1;
  for (int index = 0; index < dwarfCount; ++index) {
    tree[size + index] = {dwarfColor[index], 1};
  }
  for (int index = size - 1; index >= 1; --index) {
    tree[index] = combine(tree[2 * index], tree[2 * index + 1]);
  }
  int queryCount = 0;
  if (!readInt(queryCount)) return 0;
  std::string output;
  output.reserve(static_cast<size_t>(queryCount) * 8);
  for (int query = 0; query < queryCount; ++query) {
    int left = 0;
    int right = 0;
    if (!readInt(left) || !readInt(right)) return 0;
    Candidate leftCandidate{0, 0};
    Candidate rightCandidate{0, 0};
    int low = left - 1 + size;
    int high = right + size;
    while (low < high) {
      if ((low & 1) != 0) leftCandidate = combine(leftCandidate, tree[low++]);
      if ((high & 1) != 0) rightCandidate = combine(tree[--high], rightCandidate);
      low >>= 1;
      high >>= 1;
    }
    Candidate candidate = combine(leftCandidate, rightCandidate);
    int color = candidate.color;
    const int* begin = colorPositions + colorStart[color];
    const int* end = colorPositions + colorStart[color + 1];
    int occurrences = static_cast<int>(
        std::upper_bound(begin, end, right - 1) - std::lower_bound(begin, end, left - 1));
    if (2 * occurrences > right - left + 1) {
      output += "yes ";
      output += std::to_string(color);
      output += '\n';
    } else {
      output += "no\n";
    }
  }
  (void)std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
