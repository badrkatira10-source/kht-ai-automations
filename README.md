# kht-ai-automations

> **EN** · Open-source web templates and AI automation scripts for creators, developers and small businesses.
> **ES** · Plantillas web y scripts de automatización con IA, de código abierto, para creadores, desarrolladores y pequeños negocios.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](CONTRIBUTING.md)

Built and maintained by **KHT ECOM**.

---

## English

### What is it and what problem does it solve?

Small businesses and solo creators lose hours on repetitive work: building a decent website from scratch, writing scripts and descriptions for content, and cleaning the messy leads that arrive from web forms. Most tools for this are paid, bloated or require a full tech stack.

**kht-ai-automations** gives you small, readable building blocks you can copy, understand in ten minutes and adapt:

- Web templates with **zero build step**: open, edit, deploy.
- Automation scripts with **zero dependencies**: just Python.

### What's included

| Path | What it is |
|---|---|
| [`templates/local-business`](templates/local-business) | Modern, minimalist, responsive one-page site for local businesses: hero, services, about, reviews, contact form with validation and anti-spam. |
| [`automations/script_generator.py`](automations/script_generator.py) | Generates video scripts, titles, descriptions and hashtags from a list of topics using an AI model (or an offline template). Ideal for short-form / automated channels. |
| [`automations/lead_processor.py`](automations/lead_processor.py) | Cleans, validates, de-duplicates and scores leads from a CSV (HOT / WARM / COLD) with transparent, editable rules. |
| [`tests/`](tests) | Unit tests (`python -m unittest`). |

### Install and use in 3 steps

```bash
# 1. Get the code
git clone https://github.com/badrkatira10-source/kht-ai-automations.git && cd kht-ai-automations

# 2. Try a template (no install needed)
python3 -m http.server 8000 --directory templates/local-business   # open http://localhost:8000

# 3. Run the automations (Python 3.9+, no pip install)
export ANTHROPIC_API_KEY="your-key"     # optional; without it, offline template mode is used
python3 automations/script_generator.py --topics-file automations/examples/topics_sample.txt --lang en
python3 automations/lead_processor.py automations/examples/leads_sample.csv --default-country-code 34
```

Results are written to `output/` (git-ignored). See the READMEs inside [`templates/`](templates/local-business/README.md) and [`automations/`](automations/README.md) for all options.

### Responsible use

- **AI content**: review everything before publishing, don't present invented facts as real, and follow each platform's rules on AI-generated content.
- **Leads are personal data**: comply with GDPR or your local law, and never commit real customer data.
- **Secrets**: keep API keys in environment variables (`.env` is git-ignored).

### Contributing

Contributions are very welcome: new templates, new automations, translations, tests and docs. Read [CONTRIBUTING.md](CONTRIBUTING.md), then fork, branch, test (`python -m unittest discover -s tests -v`) and open a Pull Request.

### Roadmap

- [x] Local business template
- [x] Script/description generator
- [x] Lead cleaner and scorer
- [ ] Restaurant, clinic and portfolio templates
- [ ] Landing template for digital products
- [ ] SEO meta-tags and sitemap generator
- [ ] Newsletter / social-post generator
- [ ] Webhook receiver to feed form leads straight into `lead_processor.py`
- [ ] Optional Node.js versions of the automations
- [ ] Spanish and Catalan documentation

### License

[MIT](LICENSE) © 2026 KHT ECOM. Free to use, modify and distribute, including commercially.

---

## Español

### ¿Qué es y qué problema resuelve?

Los pequeños negocios y creadores pierden horas en tareas repetitivas: montar una web decente desde cero, escribir guiones y descripciones para contenido, y limpiar los leads desordenados que llegan de los formularios. Muchas herramientas son de pago, pesadas o exigen todo un stack técnico.

**kht-ai-automations** ofrece piezas pequeñas y legibles que puedes copiar, entender en diez minutos y adaptar:

- Plantillas web **sin compilación**: abrir, editar, publicar.
- Scripts de automatización **sin dependencias**: solo Python.

### Qué incluye

| Ruta | Qué es |
|---|---|
| [`templates/local-business`](templates/local-business) | Web de una página moderna, minimalista y responsive para negocios locales: portada, servicios, sobre nosotros, reseñas y formulario de contacto con validación y antispam. |
| [`automations/script_generator.py`](automations/script_generator.py) | Genera guiones, títulos, descripciones y hashtags a partir de una lista de temas con un modelo de IA (o una plantilla offline). Pensado para canales de vídeo corto/automatizados. |
| [`automations/lead_processor.py`](automations/lead_processor.py) | Limpia, valida, deduplica y puntúa leads desde un CSV (HOT / WARM / COLD) con reglas transparentes y editables. |
| [`tests/`](tests) | Tests unitarios (`python -m unittest`). |

### Instalación y uso en 3 pasos

```bash
# 1. Descarga el código
git clone https://github.com/badrkatira10-source/kht-ai-automations.git && cd kht-ai-automations

# 2. Prueba una plantilla (sin instalar nada)
python3 -m http.server 8000 --directory templates/local-business   # abre http://localhost:8000

# 3. Ejecuta las automatizaciones (Python 3.9+, sin pip install)
export ANTHROPIC_API_KEY="tu-clave"     # opcional; sin clave se usa el modo plantilla offline
python3 automations/script_generator.py --topics-file automations/examples/topics_sample.txt --lang es
python3 automations/lead_processor.py automations/examples/leads_sample.csv --default-country-code 34
```

### Uso responsable

- **Contenido con IA**: revísalo antes de publicar, no presentes datos inventados como reales y respeta las normas de cada plataforma sobre contenido generado con IA.
- **Los leads son datos personales**: cumple el RGPD/LOPD y nunca subas datos reales de clientes al repositorio.
- **Claves**: guarda las API keys en variables de entorno (`.env` está en `.gitignore`).

### Contribuir

¡Toda contribución es bienvenida! Plantillas, automatizaciones, traducciones, tests y documentación. Lee [CONTRIBUTING.md](CONTRIBUTING.md), haz fork, crea una rama, ejecuta los tests y abre un Pull Request.

### Hoja de ruta

- [x] Plantilla para negocio local
- [x] Generador de guiones/descripciones
- [x] Limpieza y puntuación de leads
- [ ] Plantillas de restaurante, clínica y portfolio
- [ ] Landing para productos digitales
- [ ] Generador de meta-etiquetas SEO y sitemap
- [ ] Generador de newsletter / posts para redes
- [ ] Receptor de webhooks para enviar los leads del formulario a `lead_processor.py`
- [ ] Versiones opcionales en Node.js
- [ ] Documentación en español y catalán

### Licencia

[MIT](LICENSE) © 2026 KHT ECOM. Uso, modificación y distribución libres, incluido el uso comercial.
