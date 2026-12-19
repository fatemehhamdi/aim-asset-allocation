# AIM Asset Allocation Research

An ongoing AIM research project on how reinforcement learning can inform decisions across asset classes.

## Research roadmap

1. **Project introduction.** Share the research question, planned data, and proposed approach with AIM. See the [Task 1 introduction](docs/01-project-introduction.md).
2. **Research design and dataset (Task 2).** Choose the primary output, then define the market universe, decision frequency, and return horizon. Check historical coverage, currency, and whether the price series account for distributions. Publish a data dictionary and a small sample with documented sources.
3. **Backtest and benchmarks.** Define when information becomes available, when trades are simulated, and how trading costs are applied. Build a benchmark suited to the output, such as a momentum ranking or an equal-weight portfolio. Reserve a chronological test period before fitting models.
4. **Reinforcement learning.** Define the observation, action, and reward. Choose an algorithm once the action space is clear, and run it through the same backtest as the benchmark.
5. **Evaluation.** Compare performance on the held-out period. For market selection or ranking, measure how well the outputs identify the strongest subsequent returns. For portfolio weights, report net return, drawdown, and turnover.

The next decision is whether the model should select one market, rank markets, or assign portfolio weights.
