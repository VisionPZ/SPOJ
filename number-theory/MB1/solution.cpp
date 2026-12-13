#include <cstdio>
#include <vector>

using namespace std;

static const int PP_LIMIT = 113;

static bool isPrime(long long value, const vector<int> &small)
{
    if (value < 2) {
        return false;
    }
    for (int prime : small) {
        long long square = 1LL * prime * prime;
        if (square > value) {
            return true;
        }
        if (value % prime == 0) {
            return value == prime;
        }
    }
    return true;
}

int main()
{
    vector<char> composite(100001, 0);
    vector<int> small;
    for (int value = 2; value <= 100000; ++value) {
        if (!composite[value]) {
            small.push_back(value);
            for (long long multiple = 1LL * value * value; multiple <= 100000; multiple += value) {
                composite[(size_t)multiple] = 1;
            }
        }
    }

    vector<long long> pp;
    pp.push_back(2);
    pp.push_back(3);
    pp.push_back(5);
    pp.push_back(7);
    pp.push_back(11);
    for (int length = 3; (int)pp.size() < PP_LIMIT; length += 2) {
        int half = (length + 1) / 2;
        long long low = 1;
        for (int digit = 1; digit < half; ++digit) {
            low *= 10;
        }
        long long high = low * 10;
        for (long long head = low; head < high && (int)pp.size() < PP_LIMIT; ++head) {
            long long value = head;
            long long rest = head / 10;
            while (rest > 0) {
                value = value * 10 + rest % 10;
                rest /= 10;
            }
            if (isPrime(value, small)) {
                pp.push_back(value);
            }
        }
    }

    vector<int> mValues;
    int maxM = 0;
    for (long long value : pp) {
        int product = 1;
        for (long long rest = value; rest > 0; rest /= 10) {
            int digit = (int)(rest % 10);
            if (digit != 0) {
                product *= digit;
            }
        }
        mValues.push_back(product);
        if (product > maxM) {
            maxM = product;
        }
    }

    int limit = 100;
    vector<int> primes;
    while ((int)primes.size() < maxM) {
        limit *= 2;
        vector<char> composite2(limit + 1, 0);
        primes.clear();
        for (int value = 2; value <= limit; ++value) {
            if (!composite2[value]) {
                primes.push_back(value);
                for (long long multiple = 1LL * value * value; multiple <= limit; multiple += value) {
                    composite2[(size_t)multiple] = 1;
                }
            }
        }
    }

    int cases = 0;
    if (scanf("%d", &cases) != 1) {
        return 0;
    }
    for (int index = 0; index < cases; ++index) {
        int n = 0;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        printf("%lld %d\n", pp[n - 1], primes[mValues[n - 1] - 1]);
    }
    return 0;
}
