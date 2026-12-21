# Contributing / Contribuir

Thanks for helping! / ¡Gracias por ayudar!

## Quick start / Inicio rápido

1. Fork the repo and create a branch: `git checkout -b feat/my-change`
2. Make your change. Keep it small and focused.
3. Run the tests: `python -m unittest discover -s tests -v`
4. Open a Pull Request describing **what** and **why**.

## Guidelines / Normas

- **Templates**: plain HTML/CSS/JS, no build step, no frameworks, responsive and accessible (semantic HTML, labels, contrast, keyboard navigation).
- **Automations**: prefer the Python standard library; if you add a dependency, justify it in the PR and list it in `automations/requirements.txt`.
- **Comments**: explain *why*, not only *what*. Public functions need a docstring.
- **No secrets**: never commit API keys, real customer data or personal information. Use `.env.example` and anonymous sample data.
- **Languages**: docs in English; Spanish translations are welcome.
- **Licensing**: by contributing you agree your work is released under the MIT License.

## Ideas that are welcome / Ideas bienvenidas

- New templates (restaurant, clinic, portfolio, landing for a digital product…)
- New automations (newsletter drafts, SEO meta generator, WhatsApp/Telegram helpers…)
- Translations, tests, accessibility fixes, documentation.

## Reporting bugs / Reportar errores

Open an issue with: what you did, what you expected, what happened, and your OS / Python / Node versions.
