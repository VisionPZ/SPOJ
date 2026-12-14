#include <cstdio>

namespace {

constexpr long long kMod = 1000000007;
constexpr int kBits = 31;

struct Matrix {
  long long cell[5][5];
};

Matrix multiply(const Matrix &left, const Matrix &right) {
  Matrix result{};
  for (int row = 0; row < 5; row++) {
    for (int column = 0; column < 5; column++) {
      long long total = 0;
      for (int inner = 0; inner < 5; inner++) {
        total += left.cell[row][inner] * right.cell[inner][column] % kMod;
      }
      result.cell[row][column] = total % kMod;
    }
  }
  return result;
}

long long prefixSum(const Matrix *powers, long long index) {
  if (index < 3) {
    return 0;
  }
  long long state[5] = {1, 0, 0, 0, 1};
  long long exponent = index - 3;
  for (int bit = 0; exponent > 0; bit++, exponent >>= 1) {
    if ((exponent & 1) == 0) {
      continue;
    }
    long long next[5] = {};
    for (int row = 0; row < 5; row++) {
      long long total = 0;
      for (int column = 0; column < 5; column++) {
        total += powers[bit].cell[row][column] * state[column] % kMod;
      }
      next[row] = total % kMod;
    }
    for (int row = 0; row < 5; row++) {
      state[row] = next[row];
    }
  }
  return state[4];
}

}

int main() {
  Matrix powers[kBits]{};
  powers[0].cell[0][0] = 1;
  powers[0].cell[0][1] = 1;
  powers[0].cell[0][2] = 1;
  powers[0].cell[0][3] = 1;
  powers[0].cell[1][0] = 1;
  powers[0].cell[2][1] = 1;
  powers[0].cell[3][2] = 1;
  powers[0].cell[4][0] = 1;
  powers[0].cell[4][1] = 1;
  powers[0].cell[4][2] = 1;
  powers[0].cell[4][3] = 1;
  powers[0].cell[4][4] = 1;
  for (int bit = 1; bit < kBits; bit++) {
    powers[bit] = multiply(powers[bit - 1], powers[bit - 1]);
  }
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int index = 0; index < caseCount; index++) {
    long long low = 0;
    long long high = 0;
    if (std::scanf("%lld %lld", &low, &high) != 2) {
      return 0;
    }
    long long total = (prefixSum(powers, high) - prefixSum(powers, low - 1)) % kMod;
    if (total < 0) {
      total += kMod;
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
