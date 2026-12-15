#include <cctype>
#include <cstdio>
#include <string>

int main() {
  int tests = 0;
  if (std::scanf("%d", &tests) != 1) return 0;
  int ch = 0;
  while ((ch = std::getchar()) != '\n' && ch != EOF) {
  }
  char line[1024];
  for (int test = 0; test < tests; test++) {
    int counts[2][26] = {};
    for (int side = 0; side < 2; side++) {
      if (std::fgets(line, static_cast<int>(sizeof line), stdin) == nullptr) return 0;
      for (const char* p = line; *p != '\0'; p++) {
        const unsigned char c = static_cast<unsigned char>(*p);
        if (std::isalpha(c) != 0) counts[side][std::tolower(c) - 'a']++;
      }
    }
    bool same = true;
    for (int i = 0; i < 26; i++) {
      if (counts[0][i] != counts[1][i]) same = false;
    }
    if (same) {
      std::printf("YES\n");
      continue;
    }
    bool forward = true;
    bool backward = true;
    for (int i = 0; i < 26; i++) {
      const int d = counts[1][i] - counts[0][i];
      if (d < 0) forward = false;
      if (d > 0) backward = false;
    }
    if (!forward && !backward) {
      std::printf("NO LUCK\n");
      continue;
    }
    int diff[26] = {};
    int odd = 0;
    int oddIndex = -1;
    for (int i = 0; i < 26; i++) {
      diff[i] = forward ? counts[1][i] - counts[0][i] : counts[0][i] - counts[1][i];
      if (diff[i] % 2 != 0) {
        odd++;
        oddIndex = i;
      }
    }
    if (odd > 1) {
      std::printf("NO LUCK\n");
      continue;
    }
    std::string half;
    for (int i = 0; i < 26; i++) {
      half.append(static_cast<std::size_t>(diff[i] / 2), static_cast<char>('a' + i));
    }
    std::string palindrome = half;
    if (oddIndex >= 0) palindrome.push_back(static_cast<char>('a' + oddIndex));
    palindrome.append(half.rbegin(), half.rend());
    std::printf("%s\n", palindrome.c_str());
  }
  return 0;
}
