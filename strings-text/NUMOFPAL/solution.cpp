#include <cstdio>
#include <cstring>

int main() {
  char text[1005];
  if (std::scanf("%1004s", text) != 1) return 0;
  const int length = static_cast<int>(std::strlen(text));
  long long palindromes = 0;
  for (int center = 0; center < length; center++) {
    for (int left = center, right = center;
         left >= 0 && right < length && text[left] == text[right];
         left--, right++) {
      palindromes++;
    }
    for (int left = center - 1, right = center;
         left >= 0 && right < length && text[left] == text[right];
         left--, right++) {
      palindromes++;
    }
  }
  std::printf("%lld\n", palindromes);
  return 0;
}
