#include <cstdio>
#include <vector>

namespace {

const int maxDealers = 5005;
const int inputBlockBytes = 1 << 16;
const int outputBlockBytes = 1 << 18;

char inputBlock[inputBlockBytes];
int inputFilled = 0;
int inputCursor = 0;

int nextByte() {
    if (inputCursor == inputFilled) {
        inputFilled = static_cast<int>(std::fread(inputBlock, 1, inputBlockBytes, stdin));
        inputCursor = 0;
        if (inputFilled <= 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBlock[inputCursor++]);
}

bool nextInteger(int &value) {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return false;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    int result = 0;
    while (current >= '0' && current <= '9') {
        result = result * 10 + (current - '0');
        current = nextByte();
    }
    value = sign * result;
    return true;
}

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

void writeInteger(int value) {
    if (value < 0) {
        writeByte('-');
        value = -value;
    }
    if (value == 0) {
        writeByte('0');
        return;
    }
    char digits[16];
    int digitCount = 0;
    while (value > 0) {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    }
    while (digitCount > 0) {
        writeByte(digits[--digitCount]);
    }
}

int dealerCount;
int requiredOwner[maxDealers];
bool visited[maxDealers];
std::vector<int> cycles[2];
std::vector<std::pair<int, int> > exchanges[2];

void addExchange(int day, int firstDealer, int secondDealer) {
    exchanges[day].push_back(std::make_pair(firstDealer, secondDealer));
}

void buildFirstDay(const std::vector<int> &cycle) {
    addExchange(0, cycle[0], cycle[1]);
    int left = 2;
    int right = static_cast<int>(cycle.size()) - 1;
    while (left < right) {
        addExchange(0, cycle[left], cycle[right]);
        ++left;
        --right;
    }
}

void buildSecondDay(const std::vector<int> &cycle) {
    int left = 1;
    int right = static_cast<int>(cycle.size()) - 1;
    while (left < right) {
        addExchange(1, cycle[left], cycle[right]);
        ++left;
        --right;
    }
}

void writeDay(int day) {
    writeInteger(static_cast<int>(exchanges[day].size()));
    for (size_t index = 0; index < exchanges[day].size(); ++index) {
        writeByte(' ');
        writeInteger(exchanges[day][index].first + 1);
        writeByte('-');
        writeInteger(exchanges[day][index].second + 1);
    }
    writeByte('\n');
}

}

int main() {
    if (!nextInteger(dealerCount)) {
        return 0;
    }
    for (int dealer = 0; dealer < dealerCount; ++dealer) {
        int owner = 0;
        nextInteger(owner);
        requiredOwner[dealer] = owner - 1;
    }
    int maximumCycleLength = 1;
    for (int dealer = 0; dealer < dealerCount; ++dealer) {
        if (visited[dealer]) {
            continue;
        }
        std::vector<int> cycle;
        int current = dealer;
        while (!visited[current]) {
            visited[current] = true;
            cycle.push_back(current);
            current = requiredOwner[current];
        }
        if (static_cast<int>(cycle.size()) > maximumCycleLength) {
            maximumCycleLength = static_cast<int>(cycle.size());
        }
        if (cycle.size() > 1) {
            if (static_cast<int>(cycle.size()) == 2) {
                addExchange(0, cycle[0], cycle[1]);
            } else {
                buildFirstDay(cycle);
                buildSecondDay(cycle);
            }
        }
    }
    if (maximumCycleLength == 1) {
        writeInteger(0);
        writeByte('\n');
    } else if (maximumCycleLength == 2) {
        writeInteger(1);
        writeByte('\n');
        writeDay(0);
    } else {
        writeInteger(2);
        writeByte('\n');
        writeDay(0);
        writeDay(1);
    }
    flushOutput();
    return 0;
}
