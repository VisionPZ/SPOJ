#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

constexpr int kBlockSize = 700;
constexpr std::size_t kInputCapacity = 1u << 23;

char input[kInputCapacity];

struct Reader {
  const char* cursor = input;
  const char* end = input;

  void load() {
    const std::size_t length = std::fread(input, 1, kInputCapacity, stdin);
    if (std::ferror(stdin) != 0) {
      end = input;
      return;
    }
    end = input + length;
  }

  int nextInt() {
    while (cursor < end && (*cursor < '0' || *cursor > '9')) cursor++;
    int value = 0;
    while (cursor < end && *cursor >= '0' && *cursor <= '9') {
      value = value * 10 + (*cursor - '0');
      cursor++;
    }
    return value;
  }

  char nextKind() {
    while (cursor < end &&
           (*cursor == ' ' || *cursor == '\n' || *cursor == '\r' || *cursor == '\t')) {
      cursor++;
    }
    return cursor < end ? *cursor++ : '\0';
  }
};

}

int main() {
  Reader reader;
  reader.load();
  const int cowCount = reader.nextInt();
  const int operationCount = reader.nextInt();
  std::vector<int> values(static_cast<std::size_t>(cowCount));
  for (int index = 0; index < cowCount; index++) {
    values[static_cast<std::size_t>(index)] = reader.nextInt();
  }
  const int blockCount = (cowCount + kBlockSize - 1) / kBlockSize;
  std::vector<std::vector<int>> blocks(static_cast<std::size_t>(blockCount));
  for (int block = 0; block < blockCount; block++) {
    const int start = block * kBlockSize;
    const int end = std::min(cowCount, start + kBlockSize);
    blocks[static_cast<std::size_t>(block)].assign(values.begin() + start, values.begin() + end);
    std::sort(blocks[static_cast<std::size_t>(block)].begin(),
              blocks[static_cast<std::size_t>(block)].end());
  }
  for (int operation = 0; operation < operationCount; operation++) {
    const char kind = reader.nextKind();
    if (kind == 'M') {
      int position = reader.nextInt() - 1;
      const int value = reader.nextInt();
      std::vector<int>& block = blocks[static_cast<std::size_t>(position / kBlockSize)];
      const int oldValue = values[static_cast<std::size_t>(position)];
      block.erase(std::lower_bound(block.begin(), block.end(), oldValue));
      block.insert(std::upper_bound(block.begin(), block.end(), value), value);
      values[static_cast<std::size_t>(position)] = value;
    } else {
      int left = reader.nextInt() - 1;
      int right = reader.nextInt() - 1;
      const int limit = reader.nextInt();
      int total = 0;
      const int leftBlock = left / kBlockSize;
      const int rightBlock = right / kBlockSize;
      if (leftBlock == rightBlock) {
        for (int index = left; index <= right; index++) {
          total += values[static_cast<std::size_t>(index)] <= limit;
        }
      } else {
        const int leftEnd = (leftBlock + 1) * kBlockSize;
        for (int index = left; index < leftEnd; index++) {
          total += values[static_cast<std::size_t>(index)] <= limit;
        }
        for (int block = leftBlock + 1; block < rightBlock; block++) {
          const std::vector<int>& sorted = blocks[static_cast<std::size_t>(block)];
          total += static_cast<int>(std::upper_bound(sorted.begin(), sorted.end(), limit) -
                                    sorted.begin());
        }
        const int rightStart = rightBlock * kBlockSize;
        for (int index = rightStart; index <= right; index++) {
          total += values[static_cast<std::size_t>(index)] <= limit;
        }
      }
      std::printf("%d\n", total);
    }
  }
  return 0;
}
