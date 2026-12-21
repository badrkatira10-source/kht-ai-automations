# Local Business template

A fast, minimal, responsive one-page site for local businesses (barbershop, clinic, bakery, plumber, studio…).
Plain HTML + CSS + JS: **no build step, no dependencies**, ~10 KB.

## Use it

1. Copy this folder and open `index.html` in your browser (or run `python -m http.server` in the folder).
2. Edit `CONFIG` at the top of `script.js` (name, address, phone, email, form endpoint) and replace the placeholder text in `index.html`.
3. Change the brand colour in `styles.css` (`--brand`). Deploy the folder to any static host (Netlify, Vercel, GitHub Pages, Cloudflare Pages).

## Included

- Sticky header with accessible mobile menu
- Hero, services, about + figures, reviews, contact
- Contact form with client-side validation, honeypot anti-spam and consent checkbox
- Sends JSON to your endpoint (`formEndpoint`) or falls back to `mailto:`
- Pipe the exported leads into [`automations/lead_processor.py`](../../automations/lead_processor.py)
- Semantic HTML, skip link, visible focus, `prefers-reduced-motion`, basic SEO/Open Graph tags

## Before going live

- Replace **all placeholder text**, including reviews: only publish real reviews from real customers.
- Add your own legal pages (privacy policy, legal notice, cookies if you add analytics).
- Add a favicon and, optionally, real photos (use `loading="lazy"` and WebP).
