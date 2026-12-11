#include <cstdio>

int main() {
    int datasets;
    if (scanf("%d", &datasets) != 1) {
        return 0;
    }
    while (datasets-- > 0) {
        int number;
        char tosses[64];
        if (scanf("%d", &number) != 1) {
            return 0;
        }
        if (scanf("%63s", tosses) != 1) {
            return 0;
        }
        int counts[8] = {0, 0, 0, 0, 0, 0, 0, 0};
        for (int i = 0; tosses[i] != '\0' && tosses[i + 1] != '\0' && tosses[i + 2] != '\0';
             ++i) {
            int index = 0;
            if (tosses[i] == 'H') {
                index += 4;
            }
            if (tosses[i + 1] == 'H') {
                index += 2;
            }
            if (tosses[i + 2] == 'H') {
                index += 1;
            }
            ++counts[index];
        }
        printf("%d", number);
        for (int count : counts) {
            printf(" %d", count);
        }
        printf("\n");
    }
    return 0;
}
