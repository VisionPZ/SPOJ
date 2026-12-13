#include <cstdio>

int main() {
    static char inputBuffer[1 << 20];
    std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof(inputBuffer));
    int cases = 0;
    if (std::scanf("%d", &cases) != 1) {
        return 0;
    }
    static char digits[1000005];
    for (int index = 0; index < cases; ++index) {
        if (std::scanf("%1000004s", digits) != 1) {
            return 0;
        }
        int rest252 = 0;
        int rest525 = 0;
        for (const char *cursor = digits; *cursor != '\0'; ++cursor) {
            const int digit = *cursor - '0';
            rest252 = (rest252 * 10 + digit) % 252;
            rest525 = (rest525 * 10 + digit) % 525;
        }
        std::printf("%s %s\n", rest252 == 0 ? "Yes" : "No", rest525 == 0 ? "Yes" : "No");
    }
    return 0;
}
