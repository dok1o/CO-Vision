"""Bundle validation results for the local dashboard and offline preview."""
import json
from .weather import ROOT, atomic_write


def main():
    data = {name: json.loads((ROOT / 'model' / f'{name}.json').read_text(encoding='utf-8'))
            for name in ('backtest_results', 'sensitivity')}
    text = 'window.CO_VALIDATION = ' + json.dumps(data, ensure_ascii=True, allow_nan=False) + ';\n'
    atomic_write(ROOT / 'web/dashboard/validation-data.js', text.encode('utf-8'))


if __name__ == '__main__':
    main()
