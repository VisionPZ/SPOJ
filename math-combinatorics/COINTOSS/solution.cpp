#include <cstdio>

namespace {

const int BASE = 1000000000;
const int MAX_LIMBS = 40;

struct Big {
  int limb[MAX_LIMBS];
  int length;
};

void setOne(Big& value) {
  for (int index = 0; index < MAX_LIMBS; index++) value.limb[index] = 0;
  value.limb[0] = 1;
  value.length = 1;
}

void doubleBig(Big& value) {
  long long carry = 0;
  for (int index = 0; index < value.length; index++) {
    long long current = 2LL * value.limb[index] + carry;
    value.limb[index] = static_cast<int>(current % BASE);
    carry = current / BASE;
  }
  if (carry > 0) {
    value.limb[value.length] = static_cast<int>(carry);
    value.length++;
  }
}

void raiseTwo(Big& value, int exponent) {
  setOne(value);
  for (int step = 0; step < exponent; step++) doubleBig(value);
}

void subtractBig(Big& value, const Big& other) {
  long long borrow = 0;
  for (int index = 0; index < value.length; index++) {
    long long current = static_cast<long long>(value.limb[index]) - borrow;
    if (index < other.length) current -= other.limb[index];
    if (current < 0) {
      current += BASE;
      borrow = 1;
    } else {
      borrow = 0;
    }
    value.limb[index] = static_cast<int>(current);
  }
  while (value.length > 1 && value.limb[value.length - 1] == 0) value.length--;
}

void printBig(const Big& value) {
  std::printf("%d", value.limb[value.length - 1]);
  for (int index = value.length - 2; index >= 0; index--) {
    std::printf("%09d", value.limb[index]);
  }
  std::printf(".00\n");
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int n;
    int m;
    if (std::scanf("%d %d", &n, &m) != 2) return 0;
    Big total;
    Big done;
    raiseTwo(total, n + 1);
    raiseTwo(done, m + 1);
    subtractBig(total, done);
    printBig(total);
  }
  return 0;
}
