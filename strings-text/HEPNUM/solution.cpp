#include <cstdio>
#include <cstring>

namespace {

constexpr std::size_t kMaxDigits = 100000;

const char* skip_zeros(const char* text, std::size_t& length) {
    length = std::strlen(text);
    while (length > 1 && text[0] == '0') {
        ++text;
        --length;
    }
    return text;
}

char sign(const char* first, const char* second) {
    std::size_t first_length = 0;
    std::size_t second_length = 0;
    const char* left = skip_zeros(first, first_length);
    const char* right = skip_zeros(second, second_length);
    if (first_length != second_length) {
        return first_length < second_length ? '<' : '>';
    }
    const int order = std::memcmp(left, right, first_length);
    if (order < 0) {
        return '<';
    }
    if (order > 0) {
        return '>';
    }
    return '=';
}

}

int main() {
    char first[kMaxDigits + 1];
    char second[kMaxDigits + 1];
    while (std::scanf("%100000s %100000s", first, second) == 2) {
        if (std::strcmp(first, "*") == 0 && std::strcmp(second, "*") == 0) {
            break;
        }
        std::putchar(sign(first, second));
        std::putchar('\n');
    }
    return 0;
}
