#include <cstdio>
#include <cstring>

static const char *ALLOWED = "BDEFGHJKLNOQRSTUVWXYZ";

static int allowedRank(char c) {
  const char *position = std::strchr(ALLOWED, c);
  return position == nullptr ? -1 : static_cast<int>(position - ALLOWED);
}

static bool isDigit(char c) { return c >= '0' && c <= '9'; }

static long long oldIndex(const char *plate) {
  long long value = 0;
  for (int i = 0; i < 3; i++) value = value * 26 + (plate[i] - 'A');
  long long digits = 0;
  for (int i = 3; i < 7; i++) digits = digits * 10 + (plate[i] - '0');
  return value * 10000 + digits;
}

static long long newIndex(const char *plate) {
  long long value = 0;
  for (int i = 0; i < 5; i++) value = value * 21 + allowedRank(plate[i]);
  long long digits = (plate[5] - '0') * 10 + (plate[6] - '0');
  return 175760000LL + value * 100 + digits;
}

static bool isLegal(const char *plate) {
  for (int i = 0; i < 3; i++) {
    if (plate[i] < 'A' || plate[i] > 'Z') return false;
  }
  bool digitsOnly = true;
  for (int i = 3; i < 7; i++) {
    if (!isDigit(plate[i])) digitsOnly = false;
  }
  if (digitsOnly) return true;
  for (int i = 0; i < 5; i++) {
    if (allowedRank(plate[i]) < 0) return false;
  }
  return isDigit(plate[5]) && isDigit(plate[6]);
}

static long long plateIndex(const char *plate) {
  if (isDigit(plate[3])) return oldIndex(plate);
  return newIndex(plate);
}

int main() {
  char martin[16];
  char isa[16];
  long long confidence;
  while (std::scanf("%15s %15s %lld", martin, isa, &confidence) == 3) {
    if (martin[0] == '*') break;
    if (!isLegal(isa)) {
      std::printf("N\n");
      continue;
    }
    long long difference = plateIndex(isa) - plateIndex(martin);
    std::printf("%s\n", difference > 0 && difference <= confidence ? "Y" : "N");
  }
  return 0;
}
