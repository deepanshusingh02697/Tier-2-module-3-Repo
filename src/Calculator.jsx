import { useEffect, useReducer } from 'react';
import { buttons } from './buttons';
import { getExpression, initialState, reducer } from './calculatorEngine';

function keyToAction(key) {
  if (/^[0-9]$/.test(key)) return { type: 'digit', value: key };
  if (key === '.' || key === ',') return { type: 'decimal' };
  if (key === '+' || key === '-' || key === '*' || key === '/' || key === 'x' || key === 'X') {
    return { type: 'operator', value: key === 'x' || key === 'X' ? '*' : key };
  }
  if (key === '=' || key === 'Enter') return { type: 'equals' };
  if (key === 'Escape' || key === 'Delete') return { type: 'clear' };
  if (key === 'Backspace') return { type: 'backspace' };
  if (key === '%') return { type: 'percent' };

  return null;
}

export default function Calculator() {
  const [state, dispatch] = useReducer(reducer, initialState);
  const expression = getExpression(state);

  useEffect(() => {
    function handleKeyDown(event) {
      if (event.ctrlKey || event.metaKey || event.altKey) return;

      const action = keyToAction(event.key);
      if (!action) return;

      event.preventDefault();
      dispatch(action);
    }

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <main className="app-shell">
      <section className="calculator" aria-label="Calculator">
        <header className="calculator__header">
          <span className="calculator__badge">React calculator</span>
          <h1>Everyday math, done clean.</h1>
        </header>

        <div className="display" aria-live="polite" aria-atomic="true">
          <div className={`display__expression${expression ? ' display__expression--active' : ''}`}>
            {expression || '\u00a0'}
          </div>
          <output className={`display__value${state.error ? ' display__value--error' : ''}`}>
            {state.display}
          </output>
        </div>

        <div className="keypad">
          {buttons.map((button) => (
            <button
              key={button.label}
              type="button"
              className={`key key--${button.variant}${button.span === 2 ? ' key--wide' : ''}`}
              aria-label={button.ariaLabel ?? button.label}
              onClick={(event) => {
                dispatch(button.action);
                event.currentTarget.blur();
              }}
            >
              {button.label}
            </button>
          ))}
        </div>

        <footer className="calculator__footer">
          Keyboard ready: digits, operators, Enter, Backspace, Esc.
        </footer>
      </section>
    </main>
  );
}
