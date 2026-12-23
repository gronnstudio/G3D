# Rules for Claude — GRØNN Studio Spatial Landscaping Build

> Aangeleverd door Nick op 23 december 2026. Woordelijk bewaard.

## 1. Architecture & Scope
- Build a multi-page web application (real routes/views, not a single-file landing-page scroll deck) for `gronn.studio`.
- Start fresh from the brand system on `/merk` and the site structure/content on `gronn.studio`; do not carry over unverified single-file diorama scaffolding.
- Support client-side navigation and clean fallback routing across `/`, `/plattegrond` (B-01), `/vijvers` (B-02), `/tuinen` (B-03), `/shop` (B-04), `/werk` (B-05), `/studio` (B-06), `/journaal` (B-07), `/kennismaken` (B-08), and `/merk`.
- Preserve `⌘K` / `Ctrl+K` search and `G` + letter navigation shortcuts (with a toggle to disable letter shortcuts in display settings).

## 2. Brand Identity & Voice (`/merk`)
- Always write the brand name as `GRØNN Studio` (with `Ø`).
- Represent the studio as Nick Peters (one designer/hovenier in Stein and ±30 km). Write in first-person singular (`ik`, `je`) in Dutch, and match tone naturally in English.
- Keep copy short, concrete, and honest: what it is, what it costs (VAT-inclusive where applicable), and how to start.
- Keep studio facts accurate to the brief: `Designing Living Ecosystems`, *"Een tuin die met je meegroeit."*, planning for `voorjaar 2027`, `hello@gronn.studio`, `06 181 180 14`, KVK `42072154`, BTW `NL005473265B04`.
- Never invent projects, prices, metrics, testimonials, or fake reviews.

## 3. Color, Typography & Contrast
- Enforce the `60 · 30 · 10` web palette: `#EFEEEA` (60% ground), `#202020` (30% ink/dark), `#FF5B04` (10% accent for primary CTAs/focus with `#202020` text), and `#B84000` for orange links/text on `#EFEEEA`.
- Never pair `#FF5B04` text on `#EFEEEA`.
- Restrict botanical/scale tokens (`#23483A`, `#607A59`, `#B8C5A8`, `#566C50`) to imagery, print specs, and Editie 02 scale surfaces—not flat text-pair substitutes.
- Use only `Syne Bold` for display headings and `Montserrat` for body copy, labels, and buttons, with fluid sizing from 390px to 1280px.
- Respect shape rules: `1280px` max container, `24px` mobile / `64px` desktop margins, pill buttons, `16px` card corners, `6px` photo corners, and square 4×4 Ø-derived icons (no rounded icons).

## 4. Display Controls & Bilingual Switch
- Include a live `NL / EN` switcher that updates UI copy, `<html lang>`, and `document.title` without losing route or 3D state.
- Support `Auto` (`Gouden Uur` / `Blauwe Uur` 19:00–07:00), `Licht`, and `Donker` modes, `Klassiek` and `Blueprint` layouts, text scaling (`100%`, `115%`, `130%`, `150%`), higher contrast, link underlines, and reduced motion.

## 5. Spatial Landscaping & Media Honesty
- Treat 3D spatial landscaping as an interactive inspection layer (on `/plattegrond`, `/vijvers`, `/tuinen`, and an optional specimen view on `/`), not a blocker to content or navigation.
- Use Three.js ES modules with scroll-linked camera choreography, drag-to-orbit with elastic return, clamped `devicePixelRatio <= 2`, touch support, and a static fallback when WebGL is unavailable or motion is reduced.
- Label every non-project photograph as `Sfeerbeeld` and every 3D/AI render as `Visualisatie`; never present either as completed client work.
