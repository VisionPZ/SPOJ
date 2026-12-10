#include <cstdio>
#include <string>
#include <vector>

namespace {

typedef unsigned __int128 Wide;

const int outputBlockBytes = 1 << 16;

char outputBlock[outputBlockBytes];
int outputFilled = 0;

void flushOutput() {
    if (outputFilled > 0) {
        std::fwrite(outputBlock, 1, outputFilled, stdout);
        outputFilled = 0;
    }
}

void writeByte(char value) {
    if (outputFilled == outputBlockBytes) {
        flushOutput();
    }
    outputBlock[outputFilled++] = value;
}

void writeWide(Wide value) {
    if (value == 0) {
        writeByte('0');
        return;
    }
    char digits[48];
    int digitCount = 0;
    while (value > 0) {
        digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
        value /= 10;
    }
    while (digitCount > 0) {
        writeByte(digits[--digitCount]);
    }
}

Wide greatestCommonDivisor(Wide leftValue, Wide rightValue) {
    while (rightValue != 0) {
        Wide remainder = leftValue % rightValue;
        leftValue = rightValue;
        rightValue = remainder;
    }
    return leftValue;
}

struct Fraction {
    Wide numerator;
    Wide denominator;
};

int rowCount;
int columnCount;
std::vector<std::string> diagramRows;

Wide digitsInRow(const std::string &row) {
    Wide value = 0;
    for (size_t index = 0; index < row.size(); ++index) {
        char character = row[index];
        if (character >= '0' && character <= '9') {
            value = value * 10 + static_cast<Wide>(character - '0');
        }
    }
    return value;
}

Wide integerBeforePlus(const std::string &row) {
    Wide value = 0;
    for (size_t index = 0; index < row.size() && row[index] != '+'; ++index) {
        char character = row[index];
        if (character >= '0' && character <= '9') {
            value = value * 10 + static_cast<Wide>(character - '0');
        }
    }
    return value;
}

bool rowHasPlus(int row) {
    return diagramRows[row].find('+') != std::string::npos;
}

Fraction parseExpression(int row) {
    if (row + 1 >= rowCount || !rowHasPlus(row + 1)) {
        Fraction terminal;
        terminal.numerator = digitsInRow(diagramRows[row]);
        terminal.denominator = 1;
        return terminal;
    }
    Wide integerPart = integerBeforePlus(diagramRows[row + 1]);
    Wide numeratorPart = digitsInRow(diagramRows[row]);
    Fraction child = parseExpression(row + 2);
    Fraction result;
    result.numerator = integerPart * child.numerator + numeratorPart * child.denominator;
    result.denominator = child.numerator;
    Wide divisor = greatestCommonDivisor(result.numerator, result.denominator);
    result.numerator /= divisor;
    result.denominator /= divisor;
    return result;
}

}

int main() {
    char lineBuffer[4096];
    while (std::fgets(lineBuffer, sizeof(lineBuffer), stdin) != NULL) {
        std::string header(lineBuffer);
        while (!header.empty() && (header.back() == '\n' || header.back() == '\r' || header.back() == ' ')) {
            header.pop_back();
        }
        if (header.empty()) {
            continue;
        }
        int parsedRows = 0;
        int parsedColumns = 0;
        if (std::sscanf(header.c_str(), "%d %d", &parsedRows, &parsedColumns) != 2) {
            continue;
        }
        if (parsedRows == 0 && parsedColumns == 0) {
            break;
        }
        rowCount = parsedRows;
        columnCount = parsedColumns;
        diagramRows.assign(rowCount, std::string());
        for (int row = 0; row < rowCount; ++row) {
            if (std::fgets(lineBuffer, sizeof(lineBuffer), stdin) == NULL) {
                break;
            }
            std::string line(lineBuffer);
            while (!line.empty() && (line.back() == '\n' || line.back() == '\r')) {
                line.pop_back();
            }
            if (static_cast<int>(line.size()) < columnCount) {
                line.append(columnCount - line.size(), '.');
            }
            diagramRows[row] = line;
        }
        Fraction answer = parseExpression(0);
        writeWide(answer.numerator);
        writeByte(' ');
        writeWide(answer.denominator);
        writeByte('\n');
    }
    flushOutput();
    return 0;
}
