#include <cstdint>
#include <cstdio>
#include <string>

using u64 = std::uint64_t;
using u128 = unsigned __int128;
using i128 = __int128;

struct U192 {
  u64 w[3];
};

U192 multiply(u128 left, u128 right) {
  u64 a0 = static_cast<u64>(left);
  u64 a1 = static_cast<u64>(left >> 64);
  u64 b0 = static_cast<u64>(right);
  u64 b1 = static_cast<u64>(right >> 64);
  u128 p0 = static_cast<u128>(a0) * b0;
  u128 t1 = static_cast<u128>(a1) * b0 + static_cast<u64>(p0 >> 64);
  u128 t2 = static_cast<u128>(a0) * b1 + static_cast<u64>(t1);
  u64 high = static_cast<u64>(static_cast<u128>(a1) * b1 + (t1 >> 64) + (t2 >> 64));
  return U192{{static_cast<u64>(p0), static_cast<u64>(t2), high}};
}

int compare(const U192 &left, const U192 &right) {
  for (int index = 2; index >= 0; index--) {
    if (left.w[index] != right.w[index]) {
      return left.w[index] < right.w[index] ? -1 : 1;
    }
  }
  return 0;
}

U192 subtract(const U192 &left, const U192 &right) {
  U192 result{};
  u64 borrow = 0;
  for (int index = 0; index < 3; index++) {
    u128 lhs = left.w[index];
    u128 rhs = static_cast<u128>(right.w[index]) + borrow;
    if (lhs >= rhs) {
      result.w[index] = static_cast<u64>(lhs - rhs);
      borrow = 0;
    } else {
      result.w[index] = static_cast<u64>((static_cast<u128>(1) << 64) + lhs - rhs);
      borrow = 1;
    }
  }
  return result;
}

u128 integer_sqrt(const U192 &value, u128 upper) {
  u128 low = 0;
  u128 high = upper;
  while (low < high) {
    u128 middle = low + (high - low + 1) / 2;
    if (compare(multiply(middle, middle), value) <= 0) {
      low = middle;
    } else {
      high = middle - 1;
    }
  }
  return low;
}

bool is_root(u128 n, u128 p, u128 aSum, u128 bigS) {
  if (n < 7) return false;
  if ((12 * bigS) % n != 0) return false;
  return aSum * n + 12 * bigS / n == p;
}

bool valid_length(u128 n, long long x, long long y, u128 p, u128 aSum, u128 bigS) {
  if (!is_root(n, p, aSum, bigS)) return false;
  i128 diff = static_cast<i128>(y) - x;
  i128 span = static_cast<i128>(n - 6);
  if (diff % span != 0) return false;
  i128 difference = diff / span;
  i128 first = static_cast<i128>(x) - 2 * difference;
  i128 last = static_cast<i128>(y) + 3 * difference;
  return first >= 1 && last >= 1;
}

void append_unsigned(std::string &out, u128 value) {
  char buffer[48];
  int length = 0;
  if (value == 0) buffer[length++] = '0';
  while (value > 0) {
    buffer[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  while (length > 0) out.push_back(buffer[--length]);
}

void append_signed(std::string &out, i128 value) {
  if (value < 0) {
    out.push_back('-');
    value = -value;
  }
  append_unsigned(out, static_cast<u128>(value));
}

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::string out;
  while (caseCount-- > 0) {
    long long x = 0;
    long long y = 0;
    long long sum = 0;
    if (std::scanf("%lld %lld %lld", &x, &y, &sum) != 3) return 0;
    u128 bigX = static_cast<u128>(x);
    u128 bigY = static_cast<u128>(y);
    u128 bigS = static_cast<u128>(sum);
    u128 aSum = bigX + bigY;
    u128 p = 7 * bigX + 5 * bigY + 2 * bigS;
    U192 square = multiply(p, p);
    U192 cross = multiply(aSum * 48, bigS);
    U192 discriminant = subtract(square, cross);
    u128 root = integer_sqrt(discriminant, p);
    u128 denominator = 2 * aSum;
    u128 best = 0;
    u128 numerators[2] = {p + root, p - root};
    for (int index = 0; index < 2; index++) {
      if (numerators[index] % denominator != 0) continue;
      u128 n = numerators[index] / denominator;
      if (n > best && valid_length(n, x, y, p, aSum, bigS)) best = n;
    }
    if (best == 0) continue;
    i128 difference = (static_cast<i128>(y) - x) / static_cast<i128>(best - 6);
    i128 first = static_cast<i128>(x) - 2 * difference;
    append_unsigned(out, best);
    out.push_back('\n');
    i128 term = first;
    for (u128 index = 0; index < best; index++) {
      if (index) out.push_back(' ');
      append_signed(out, term);
      term += difference;
    }
    out.push_back('\n');
  }
  if (!out.empty()) std::fwrite(out.data(), 1, out.size(), stdout);
  return 0;
}
