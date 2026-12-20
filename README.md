# Durgesh Kumar — Academic website

A minimal academic website based on the user-selected reference [satpreetmakhija.com](https://satpreetmakhija.com/): fixed top navigation, an 800px reading column, locally bundled Libre Baskerville, white background, and burgundy links.

The navigation opens **About**, **Publications**, **Talks**, **Outreach & teaching**, and **Math–AI**. About contains the biography, portrait, contact links, and highlights for publications, the thesis, and outreach and teaching. Highlight links open the paper, thesis PDF, blog post, or course materials directly, without extra “Details” links. Both About and Publications have one **Thesis PDF** link pointing to the university-hosted copy; old `/thesis/` links redirect directly to that PDF too. The full sections remain accessible through the top navigation. On narrow screens, all navigation links remain visible in two rows.

The reference uses [Satpreet Makhija’s al-folio fork](https://github.com/SatpreetMakhija/satpreetmakhija.github.io); its MIT notice is preserved in `LICENSE-AL-FOLIO`. This implementation retains the project's Next.js/Vinext architecture.

## Preview

Use Node.js 22.13 or newer.

```sh
npm ci
npm run dev
```

Open the local address printed by the server.

## Content and CV

- `content/academic-profile.json`: shared profile, About statement, publication, thesis, education, research, teaching, outreach, talks, awards, and Math–AI projects.
- `app/content.ts`: website exports of the shared data.
- `app/components/about-statement.tsx`: renders the exact shared About paragraphs, including Robin Cockett’s Wikipedia link and both TalTech research group links.
- `app/components/blog-posts.tsx` lists the two selected posts on About and Math–AI, with their full descriptions on Outreach & teaching. Each list ends with a link to the Substack archive. The website uses each post’s `topic` and the CV keeps its separate `cvLabel`.
- `app/components/thesis-entry.tsx`: the shared thesis title (linked directly to the university PDF), degree details, supervisor, nomination, and university-hosted PDF link used on About and Publications.
- `app/publications/page.tsx` lists the ACT paper, the manuscript in preparation for QPL 2027 and the master’s thesis under Publications.
- `app/outreach-teaching/page.tsx`: Linear Actegories and Applied Category Theory highlights, followed by both blog posts; the full teaching history is in the CV.
- `app/talks/page.tsx`: talks and posters, including the FMCS 2025/2024 slide links, Alberta Mathematical Dialogues slides, and Quantum Horizons poster download. Material links come from each talk's `links` array in the shared JSON and consistently use **Slides (PDF)** or **Poster (PDF)**. Apply this convention to future entries too.
- `app/math-ai/page.tsx` and the last section of the CV share the paragraphs in `mathAi`. The attendance sentence links to AFFINE and Iliad by programme ID. Both names and URLs come from `upcomingProgrammes`, which also supplies the CV’s programme entries.
- The homepage and CV share the Dirac Labs role in `consultancy` under Research Experience and Employment. Project details link to the Math–AI page on the site and to the corresponding paragraph on page 2 in the PDF.
- `public/cv/durgesh-kumar-cv.pdf` is the downloadable two-page academic CV. All site links use `profile.cvUrl` with the first 12 characters of the PDF’s SHA-256 hash as the version.
- `public/papers/chiral-involutive-categories-draft.pdf` is the QPL 2027 draft linked from the CV, About and Publications. A later revision can replace this file without changing the link.
- `public/thesis/durgesh-kumar-msc-thesis.pdf`: thesis from the university-hosted public copy.
- `public/posters/quantum-horizons-2025.pdf`: supplied International Quantum Horizons Symposium poster, preserved unchanged.
- `public/slides/alberta-mathematical-dialogues-2025.pdf`: supplied Alberta Mathematical Dialogues 2025 slides, preserved unchanged.
- `scripts/build-cv.py` builds the CV with `scripts/cv-template.tex` and the shared JSON. The CV uses absolute links to publication files and keeps the master’s thesis in its own section.
- `public/images/durgesh-kumar-headshot.png`: approved square headshot, displayed centered without zoom in a circular frame beside About text; clicking it opens the full image. The original photograph is preserved as `public/images/durgesh-kumar-outdoors.jpg`. A linked graduation-cap icon for Google Scholar appears directly beneath the photograph.
- `app/globals.css`: typography, colors, responsive layout, and portrait framing.

The website uses the original September 11 palette: white background, #171717 main text, #686868 secondary text, #8a2d3b links, and #6b1f2b link hover. Preserve this palette unless the user explicitly asks to change it. The user's latest direction is to use grey minimally, for brief metadata such as dates, venues, subtitles, and footer text. Keep introductions, project descriptions, and other substantive paragraphs in the main dark text colour. Talk dates and all supporting prose, including the thesis degree/institution/year and supervisor lines, use the main dark text colour. Use smaller type and spacing for supporting prose rather than reducing its contrast. Author bylines use regular-weight dark text; the thesis national-award nomination uses regular-weight italics in dark text, on its own line in the CV. Do not introduce extra grey shades or lighten body text. The recovered historical stylesheet is archived under `.local/design-archive/globals-2026-09-11.css`.

The original CV is preserved outside the project. The revised PDF is also delivered under `output/pdf/` (ignored by Git). The downloadable copy under `public/cv/` is included in the website export.

The CV requires Python 3 and pdfLaTeX with Times, geometry, xcolor and hyperref (included in MacTeX and full TeX Live). To rebuild it, run the following commands.

```sh
python3 scripts/build-cv.py --data content/academic-profile.json --output output/pdf/durgesh-kumar-cv.pdf
cp output/pdf/durgesh-kumar-cv.pdf public/cv/durgesh-kumar-cv.pdf
```

After rebuilding, run `shasum -a 256 public/cv/durgesh-kumar-cv.pdf` and update the `?v=` value in `profile.cvUrl`. Check both pages and their links. The CV uses small-cap headings, indented entries, italic dates and centered page numbers. CV links use muted burgundy (#844855) with no borders or underlines. AFFINE and Iliad use the same link color in regular weight. Body text stays black. The site uses `profile.siteUrl` to turn local links into absolute URLs in the PDF.

## GitHub Pages

The site is published from `durgeshq/durgeshq.github.io`.

```sh
npm run build:pages
```

This statically exports the website to `out/`, including all PDFs and `.nojekyll`. Select **Settings → Pages → Source → GitHub Actions** in the repository. The included workflow builds and deploys pushes to `main` or a manual workflow run.

The public site is https://durgeshq.github.io/. GitHub Actions publishes updates pushed to `main`. A repository subpath or custom domain requires updating the base path and `profile.siteUrl`.

## Validation

Run these sequentially because the two build tools share generated route files:

```sh
npm run lint
npm run typecheck
npm run build
npm run build:pages
```

Text and links render without client-side JavaScript. The CV and website share a profile, publications, and project links.
