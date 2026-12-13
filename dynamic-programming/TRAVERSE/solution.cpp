#include <cstdint>
#include <cstdio>
#include <vector>

struct Big {
  std::vector<std::uint32_t> limb;

  bool isZero() const { return limb.empty(); }
};

static void addTo(Big &target, const Big &source) {
  if (source.limb.empty()) return;
  if (target.limb.size() < source.limb.size()) target.limb.resize(source.limb.size(), 0);
  std::uint64_t carry = 0;
  for (std::size_t index = 0; index < target.limb.size(); ++index) {
    std::uint64_t sum = carry + target.limb[index];
    if (index < source.limb.size()) sum += source.limb[index];
    target.limb[index] = static_cast<std::uint32_t>(sum % 1000000000ULL);
    carry = sum / 1000000000ULL;
  }
  while (carry != 0) {
    target.limb.push_back(static_cast<std::uint32_t>(carry % 1000000000ULL));
    carry /= 1000000000ULL;
  }
}

static void printBig(const Big &value) {
  if (value.limb.empty()) {
    std::printf("0");
    return;
  }
  std::printf("%u", static_cast<unsigned>(value.limb.back()));
  for (std::size_t index = value.limb.size() - 1; index-- > 0;) {
    std::printf("%09u", static_cast<unsigned>(value.limb[index]));
  }
}

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  if (n <= 0) return 0;
  std::vector<int> board(static_cast<std::size_t>(n) * n, 0);
  for (int row = 0; row < n; ++row) {
    for (int column = 0; column < n; ++column) {
      char cell;
      if (std::scanf(" %c", &cell) != 1) return 0;
      board[static_cast<std::size_t>(row) * n + column] = cell - '0';
    }
  }
  std::vector<Big> paths(static_cast<std::size_t>(n) * n);
  paths[0].limb.push_back(1);
  for (int row = 0; row < n; ++row) {
    for (int column = 0; column < n; ++column) {
      std::size_t index = static_cast<std::size_t>(row) * n + column;
      if (paths[index].isZero()) continue;
      int step = board[index];
      if (step == 0) continue;
      if (row + step < n) {
        addTo(paths[static_cast<std::size_t>(row + step) * n + column], paths[index]);
      }
      if (column + step < n) {
        addTo(paths[index + step], paths[index]);
      }
    }
  }
  printBig(paths[static_cast<std::size_t>(n - 1) * n + (n - 1)]);
  return 0;
}
