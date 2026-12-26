## Summary

<!-- What does this pull request change, and why? Link related issues, for example: Closes #123 -->

## Type of change

- [ ] Bug fix
- [ ] Feature or improvement
- [ ] Dashboard or accessibility improvement
- [ ] Documentation or community files
- [ ] Ledger data or README update (verified correction only)

## Checklist

- [ ] I have read the [contributing guidelines](https://github.com/kevxcode/GitHub-Balance-Tracker/blob/main/CONTRIBUTING.md) and agree to follow the [Code of Conduct](https://github.com/kevxcode/GitHub-Balance-Tracker/blob/main/CODE_OF_CONDUCT.md).
- [ ] My change is focused and does not include unrelated edits.
- [ ] I did not hand-edit generated files (`docs/index.html`, `docs/data/history.json`, `assets/overview.svg`); I regenerated them with the scripts where needed.
- [ ] I regenerated the dashboard (`python scripts/dashboard.py`) if data, templates, or renderers changed.
- [ ] I regenerated the overview chart (`python scripts/overview.py`) if data or overview rendering changed.
- [ ] I ran `python -m py_compile scripts/add_day.py scripts/dashboard.py scripts/overview.py` and `node --check scripts/capture_cards.mjs` if scripts changed.
- [ ] I checked keyboard navigation, live-region behavior, and screen-reader labels for UI changes (see [ACCESSIBILITY.md](https://github.com/kevxcode/GitHub-Balance-Tracker/blob/main/ACCESSIBILITY.md)).
- [ ] Historical values are only changed to correct a documented capture error with evidence.
