# Model Comparison — React Calculator Project

**Project:** React Calculator  
**Date:** 29 November 2026

**Model 1:** Big Pickle (`opencode/big-pickle`) — built the application  
**Model 2:** DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`) — reviewed the application

## Fairness note

The two models were not given the same task. Big Pickle generated the application, while DeepSeek V4.1 Flash Free reviewed it and produced bug findings. This comparison is therefore task-specific, not a controlled benchmark.

Response times were observed qualitatively. Exact timing was not instrumented, so no precise response-time numbers are claimed.

## Comparison table

| Criteria | Model 1 — Big Pickle | Model 2 — DeepSeek V4.1 Flash Free |
|---|---|---|
| **Code generation** | Generated the complete React + Vite calculator from scratch: project config, components, reducer logic, keypad data, styling, and README. The production build passed after one case-sensitive import fix. Strong implementation output. | Did not generate application code in this project. Generated a detailed review report and evidence documentation instead. Code generation was not exercised, so a direct comparison is not fair. |
| **Bug detection** | Basic logic checks passed for arithmetic, chained operations, repeated equals, decimals, division by zero, percent, sign, backspace, and clear. Did not detect edge-case bugs such as large-integer rounding or overflow handling. | Found two high-severity issues: large integer results being rounded incorrectly, and overflow/`NaN` displaying `Error` without entering the error state. Also found keyboard-focus conflicts, surprising percent behavior, low text contrast, and nested live regions. Strong bug detection. |
| **Explanation** | Explained the build clearly: features, file structure, run commands, production build, and verification results. Concise and easy to follow. | Explained findings with file locations, reproduction steps, expected versus actual results, and suggested fixes. More detailed and more actionable for debugging. |
| **Response time** | Observed as fast: app scaffolding, dependency installation, build, and one build fix were completed in a single session. Exact time not recorded. | Observed as fast: full review, production build, and edge-case checks were completed in a single session. Exact time not recorded. |
| **Code quality** | Good structure for a small app: reducer-based state, pure calculation helpers, separated UI/buttons/styles, no `eval`, responsive CSS. Main weaknesses: precision bug, overflow handling gap, keyboard focus issue, and no automated tests or linting. | Did not modify code, so application code quality is unchanged. Review quality was high: findings were specific, reproducible, prioritized, and paired with concrete fixes. |

## Ratings out of 5

Ratings are task-specific and should not be read as general model benchmarks.

| Criteria | Model 1 — Big Pickle | Model 2 — DeepSeek V4.1 Flash Free |
|---|---:|---:|
| Code generation | 5/5 | N/A — not tasked |
| Bug detection | 2/5 | 5/5 |
| Explanation | 4/5 | 5/5 |
| Response time | 4/5 | 4/5 |
| Code quality | 4/5 | N/A — review only |

## Summary

- **Big Pickle** was stronger at implementation. It produced a complete, working React calculator with a clean component and reducer structure.
- **DeepSeek V4.1 Flash Free** was stronger at review and bug detection. It found real edge-case failures that the initial build checks did not cover.
- **Explanation:** Big Pickle gave a clear build summary; DeepSeek gave a more detailed diagnostic report.
- **Response time:** Both were observed as fast. No exact timings were captured.
- **Code quality:** Big Pickle produced good foundational code but left important numeric and accessibility issues. DeepSeek identified those issues without changing the code.

## Best combined workflow

1. Use Big Pickle to scaffold and build the application.
2. Use DeepSeek V4.1 Flash Free to review the implementation and find edge cases.
3. Apply the recommended fixes.
4. Add automated tests so future changes are verified.

## Recommended fixes before submission

1. Preserve exact large-integer results and keep raw numeric state separate from formatted display.
2. Treat `Infinity` and `NaN` as real error states.
3. Fix keyboard focus handling for focused buttons.
4. Clarify or improve percent behavior.
5. Add tests for large numbers, overflow, percent, keyboard input, and error recovery.
6. Improve small-text contrast and simplify the live-region markup.
