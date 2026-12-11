#include <cstdio>
#include <cstring>

const char *CODES[10] = {"063", "010", "093", "079", "106",
                         "103", "119", "011", "127", "107"};

int code_to_digit(const char *group) {
    for (int digit = 0; digit < 10; ++digit) {
        if (std::strncmp(group, CODES[digit], 3) == 0) {
            return digit;
        }
    }
    return 0;
}

long long decode(const char *text) {
    long long value = 0;
    for (std::size_t i = 0; text[i] != '\0'; i += 3) {
        value = value * 10 + code_to_digit(text + i);
    }
    return value;
}

void print_encoded(long long value) {
    char digits[32];
    std::snprintf(digits, sizeof(digits), "%lld", value);
    for (std::size_t i = 0; digits[i] != '\0'; ++i) {
        std::printf("%s", CODES[digits[i] - '0']);
    }
}

int main() {
    char line[256];
    while (std::scanf("%255s", line) == 1) {
        if (std::strcmp(line, "BYE") == 0) {
            break;
        }
        char *plus = std::strchr(line, '+');
        if (plus == nullptr) {
            continue;
        }
        *plus = '\0';
        char *second = plus + 1;
        char *equals = std::strchr(second, '=');
        if (equals != nullptr) {
            *equals = '\0';
        }
        const long long total = decode(line) + decode(second);
        std::printf("%s+%s=", line, second);
        print_encoded(total);
        std::printf("\n");
    }
    return 0;
}
