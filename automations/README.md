# Automations

Two standalone scripts. Python 3.9+ and **no external dependencies**.

| Script | What it does |
|---|---|
| [`script_generator.py`](script_generator.py) | Turns a list of topics into video scripts, titles, descriptions and hashtags using an AI model (or an offline template). |
| [`lead_processor.py`](lead_processor.py) | Cleans, de-duplicates, validates and scores leads exported from a website form. |

## script_generator.py

```bash
export ANTHROPIC_API_KEY="your-key"       # optional: without it, offline mode is used
python automations/script_generator.py --topics-file automations/examples/topics_sample.txt --platform tiktok --lang en
```

Options: `--topic`, `--topics-file`, `--platform {tiktok,shorts,reels,youtube}`, `--lang`, `--tone`, `--model`, `--output-dir`, `--offline`.

Review everything before publishing and follow each platform's rules on AI-generated content.

## lead_processor.py

```bash
python automations/lead_processor.py automations/examples/leads_sample.csv --default-country-code 34
```

Outputs in `output/`: `leads_clean.csv` (sorted by score, labelled HOT / WARM / COLD), `leads_rejected.csv` (with the reason) and `summary.json`.
Scoring rules are plain constants at the top of the file: edit them for your business.

> Leads are personal data. Comply with GDPR/LOPD (or your local law) and never commit real lead files.
