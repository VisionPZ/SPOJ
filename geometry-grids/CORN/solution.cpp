#include <cmath>
#include <cstdio>
#include <cstdlib>

int main() {
    int t;
    if (scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        double value[3] = {0.0, 0.0, 0.0};
        for (int k = 0; k < 3; ++k) {
            char buffer[64];
            int length = 0;
            int c;
            while ((c = getchar()) != EOF &&
                   (c == ' ' || c == '\n' || c == '\r' || c == '\t' || c == 'e' || c == 'E')) {
            }
            while (c != EOF && c != ' ' && c != '\n' && c != '\r' && c != '\t' && c != 'e' && c != 'E') {
                if (length < 63) {
                    buffer[length] = (char)c;
                    ++length;
                }
                c = getchar();
            }
            buffer[length] = '\0';
            value[k] = atof(buffer);
        }
        double lateral = 3.1415 * value[0] * sqrt(value[0] * value[0] + value[2] * value[2]);
        printf("%d\n", (int)ceil(lateral * value[1]));
    }
    return 0;
}
