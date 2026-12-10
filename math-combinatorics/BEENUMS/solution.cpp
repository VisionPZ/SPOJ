#include <cmath>
#include <cstdio>

int main() {
  long long value;
  while (std::scanf("%lld", &value) == 1 && value != -1) {
    const long long discriminant = 12 * value - 3;
    long long root = static_cast<long long>(std::sqrt(static_cast<double>(discriminant)));
    while (root * root < discriminant) root++;
    while (root * root > discriminant) root--;
    const bool beehive = root * root == discriminant && (root - 3) % 6 == 0;
    std::printf("%c\n", beehive ? 'Y' : 'N');
  }
  return 0;
}
