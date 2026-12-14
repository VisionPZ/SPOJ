#include <cstdio>
#include <cstring>

namespace {

bool nearPalindrome(const char* word, int length) {
  int mismatches = 0;
  for (int left = 0, right = length - 1; left < right; left++, right--) {
    if (word[left] != word[right]) mismatches++;
  }
  return length % 2 == 1 ? mismatches <= 1 : mismatches == 1;
}

}

int main() {
  char word[128];
  while (std::scanf("%127s", word) == 1) {
    if (std::strcmp(word, "*END*") == 0) break;
    int length = static_cast<int>(std::strlen(word));
    bool doubled = false;
    for (int split = 1; split < length && !doubled; split++) {
      doubled = nearPalindrome(word, split) &&
                nearPalindrome(word + split, length - split);
    }
    std::printf("%s is%s a double near palindrome.\n", word, doubled ? "" : " not");
  }
  return 0;
}
