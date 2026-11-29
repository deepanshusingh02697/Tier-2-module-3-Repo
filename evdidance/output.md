# Output Evidence — React Calculator

**Built through:** Big Pickle (`opencode/big-pickle`)  
**Date:** 29 November 2026  
**Location:** `/Users/deepanshusingh/Documents/Tier-2 Module-3`

## What was built

A fully functional calculator application using React.js and Vite in the project root.

The calculator performs standard arithmetic with a reducer-based state model instead of `eval`:

- Addition (`+`)
- Subtraction (`−`)
- Multiplication (`×`)
- Division (`÷`)
- Decimal input
- Sign toggle (`±`)
- Percentage (`%`)
- All clear (`AC`)
- Backspace
- Chained operations
- Repeated equals
- Divide-by-zero error handling

Keyboard input is supported for digits, operators, `Enter`/`=`, `Backspace`, and `Esc`.

## Files created

- `package.json` — React, React DOM, Vite, and React plugin dependencies
- `index.html` — app entry HTML
- `vite.config.js` — Vite React configuration
- `src/main.jsx` — React root render setup
- `src/App.jsx` — root app component
- `src/Calculator.jsx` — calculator UI and keyboard handling
- `src/calculatorEngine.js` — calculator state reducer, formatting, and math logic
- `src/buttons.js` — keypad configuration
- `src/index.css` — responsive calculator styling
- `README.md` — setup and feature documentation
- `.gitignore` — ignores generated dependencies/build files
- `package-lock.json` — locked dependency versions

## How to run

```bash
npm install
npm run dev
```

Vite prints the local development URL after startup.

Production build:

```bash
npm run build
npm run preview
```

## Verification

Production build completed successfully:

```bash
npm run build
```

Result: built with Vite 8.4.0, generating `dist/index.html`, CSS, and JS assets without errors.

Calculator logic was also checked with assertions covering:

- `12 + 7 = 19`
- chained operation: `2 + 3 × 4 = 20`
- repeated equals: operation result followed by another `=`
- decimal arithmetic
- division by zero returning `Error`
- percentage conversion
- sign toggle
- backspace
- all clear

All logic checks passed.

# DeepSeek V4.1 Flash Free — Code Review & Improvement Report

**Model:** DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`)  
**Review date:** 29 November 2026  
**Scope:** Entire project except the `evdidance/` folder  
**Review type:** Static code review, production build verification, reducer edge-case checks, keyboard/accessibility review

## What I did

- Read every application, configuration, and documentation file in the project.
- Excluded the `evdidance/` folder from the code review itself.
- Ran `npm run build` to verify the production bundle.
- Re-ran the existing reducer assertions for arithmetic, chained operations, repeated equals, decimals, division by zero, percent, sign, backspace, and clear.
- Added temporary edge-case checks for large integers, numeric overflow, percent semantics, and invalid numeric states.
- Reviewed keyboard handling, focus behavior, accessibility, CSS contrast, dependency setup, and documentation.
- Did not modify any calculator source file during this review.

## Verification results

- Production build passes successfully with Vite 8.4.0.
- Existing core logic checks pass.
- `npm install` reported 0 vulnerabilities.
- Edge-case testing found the issues listed below.

## Potential bugs

### 1. High — Large integer results are rounded and can become wrong

**Location:** `src/calculatorEngine.js:20-25`, `src/calculatorEngine.js:94`, `src/calculatorEngine.js:130-146`

`formatNumber()` rounds every value to 12 significant digits:

```js
return String(Number.parseFloat(value.toPrecision(MAX_DIGITS)));
```

This loses exact integer precision once a result has 13 or more digits. After `=`, the rounded display value is the only value retained, so the next operation uses the rounded number instead of the true result.

**Reproduced:**

```text
999999999999 + 999999999999
Displayed: 2000000000000
Expected:  1999999999998
```

Continuing from that result compounds the error:

```text
then - 1
Displayed: 2000000000000
Expected:  1999999999997
```

**Impact:** Incorrect answers for large-number arithmetic, even though the inputs are within the 12-digit input limit.

**Suggested fix:** Preserve exact safe integers when formatting, for example:

```js
if (Number.isSafeInteger(value) && Math.abs(value) < 1e15) {
  return String(value);
}
```

Also keep the raw numeric result in state separately from the formatted display so later calculations do not consume a rounded string.

### 2. High — Overflow and `NaN` do not enter the error state

**Location:** `src/calculatorEngine.js:20-25`, `src/calculatorEngine.js:27-40`, `src/calculatorEngine.js:117`, `src/calculatorEngine.js:136`, `src/calculatorEngine.js:152`

The reducer only treats `null` as an error:

```js
if (result === null) return errorState();
```

But `calculate()` can return `Infinity` or `NaN`. `formatNumber()` turns those values into the string `"Error"`, while `state.error` remains `false`.

**Reproduced with repeated multiplication of large values:**

```text
Display:    Error
error flag: false
```

After that state:

```text
Backspace -> "Erro"
Percent   -> "Error"
```

The calculator displays an error but does not behave like it is in an error state, allowing the error text to be edited.

**Suggested fix:** Treat every non-finite result as an error in one central place:

```js
function safeCalculate(left, right, operator) {
  const result = calculate(left, right, operator);
  return Number.isFinite(result) ? result : null;
}
```

Use that helper for operator, equals, and repeated-equals paths. Also guard `Number(state.display)` before storing it as an accumulator.

### 3. Medium — Keyboard Enter conflicts with focused buttons, and mouse clicks remove keyboard focus

**Location:** `src/Calculator.jsx:23-36`, `src/Calculator.jsx:62-65`

The global `keydown` handler calls `preventDefault()` for `Enter`. If a user tabs to a button and presses `Enter`, the browser's native button activation is prevented and the global equals action runs instead.

The click handler also always blurs the button:

```js
event.currentTarget.blur();
```

After a keyboard user activates a button with `Space`, focus is lost, making keyboard navigation harder.

**Suggested fix:** Ignore global shortcuts when the event target is a button, and only blur on pointer activation:

```js
if (event.target.closest('button')) return;
```

```js
if (event.detail > 0) event.currentTarget.blur();
```

### 4. Medium — Percent behavior is surprising for common calculator use

**Location:** `src/calculatorEngine.js:190-195`

The percent key always divides the current entry by 100. It does not calculate a percentage of the pending left operand.

**Reproduced:**

```text
200 + 10% =
Displayed: 200.1
Common calculator expectation: 220
```

This is not necessarily mathematically invalid, but it is inconsistent with the usual `200 + 10% = 220` calculator behavior and is not documented.

**Suggested fix:** Either document that `%` means “divide current entry by 100,” or implement context-aware percent behavior when an operator is pending.

### 5. Low/Medium — The 12-digit input limit has decimal and display edge cases

**Location:** `src/calculatorEngine.js:18`, `src/calculatorEngine.js:67-89`

The digit limit is 12 digits, but a decimal point can still be added after 12 integer digits, producing a value like `123456789012.` with no room for fractional digits. Results above 12 significant digits are displayed in scientific notation or rounded.

**Suggested fix:** Separate integer and fractional limits, or allow a larger display with responsive font sizing and horizontal overflow handling. Document the input precision limit in the README.

### 6. Low — Secondary text has insufficient contrast

**Location:** `src/index.css:79-86`, `src/index.css:173-179`

The expression and footer text use `#64748b` on dark backgrounds. Measured contrast is approximately:

```text
#64748b on #0f172a = 3.75:1
#64748b on #0b1120 = 3.96:1
```

This is below the WCAG AA 4.5:1 requirement for small text.

**Suggested fix:** Use a lighter secondary color such as `#94a3b8` or `#cbd5e1` for small text.

### 7. Low — Nested live regions may double-announce updates

**Location:** `src/Calculator.jsx:46-52`

The display container has `aria-live="polite"` and contains an `<output>` element, which has an implicit status/live-region role. Some screen readers may announce the same update twice.

**Suggested fix:** Use one live region only, for example keep `aria-live` on the `<output>` and remove it from the wrapper.

### 8. Behavioral note — Immediate execution, not operator precedence

**Location:** `src/calculatorEngine.js:91-128`

Chained operations use immediate execution:

```text
2 + 3 × 4 = 20
```

This is normal for many basic calculators, but it differs from standard arithmetic precedence (`14`). The UI does not currently explain this behavior.

**Suggested fix:** Document immediate execution in the README, or replace the reducer chain with an expression parser if precedence is desired.

## Suggested improvements, in priority order

1. Fix large-integer precision and preserve the raw numeric result separately from the formatted display.
2. Normalize all non-finite results into a real error state.
3. Fix keyboard focus handling for native button activation.
4. Clarify or improve percent semantics.
5. Add a real test suite and `npm test` script covering large integers, overflow, percent, keyboard actions, and error recovery.
6. Add ESLint and a formatting/lint script.
7. Add a CI workflow that runs tests and the production build.
8. Improve small-text contrast and simplify the live-region markup.
9. Add `engines` and `.nvmrc` documentation for the Node version required by Vite 8.
10. Optionally add parentheses/precedence, calculation history, memory keys, and copy-result support.

## What was updated

- Appended this review section to `evdidance/output.md`.
- Left the existing Big Pickle build section unchanged.
- No calculator source, configuration, or documentation files were modified during this review.
