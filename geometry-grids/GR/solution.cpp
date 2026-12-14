#include <cstdio>

int main() {
  int n;
  long long turns;
  while (std::scanf("%d %lld", &n, &turns) == 2) {
    int matrix[25][25];
    int value = 1;
    for (int row = 0; row < n; row++) {
      for (int col = 0; col < n; col++) {
        matrix[row][col] = value++;
      }
    }
    int rotations = static_cast<int>(turns % 4);
    for (int step = 0; step < rotations; step++) {
      int rotated[25][25];
      for (int row = 0; row < n; row++) {
        for (int col = 0; col < n; col++) {
          rotated[col][n - 1 - row] = matrix[row][col];
        }
      }
      for (int row = 0; row < n; row++) {
        for (int col = 0; col < n; col++) {
          matrix[row][col] = rotated[row][col];
        }
      }
    }
    long long top = 0;
    long long bottom = 0;
    long long left = 0;
    long long right = 0;
    for (int index = 0; index < n; index++) {
      top += matrix[0][index];
      bottom += matrix[n - 1][index];
      left += matrix[index][0];
      right += matrix[index][n - 1];
    }
    long long best = top;
    const char *winner = "Ameen";
    if (bottom > best) {
      best = bottom;
      winner = "Atef";
    }
    if (left > best) {
      best = left;
      winner = "Sameh";
    }
    if (right > best) {
      best = right;
      winner = "Shafeek";
    }
    std::printf("%s\n", winner);
    for (int row = 0; row < n; row++) {
      for (int col = 0; col < n; col++) {
        std::printf("%d", matrix[row][col]);
        if (col + 1 < n) {
          std::printf(" ");
        } else {
          std::printf("\n");
        }
      }
    }
  }
  return 0;
}
