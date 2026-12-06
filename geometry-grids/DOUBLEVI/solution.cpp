#include <cstdio>
#include <string>
#include <vector>

struct Pixel {
  int row;
  int col;
};

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static int nextInt(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return 0;
  }
  int value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - '0');
    pos++;
  }
  return value;
}

static std::string nextToken(const std::string &data, size_t &pos) {
  while (pos < data.size() && data[pos] != '.' && data[pos] != 'o' && data[pos] != '#') {
    pos++;
  }
  if (pos >= data.size()) {
    return "";
  }
  size_t start = pos;
  while (pos < data.size() && (data[pos] == '.' || data[pos] == 'o' || data[pos] == '#')) {
    pos++;
  }
  return data.substr(start, pos - start);
}

int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  int testCase = 1;

  while (true) {
    int nSymbols = nextInt(inputData, scanPos);
    int rows = nextInt(inputData, scanPos);
    int cols = nextInt(inputData, scanPos);
    if (nSymbols == 0 && rows == 0 && cols == 0) {
      break;
    }

    std::vector<std::vector<std::string>> grids(nSymbols, std::vector<std::string>(rows));
    for (int row = 0; row < rows; row++) {
      for (int sym = 0; sym < nSymbols; sym++) {
        grids[sym][row] = nextToken(inputData, scanPos);
      }
    }

    bool possible = true;

    for (int sym = 0; sym < nSymbols && possible; sym++) {
      std::vector<Pixel> inkPixels;
      for (int row = 0; row < rows; row++) {
        for (int col = 0; col < cols; col++) {
          if (grids[sym][row][col] == 'o') {
            inkPixels.push_back({row, col});
          }
        }
      }

      bool found = false;

      for (size_t i = 0; i < inkPixels.size() && !found; i++) {
        int r = inkPixels[i].row;
        int c = inkPixels[i].col;
        bool unique = true;
        for (int other = 0; other < nSymbols && unique; other++) {
          if (other == sym) continue;
          if (grids[other][r][c] != '.') {
            unique = false;
          }
        }
        if (unique) {
          grids[sym][r][c] = '#';
          found = true;
        }
      }

      for (size_t i1 = 0; i1 < inkPixels.size() && !found; i1++) {
        for (size_t i2 = i1 + 1; i2 < inkPixels.size() && !found; i2++) {
          Pixel p1 = inkPixels[i1];
          Pixel p2 = inkPixels[i2];
          bool unique = true;
          for (int other = 0; other < nSymbols && unique; other++) {
            if (other == sym) continue;
            if (grids[other][p1.row][p1.col] != '.' &&
                grids[other][p2.row][p2.col] != '.') {
              unique = false;
            }
          }
          if (unique) {
            grids[sym][p1.row][p1.col] = '#';
            grids[sym][p2.row][p2.col] = '#';
            found = true;
          }
        }
      }

      if (!found) {
        possible = false;
      }
    }

    printf("Test %d\n", testCase);

    if (!possible) {
      printf("impossible\n");
    } else {
      for (int row = 0; row < rows; row++) {
        for (int sym = 0; sym < nSymbols; sym++) {
          printf("%s", grids[sym][row].c_str());
          if (sym + 1 < nSymbols) {
            printf(" ");
          }
        }
        printf("\n");
      }
    }

    testCase++;
  }

  return 0;
}