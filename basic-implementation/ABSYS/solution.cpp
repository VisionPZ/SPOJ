#include <cstdio>
#include <cstring>

static bool isMissing(const char *token) {
  return std::strstr(token, "machula") != nullptr;
}

static long long valueOf(const char *token) {
  long long value = 0;
  std::sscanf(token, "%lld", &value);
  return value;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char line[512];
  while (caseCount--) {
    while (true) {
      if (!std::fgets(line, sizeof(line), stdin)) return 0;
      bool blank = true;
      for (int position = 0; line[position]; position++) {
        const char current = line[position];
        if (current != ' ' && current != '\t' && current != '\n' && current != '\r') {
          blank = false;
          break;
        }
      }
      if (!blank) break;
    }
    char first[128], plus[8], second[128], equals[8], result[128];
    if (std::sscanf(line, "%127s %7s %127s %7s %127s",
                    first, plus, second, equals, result) != 5) return 0;
    const bool missingFirst = isMissing(first);
    const bool missingSecond = isMissing(second);
    const bool missingResult = isMissing(result);
    long long firstValue = missingFirst ? 0 : valueOf(first);
    long long secondValue = missingSecond ? 0 : valueOf(second);
    long long resultValue = missingResult ? 0 : valueOf(result);
    if (missingResult) {
      resultValue = firstValue + secondValue;
    } else if (missingFirst) {
      firstValue = resultValue - secondValue;
    } else {
      secondValue = resultValue - firstValue;
    }
    std::printf("%lld + %lld = %lld\n", firstValue, secondValue, resultValue);
  }
  return 0;
}
