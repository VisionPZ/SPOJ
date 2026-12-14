#include <cstdio>

const int MAX_N = 30;

long long modulus;

void multiply(const long long left[MAX_N][MAX_N], const long long right[MAX_N][MAX_N],
              long long result[MAX_N][MAX_N], int size) {
  for (int row = 0; row < size; row++) {
    for (int column = 0; column < size; column++) {
      unsigned long long total = 0;
      for (int inner = 0; inner < size; inner++) {
        total += (unsigned long long)left[row][inner] *
                 (unsigned long long)right[inner][column];
      }
      result[row][column] = (long long)(total % (unsigned long long)modulus);
    }
  }
}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int size;
    long long digits;
    long long index;
    if (std::scanf("%d %lld %lld", &size, &digits, &index) != 3) return 0;
    modulus = 1;
    for (long long step = 0; step < digits; step++) modulus *= 10;
    long long answer;
    if (index < size) {
      answer = index % modulus;
    } else {
      long long matrix[MAX_N][MAX_N];
      long long power[MAX_N][MAX_N];
      long long buffer[MAX_N][MAX_N];
      for (int row = 0; row < size; row++) {
        for (int column = 0; column < size; column++) {
          matrix[row][column] = (row == 0) ? 1 : (column == row - 1 ? 1 : 0);
          power[row][column] = (row == column) ? 1 : 0;
        }
      }
      long long exponent = index - (size - 1);
      while (exponent > 0) {
        if (exponent & 1LL) {
          multiply(power, matrix, buffer, size);
          for (int row = 0; row < size; row++)
            for (int column = 0; column < size; column++)
              power[row][column] = buffer[row][column];
        }
        multiply(matrix, matrix, buffer, size);
        for (int row = 0; row < size; row++)
          for (int column = 0; column < size; column++)
            matrix[row][column] = buffer[row][column];
        exponent >>= 1;
      }
      answer = 0;
      for (int column = 0; column < size; column++) {
        answer = (answer + power[0][column] * (long long)(size - 1 - column)) %
                 modulus;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
