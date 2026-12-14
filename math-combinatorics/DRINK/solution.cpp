#include <cmath>
#include <cstdio>

int main() {
  const double cw = 4.19;
  const double ci = 2.09;
  const double em = 335.0;
  double mw = 0.0;
  double mi = 0.0;
  double tw = 0.0;
  double ti = 0.0;
  while (std::scanf("%lf %lf %lf %lf", &mw, &mi, &tw, &ti) == 4) {
    if (mw == 0.0 && mi == 0.0 && tw == 0.0 && ti == 0.0) {
      break;
    }
    const double total = mw + mi;
    const double energy = mw * cw * tw + mi * (ci * ti - em);
    double ice = 0.0;
    double water = 0.0;
    double temp = 0.0;
    if (energy >= 0.0) {
      ice = 0.0;
      water = total;
      temp = energy / (total * cw);
    } else if (energy >= -total * em) {
      ice = -energy / em;
      water = total - ice;
      temp = 0.0;
    } else {
      ice = total;
      water = 0.0;
      temp = (energy + total * em) / (total * ci);
    }
    if (ice < 0.0) {
      ice = 0.0;
    }
    if (water < 0.0) {
      water = 0.0;
    }
    if (std::fabs(temp) < 1e-9) {
      temp = 0.0;
    }
    std::printf("%.1f g of ice and %.1f g of water at %.1f C\n", ice, water, temp);
  }
  return 0;
}
