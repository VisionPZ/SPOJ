#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <string>

static const std::size_t ioBufferBytes = 1u << 18;
static char inputBuffer[ioBufferBytes];
static std::size_t inputPos = 0;
static std::size_t inputEnd = 0;
static char outputBuffer[ioBufferBytes];
static std::size_t outputPos = 0;

static int readByte() {
    if (inputPos >= inputEnd) {
        inputEnd = std::fread(inputBuffer, 1, ioBufferBytes, stdin);
        inputPos = 0;
        if (inputEnd == 0) {
            return EOF;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}

static void flushOutput() {
    if (outputPos > 0) {
        std::fwrite(outputBuffer, 1, outputPos, stdout);
        outputPos = 0;
    }
}

static void appendChar(char ch) {
    if (outputPos >= ioBufferBytes) {
        flushOutput();
    }
    outputBuffer[outputPos++] = ch;
}

static void appendBytes(const char* data, std::size_t byteCount) {
    std::size_t offset = 0;
    while (offset < byteCount) {
        if (outputPos >= ioBufferBytes) {
            flushOutput();
        }
        std::size_t room = ioBufferBytes - outputPos;
        std::size_t chunk = byteCount - offset;
        if (chunk > room) {
            chunk = room;
        }
        for (std::size_t copyIdx = 0; copyIdx < chunk; ++copyIdx) {
            outputBuffer[outputPos + copyIdx] = data[offset + copyIdx];
        }
        outputPos += chunk;
        offset += chunk;
    }
}

static long readTestCount() {
    int currentByte = readByte();
    while (currentByte != EOF && (currentByte < '0' || currentByte > '9')) {
        currentByte = readByte();
    }
    long testCount = 0;
    while (currentByte != EOF && currentByte >= '0' && currentByte <= '9') {
        testCount = testCount * 10 + (currentByte - '0');
        currentByte = readByte();
    }
    while (currentByte != EOF && currentByte != '\n') {
        currentByte = readByte();
    }
    return testCount;
}

static bool hasContent(const std::string& line) {
    for (std::size_t scanIdx = 0; scanIdx < line.size(); ++scanIdx) {
        char ch = line[scanIdx];
        if (ch != ' ' && ch != '\t' && ch != '\r') {
            return true;
        }
    }
    return false;
}

static bool readNextStatement(std::string& statement) {
    statement.clear();
    while (true) {
        int currentByte = readByte();
        if (currentByte == EOF) {
            return hasContent(statement);
        }
        if (currentByte == '\n') {
            if (hasContent(statement)) {
                return true;
            }
            statement.clear();
            continue;
        }
        if (currentByte != '\r') {
            statement.push_back(static_cast<char>(currentByte));
        }
    }
}

static void advanceToArgValue(const std::string& line, std::size_t& argPos) {
    while (argPos < line.size()) {
        char ch = line[argPos];
        if (ch == ',' || ch == ' ' || ch == '\t') {
            ++argPos;
        } else {
            break;
        }
    }
}

static void appendEscapedChar(char escaped) {
    if (escaped == 'n') {
        appendChar('\n');
    } else if (escaped == 't') {
        appendChar('\t');
    } else if (escaped == 'r') {
        appendChar('\r');
    } else if (escaped == '0') {
        appendChar('\0');
    } else {
        appendChar(escaped);
    }
}

static void appendFormattedInt(const std::string& line, std::size_t& argPos) {
    advanceToArgValue(line, argPos);
    bool isNegative = false;
    if (argPos < line.size() && line[argPos] == '-') {
        isNegative = true;
        ++argPos;
    } else if (argPos < line.size() && line[argPos] == '+') {
        ++argPos;
    }
    std::size_t digitsStart = argPos;
    while (argPos < line.size() && line[argPos] >= '0' && line[argPos] <= '9') {
        ++argPos;
    }
    std::size_t digitsEnd = argPos;
    std::size_t firstNonZero = digitsStart;
    while (firstNonZero < digitsEnd && line[firstNonZero] == '0') {
        ++firstNonZero;
    }
    if (firstNonZero == digitsEnd) {
        appendChar('0');
    } else {
        if (isNegative) {
            appendChar('-');
        }
        appendBytes(line.data() + firstNonZero, digitsEnd - firstNonZero);
    }
}

static void appendFormattedFloat(const std::string& line, std::size_t& argPos, std::string& floatToken) {
    advanceToArgValue(line, argPos);
    floatToken.clear();
    while (argPos < line.size()) {
        char ch = line[argPos];
        if (ch == ',' || ch == ')' || ch == ';' || ch == ' ' || ch == '\t' || ch == '\r') {
            break;
        }
        floatToken.push_back(ch);
        ++argPos;
    }
    double floatValue = std::strtod(floatToken.c_str(), 0);
    char numberBuffer[512];
    int written = std::sprintf(numberBuffer, "%.6f", floatValue);
    if (written > 0) {
        appendBytes(numberBuffer, static_cast<std::size_t>(written));
    }
}

static void appendFormattedChar(const std::string& line, std::size_t& argPos) {
    advanceToArgValue(line, argPos);
    if (argPos < line.size() && line[argPos] == '\'') {
        ++argPos;
    }
    if (argPos < line.size()) {
        if (line[argPos] == '\\' && argPos + 1 < line.size()) {
            ++argPos;
            appendEscapedChar(line[argPos]);
            ++argPos;
        } else {
            appendChar(line[argPos]);
            ++argPos;
        }
    }
    while (argPos < line.size() && line[argPos] != '\'' && line[argPos] != ',') {
        ++argPos;
    }
    if (argPos < line.size() && line[argPos] == '\'') {
        ++argPos;
    }
}

static void appendFormattedString(const std::string& line, std::size_t& argPos) {
    advanceToArgValue(line, argPos);
    if (argPos < line.size() && line[argPos] == '"') {
        ++argPos;
    }
    while (argPos < line.size() && line[argPos] != '"') {
        if (line[argPos] == '\\' && argPos + 1 < line.size()) {
            ++argPos;
            appendEscapedChar(line[argPos]);
        } else {
            appendChar(line[argPos]);
        }
        ++argPos;
    }
    if (argPos < line.size() && line[argPos] == '"') {
        ++argPos;
    }
}

static void processStatement(const std::string& line, std::string& floatToken) {
    std::size_t formatStart = line.find('"');
    if (formatStart == std::string::npos) {
        return;
    }
    std::size_t formatEnd = line.find('"', formatStart + 1);
    if (formatEnd == std::string::npos) {
        return;
    }
    std::size_t argPos = formatEnd + 1;
    for (std::size_t formatPos = formatStart + 1; formatPos < formatEnd; ++formatPos) {
        char ch = line[formatPos];
        if (ch != '%') {
            appendChar(ch);
            continue;
        }
        if (formatPos + 1 >= formatEnd) {
            break;
        }
        char specifier = line[++formatPos];
        if (specifier == 'd') {
            appendFormattedInt(line, argPos);
        } else if (specifier == 'c') {
            appendFormattedChar(line, argPos);
        } else if (specifier == 'f') {
            appendFormattedFloat(line, argPos, floatToken);
        } else if (specifier == 's') {
            appendFormattedString(line, argPos);
        } else if (specifier == '%') {
            appendChar('%');
        }
    }
    appendChar('\n');
}

int main() {
    long testCount = readTestCount();
    std::string statement;
    std::string floatToken;
    statement.reserve(512);
    floatToken.reserve(64);
    for (long caseIdx = 0; caseIdx < testCount; ++caseIdx) {
        if (!readNextStatement(statement)) {
            break;
        }
        processStatement(statement, floatToken);
    }
    flushOutput();
    return 0;
}
