#include <cstdio>
#include <string>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int x;
    if (std::scanf("%d", &x) != 1) return 0;
    long long eight[201];
    long long six[201];
    long long power[201];
    eight[0] = 0;
    six[0] = 0;
    power[0] = 1 % x;
    for (int index = 1; index <= 200; index++) {
      eight[index] = (eight[index - 1] * 10 + 8) % x;
      six[index] = (six[index - 1] * 10 + 6) % x;
      power[index] = (power[index - 1] * 10) % x;
    }
    bool found = false;
    for (int length = 1; length <= 200 && !found; length++) {
      for (int eights = 0; eights <= length; eights++) {
        int sixes = length - eights;
        if ((eight[eights] * power[sixes] + six[sixes]) % x == 0) {
          std::string answer(eights, '8');
          answer.append(sixes, '6');
          std::printf("%s\n", answer.c_str());
          found = true;
          break;
        }
      }
    }
    if (!found) std::printf("-1\n");
  }
  return 0;
}
