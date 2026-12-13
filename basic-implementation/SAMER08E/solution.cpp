#include <cstdio>

static const int kMonthDays[12] = {31, 28, 31, 30, 31, 30,
                                  31, 31, 30, 31, 30, 31};
static long long gYearStart[202];

static bool isLeap(int year) {
  return (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
}

static void buildYearStarts() {
  gYearStart[0] = 0;
  for (int year = 1900; year <= 2100; year++) {
    gYearStart[year - 1900 + 1] =
        gYearStart[year - 1900] + (isLeap(year) ? 366 : 365);
  }
}

static long long daySerial(int day, int month, int year) {
  long long serial = gYearStart[year - 1900] + day - 1;
  for (int current = 1; current < month; current++) {
    serial += kMonthDays[current - 1];
    if (current == 2 && isLeap(year)) serial++;
  }
  return serial;
}

int main() {
  buildYearStarts();
  int measureCount;
  while (std::scanf("%d", &measureCount) == 1 && measureCount != 0) {
    int determined = 0;
    long long total = 0;
    int previousDay = 0;
    int previousMonth = 0;
    int previousYear = 0;
    long long previousConsumption = 0;
    for (int index = 0; index < measureCount; index++) {
      int day;
      int month;
      int year;
      long long consumption;
      if (std::scanf("%d %d %d %lld", &day, &month, &year, &consumption) != 4) {
        return 0;
      }
      if (index > 0 &&
          daySerial(day, month, year) -
                  daySerial(previousDay, previousMonth, previousYear) ==
              1) {
        determined++;
        total += consumption - previousConsumption;
      }
      previousDay = day;
      previousMonth = month;
      previousYear = year;
      previousConsumption = consumption;
    }
    std::printf("%d %lld\n", determined, total);
  }
  return 0;
}
