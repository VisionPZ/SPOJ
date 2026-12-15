#include <cstddef>
#include <cstdio>
#include <vector>

class FastInput {
 public:
  bool nextInt(int& value) {
    int character = readChar();
    while (character != EOF && (character < '0' || character > '9')) {
      character = readChar();
    }
    if (character == EOF) return false;
    value = 0;
    while (character >= '0' && character <= '9') {
      value = value * 10 + (character - '0');
      character = readChar();
    }
    return true;
  }

 private:
  int readChar() {
    if (position_ == length_) {
      length_ = std::fread(buffer_, 1, sizeof(buffer_), stdin);
      position_ = 0;
      if (length_ == 0) return EOF;
    }
    return static_cast<unsigned char>(buffer_[position_++]);
  }

  char buffer_[1 << 16];
  std::size_t position_ = 0;
  std::size_t length_ = 0;
};

void ringCell(int ring, int side, int step, int& row, int& column) {
  const int edge = side - 1;
  if (step < edge) {
    row = ring;
    column = ring + step;
  } else if (step < 2 * edge) {
    row = ring + step - edge;
    column = ring + edge;
  } else if (step < 3 * edge) {
    row = ring + edge;
    column = ring + edge - (step - 2 * edge);
  } else {
    row = ring + edge - (step - 3 * edge);
    column = ring;
  }
}

int main() {
  FastInput input;
  std::vector<int> grid;
  std::vector<int> observed;
  std::vector<int> target;
  int testNumber = 0;
  while (true) {
    int n = 0;
    if (!input.nextInt(n) || n == 0) return 0;
    ++testNumber;
    grid.resize(static_cast<std::size_t>(n) * static_cast<std::size_t>(n));
    for (std::size_t index = 0; index < grid.size(); ++index) {
      if (!input.nextInt(grid[index])) return 0;
    }
    bool possible = true;
    for (int ring = 0; ring < (n + 1) / 2 && possible; ++ring) {
      const int side = n - 2 * ring;
      if (side == 1) {
        const std::size_t index =
            static_cast<std::size_t>(ring) * static_cast<std::size_t>(n) +
            static_cast<std::size_t>(ring);
        possible = grid[index] == ring * n + ring + 1;
        continue;
      }
      const int length = 4 * (side - 1);
      observed.resize(static_cast<std::size_t>(length));
      target.resize(static_cast<std::size_t>(length));
      for (int step = 0; step < length; ++step) {
        int row = 0;
        int column = 0;
        ringCell(ring, side, step, row, column);
        observed[static_cast<std::size_t>(step)] =
            grid[static_cast<std::size_t>(row) * static_cast<std::size_t>(n) +
                 static_cast<std::size_t>(column)];
        target[static_cast<std::size_t>(step)] = row * n + column + 1;
      }
      int offset = -1;
      for (int index = 0; index < length; ++index) {
        if (target[static_cast<std::size_t>(index)] == observed[0]) {
          offset = index;
          break;
        }
      }
      if (offset < 0) {
        possible = false;
        continue;
      }
      for (int step = 0; step < length; ++step) {
        if (observed[static_cast<std::size_t>(step)] !=
            target[static_cast<std::size_t>((offset + step) % length)]) {
          possible = false;
          break;
        }
      }
    }
    std::printf("%d. %s\n", testNumber, possible ? "YES" : "NO");
  }
}
