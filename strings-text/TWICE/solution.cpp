#include <cstdio>
#include <cstring>

namespace {
constexpr int MAXN = 200005;
char text[MAXN + 1];
int sa[MAXN];
int rankCur[MAXN];
int rankNext[MAXN];
int second[MAXN];
int bucket[MAXN];
}

int main() {
  int length;
  if (std::scanf("%d", &length) != 1) return 0;
  if (std::scanf("%200000s", text) != 1) {
    std::printf("0\n");
    return 0;
  }
  int n = static_cast<int>(std::strlen(text));
  if (length <= 0 || n <= 0) {
    std::printf("0\n");
    return 0;
  }
  int classes = 1;
  {
    const int alphabet = 256;
    for (int i = 0; i < alphabet; i++) bucket[i] = 0;
    for (int i = 0; i < n; i++) bucket[static_cast<unsigned char>(text[i])]++;
    for (int i = 1; i < alphabet; i++) bucket[i] += bucket[i - 1];
    for (int i = n - 1; i >= 0; i--) {
      sa[--bucket[static_cast<unsigned char>(text[i])]] = i;
    }
    rankCur[sa[0]] = 0;
    for (int i = 1; i < n; i++) {
      if (text[sa[i]] != text[sa[i - 1]]) classes++;
      rankCur[sa[i]] = classes - 1;
    }
  }
  for (int h = 1; h < n; h <<= 1) {
    int p = 0;
    for (int i = n - h; i < n; i++) second[p++] = i;
    for (int i = 0; i < n; i++) {
      if (sa[i] >= h) second[p++] = sa[i] - h;
    }
    for (int i = 0; i < classes; i++) bucket[i] = 0;
    for (int i = 0; i < n; i++) bucket[rankCur[second[i]]]++;
    for (int i = 1; i < classes; i++) bucket[i] += bucket[i - 1];
    for (int i = n - 1; i >= 0; i--) {
      const int value = second[i];
      sa[--bucket[rankCur[value]]] = value;
    }
    rankNext[sa[0]] = 0;
    int newClasses = 1;
    for (int i = 1; i < n; i++) {
      const int a = sa[i];
      const int b = sa[i - 1];
      const int aSecond = a + h < n ? rankCur[a + h] : -1;
      const int bSecond = b + h < n ? rankCur[b + h] : -1;
      if (rankCur[a] != rankCur[b] || aSecond != bSecond) newClasses++;
      rankNext[a] = newClasses - 1;
    }
    for (int i = 0; i < n; i++) rankCur[i] = rankNext[i];
    classes = newClasses;
    if (classes == n) break;
  }
  int answer = 0;
  int common = 0;
  for (int i = 0; i < n; i++) {
    const int position = rankCur[i];
    if (position == 0) {
      common = 0;
      continue;
    }
    const int j = sa[position - 1];
    while (i + common < n && j + common < n &&
           text[i + common] == text[j + common]) {
      common++;
    }
    if (common > answer) answer = common;
    if (common > 0) common--;
  }
  std::printf("%d\n", answer);
  return 0;
}
