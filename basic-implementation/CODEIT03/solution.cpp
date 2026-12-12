#include <cstdio>

static const char *const DAY_NAMES[7] = {
    "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"
};

static int dayOfWeek(int year, int month, int day) {
    static const int MONTH_OFFSETS[12] = {0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4};
    if (month < 3) {
        --year;
    }
    return (year + year / 4 - year / 100 + year / 400 + MONTH_OFFSETS[month - 1] + day) % 7;
}

int main() {
    int cases = 0;
    if (std::scanf("%d", &cases) != 1) {
        return 1;
    }
    for (int index = 0; index < cases; ++index) {
        int day = 0;
        int month = 0;
        int year = 0;
        if (std::scanf("%d %d %d", &day, &month, &year) != 3) {
            return 1;
        }
        std::printf("%s\n", DAY_NAMES[dayOfWeek(year, month, day)]);
    }
    return 0;
}
