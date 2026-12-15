#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

int main() {
    char key[16];
    char plain[512];
    while (std::scanf("%15s", key) == 1) {
        if (std::scanf("%511s", plain) != 1) {
            break;
        }
        int columnCount = static_cast<int>(std::strlen(key));
        int length = static_cast<int>(std::strlen(plain));
        std::vector<std::string> columns(static_cast<std::size_t>(columnCount));
        int position = 0;
        int rowStart = 0;
        while (position < length) {
            for (int column = 0; column < columnCount && position < length; ++column) {
                int take = ((column + rowStart) % 2 == 0) ? 2 : 1;
                if (take > length - position) {
                    take = length - position;
                }
                columns[static_cast<std::size_t>(column)].append(plain + position, static_cast<std::size_t>(take));
                position += take;
            }
            if (columnCount % 2 == 1) {
                rowStart = 1 - rowStart;
            }
        }
        for (int digit = 1; digit <= columnCount; ++digit) {
            for (int column = 0; column < columnCount; ++column) {
                if (key[column] - '0' == digit) {
                    std::fputs(columns[static_cast<std::size_t>(column)].c_str(), stdout);
                    break;
                }
            }
        }
        std::fputc('\n', stdout);
    }
    return 0;
}
