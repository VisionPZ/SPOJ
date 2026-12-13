#include <cstdio>

int main() {
  long long dollars;
  long long cents;
  long long wholeRate;
  long long fractionRate;
  int compounds;
  int caseNumber = 0;
  while (std::scanf("%lld.%lld %lld.%lld %d", &dollars, &cents, &wholeRate,
                    &fractionRate, &compounds) == 5) {
    if (dollars == 0 && cents == 0 && wholeRate == 0 && fractionRate == 0 &&
        compounds == 0) {
      break;
    }
    caseNumber++;
    long long amount = dollars * 100 + cents;
    long long rate = wholeRate * 100 + fractionRate;
    for (int period = 0; period < compounds; period++) {
      amount += amount * rate / (10000LL * compounds);
    }
    std::printf("Case %d. $%lld.%02lld at %lld.%02lld%% APR compounded %d "
                "times yields $%lld.%02lld\n",
                caseNumber, dollars, cents, wholeRate, fractionRate, compounds,
                amount / 100, amount % 100);
  }
  return 0;
}
