
# Mathematical Foundations

## Wealth Evolution

Let:

W_t = wealth at year t  
r_t = portfolio return at year t  
C_t = contribution at year t

The wealth update equation is:

$$ W_{t+1} = W_t (1 + r_t) + C_t $$

---

## Deterministic CAGR Model

Returns are constant.

r_t = r

Then:

$$ W_t = W_0 (1+r)^t + sum(C_i (1+r)^{t-i}) $$

---

## Stochastic Return Model

Returns follow a normal distribution.

$$ r_t = N(mu, sigma^2) $$

Where:

mu = expected return  
sigma = volatility

---

## Markov Regime Switching

Market state S_t follows a Markov chain.

$$ P(S_{t+1}=j | S_t=i) = P_ij $$

Transition matrix example:

| From \ To | Bull | Normal | Crisis |
|------------|------|--------|--------|
| Bull       | 0.8  | 0.15   | 0.05   |
| Normal     | 0.2  | 0.6    | 0.2    |
| Crisis     | 0.3  | 0.5    | 0.2    |

Returns depend on state:

$$ r_t | S_t ~ N(mu_{S_t}, sigma_{S_t}) $$

---

## Semi‑Markov Model

Unlike Markov models, state duration matters.

Each state has a duration distribution:

$$ D_s ~ Distribution(parameters) $$

Example:

Bull duration ~ Geometric(p=0.1)

A state remains active for D_s periods before transitioning.

---

## Monte Carlo Simulation

The system performs N simulation runs.

For each run:

1. Generate yearly returns
2. Update wealth trajectory
3. Record final balance

The distribution of final wealth is analyzed.

---

## Risk Metrics

Typical statistics include:

Mean final wealth

$$ E[W_T] $$

Probability of shortfall:

$$ P(W_T < target) $$

Percentile outcomes:

`P10, P50, P90`
