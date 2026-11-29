# React Calculator

A fully functional calculator built with React and Vite. No `eval` — arithmetic handled by a reducer and pure functions.

## Run locally

```bash
npm install
npm run dev
```

Open the local URL printed by Vite.

## Production build

```bash
npm run build
npm run preview
```

## Features

- Addition, subtraction, multiplication, division
- Decimals, sign toggle, percent, all clear, backspace
- Chained operations and repeated equals
- Keyboard support: digits, `+ - * /`, `Enter`, `Backspace`, `Esc`
- Divide-by-zero and invalid-state handling
- Responsive, accessible UI

## Project structure

- `src/Calculator.jsx` — UI component and keyboard handlers
- `src/calculatorEngine.js` — calculator state reducer and math logic
- `src/buttons.js` — keypad configuration
- `src/index.css` — styling
