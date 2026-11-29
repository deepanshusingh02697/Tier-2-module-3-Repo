export const OPERATOR_LABELS = {
  '+': '+',
  '-': '−',
  '*': '×',
  '/': '÷',
};

export const initialState = {
  display: '0',
  accumulator: null,
  operator: null,
  waitingForOperand: false,
  completedExpression: '',
  repeat: null,
  error: false,
};

const MAX_DIGITS = 12;

export function formatNumber(value) {
  if (typeof value !== 'number' || !Number.isFinite(value)) return 'Error';
  if (Object.is(value, -0)) return '0';

  return String(Number.parseFloat(value.toPrecision(MAX_DIGITS)));
}

export function calculate(left, right, operator) {
  switch (operator) {
    case '+':
      return left + right;
    case '-':
      return left - right;
    case '*':
      return left * right;
    case '/':
      return right === 0 ? null : left / right;
    default:
      return right;
  }
}

function errorState() {
  return {
    ...initialState,
    display: 'Error',
    waitingForOperand: true,
    error: true,
  };
}

function countDigits(display) {
  return display.replace(/[-.]/g, '').length;
}

function startNewEntry(value, state) {
  return {
    ...state,
    display: value,
    waitingForOperand: false,
    completedExpression: '',
    repeat: null,
  };
}

export function reducer(state, action) {
  switch (action.type) {
    case 'digit': {
      if (state.error) return startNewEntry(action.value, initialState);
      if (state.waitingForOperand) return startNewEntry(action.value, state);
      if (countDigits(state.display) >= MAX_DIGITS) return state;

      const display =
        state.display === '0'
          ? action.value
          : state.display === '-0'
            ? `-${action.value}`
            : `${state.display}${action.value}`;

      return startNewEntry(display, state);
    }

    case 'decimal': {
      if (state.error) return startNewEntry('0.', initialState);
      if (state.waitingForOperand) return startNewEntry('0.', state);
      if (state.display.includes('.')) return state;

      const display = state.display === '-0' ? '-0.' : `${state.display}.`;
      return startNewEntry(display, state);
    }

    case 'operator': {
      if (state.error) return state;

      const current = Number(state.display);

      if (state.accumulator === null) {
        return {
          ...state,
          accumulator: current,
          operator: action.value,
          waitingForOperand: true,
          completedExpression: '',
          repeat: null,
        };
      }

      if (state.waitingForOperand) {
        return {
          ...state,
          operator: action.value,
          completedExpression: '',
          repeat: null,
        };
      }

      const result = calculate(state.accumulator, current, state.operator);
      if (result === null) return errorState();

      return {
        ...state,
        display: formatNumber(result),
        accumulator: result,
        operator: action.value,
        waitingForOperand: true,
        completedExpression: '',
        repeat: null,
      };
    }

    case 'equals': {
      if (state.error) return state;

      if (state.accumulator !== null && state.operator !== null) {
        const operand = Number(state.display);
        const result = calculate(state.accumulator, operand, state.operator);
        if (result === null) return errorState();

        return {
          ...state,
          display: formatNumber(result),
          accumulator: null,
          operator: null,
          waitingForOperand: true,
          completedExpression: `${formatNumber(state.accumulator)} ${OPERATOR_LABELS[state.operator]} ${formatNumber(operand)} =`,
          repeat: { operator: state.operator, operand },
        };
      }

      if (state.repeat) {
        const current = Number(state.display);
        const result = calculate(current, state.repeat.operand, state.repeat.operator);
        if (result === null) return errorState();

        return {
          ...state,
          display: formatNumber(result),
          waitingForOperand: true,
          completedExpression: `${formatNumber(current)} ${OPERATOR_LABELS[state.repeat.operator]} ${formatNumber(state.repeat.operand)} =`,
        };
      }

      return {
        ...state,
        completedExpression: `${formatNumber(Number(state.display))} =`,
        waitingForOperand: true,
      };
    }

    case 'clear':
      return initialState;

    case 'backspace': {
      if (state.error) return initialState;
      if (state.accumulator !== null && state.waitingForOperand) return state;

      const display =
        state.display.length <= 1 || (state.display.startsWith('-') && state.display.length <= 2)
          ? '0'
          : state.display.slice(0, -1);

      return {
        ...state,
        display,
        waitingForOperand: false,
        completedExpression: '',
        repeat: null,
      };
    }

    case 'percent': {
      if (state.error) return initialState;

      const base = state.waitingForOperand && state.accumulator !== null ? '0' : state.display;
      return startNewEntry(formatNumber(Number(base) / 100), state);
    }

    case 'sign': {
      if (state.error) return initialState;

      const base = state.waitingForOperand && state.accumulator !== null ? '0' : state.display;
      const display = base.startsWith('-') ? base.slice(1) : `-${base}`;

      return startNewEntry(display, state);
    }

    default:
      return state;
  }
}

export function getExpression(state) {
  if (state.completedExpression) return state.completedExpression;
  if (state.accumulator === null || state.operator === null) return '';

  const operator = OPERATOR_LABELS[state.operator];
  if (state.waitingForOperand) return `${formatNumber(state.accumulator)} ${operator}`;

  return `${formatNumber(state.accumulator)} ${operator} ${state.display}`;
}
