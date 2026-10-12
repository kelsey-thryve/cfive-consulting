# CFive Consulting website

Static one-page site for CFive Consulting: AI design tools for retailers (Garden Designer,
Wardrobe Designer, Interior Designer coming soon).

- `index.html` — the whole page (styles and script inline).
- `img/` — logo, tool screenshots, favicons and the social share image (`og.png`).

## Deploy

Import this repo into Vercel as a new project. No build step: framework preset "Other",
leave the build command empty and the output directory as the repo root.

## Editing

- Contact email and phone appear in the contact section, the form note and the footer.
- The demo form opens the visitor's email app addressed to kelsey@cfiveconsulting.com.
  To collect submissions without email, swap it for a form service (e.g. Formspree) later.
- Tool cards link to the contact form. When the tools have public demo URLs, point the
  "Book a demo" buttons in the Garden and Wardrobe cards at them.
