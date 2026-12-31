# Direct Indexing: Build Your Account Only as Far as the Evidence Goes — code of the Python Code Edition, Volume 13

Author: Jason Lee. Experiment scripts and their output, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  Who Picks the Stocks in My Account, and Who Holds Them | 3 |
| `ch02/` | Chapter 2  Three Ways to Mimic an Index | 3 |
| `ch03/` | Chapter 3  Three Branches of Customization: Factors, ESG and Choosing a Manager | 3 |
| `ch04/` | Chapter 4  Cumulative Performance and Risk-Adjusted Performance | 3 |
| `ch05/` | Chapter 5  How Far It Fell and How Closely It Followed | 2 |
| `ch06/` | Chapter 6  Criteria Set Before the Results: Outperformance, Indistinguishable and Underperformance at the Same Size | 3 |
| `ch07/` | Chapter 7  Number of Stocks and Tracking Error | 3 |
| `ch08/` | Chapter 8  The Price of Customizing by Exclusion | 2 |
| `ch09/` | Chapter 9  How Loss Harvesting Works: A Simulation First | 3 |
| `ch10/` | Chapter 10  Loss Harvesting in Practice: Running Two Years of Prices | 3 |
| `ch11/` | Chapter 11  Small Accounts and the Cost of Frequent Tinkering | 3 |
| `ch12/` | Chapter 12  Three Approaches Compared, and How the Edge Vanishes After Costs | 4 |
| `ch13/` | Chapter 13  Public Cases and Public Research | 3 |
| `ch14/` | Chapter 14  What to Check First in Your Own Situation | 3 |
| `ch15/` | Chapter 15  Building My Own Rule: Following Six Screens | 4 |
| `ch16/` | Chapter 16  What This Site Cannot Tell You | 3 |

## Running

Python 3.10 or later; see requirements.txt (the Chapter 2 scripts need scipy). Some scripts also call Node.js.

```
python -B ch01/<script>.py
```

- Scripts that use synthetic data run on their own. Their numbers are made up by the script and are not real performance.
- Scripts that read the companion site's source need the environment variable `AIPORT_ROOT` (the site's source folder, not included here). Without it, read the saved output in `out/`.
- Educational material, not investment advice.

## License

MIT (LICENSE)
