#include <cstdio>
#include <cstring>

int main() {
  char initial[505];
  char objective[505];
  while (std::scanf("%504s %504s", initial, objective) == 2) {
    if (initial[0] == '*' && initial[1] == 0) break;
    const int length = static_cast<int>(std::strlen(initial));
    int runs = 0;
    bool inside = false;
    for (int index = 0; index < length; index++) {
      const bool differs = initial[index] != objective[index];
      if (differs && !inside) runs++;
      inside = differs;
    }
    std::printf("%d\n", runs);
  }
  return 0;
}
