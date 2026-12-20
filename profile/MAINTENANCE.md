# Profile maintenance

Edit `profile/README.md` for the README copy and links. Edit `profile/generate.py` for card content and layout. The root README and `profile/cards/*.svg` are generated outputs.

```sh
python3 -m unittest discover -s profile -p 'test_*.py'
python3 profile/generate.py
# Refresh the public GitHub snapshot using an authenticated gh CLI:
python3 profile/generate.py --refresh
```

The daily GitHub Actions workflow uses only the repository's built-in `GITHUB_TOKEN`. No personal token or external statistics service is needed. A failed API request stops the update and preserves the committed cards. If this account exceeds 100 original public repositories, the generator stops until repository pagination is added. GitHub may disable scheduled workflows after extended repository inactivity; use **Actions → Refresh profile → Run workflow** to reactivate it.

## Design direction

Reference: https://github.com/ilramdhan, supplied by the owner as inspiration for custom SVG profile cards. Composition, copy, and artwork are original to this profile; no reference assets or generator code were copied.

Brand source: the owner's PRACODE project, `designs/social/brand-tokens.json`, `app/globals.css`, and `public/brand/bimi-logo.svg`. The studio mark in `brand.svg` is copied from that existing brand asset, not redrawn.

- ENERGY 3 / RHYTHM 3 / MOTION 1: editorial nameplate, an angled studio calling card, varied project covers, and static artwork.
- Color: PRACODE blue `#2563EB`, ink `#0B0B0F`, paper `#F8FAFC`; grey `#62646A` comes from the site's accessible text palette.
- Typography: italic Georgia gives the founder's name and closing invitation a personal editorial voice; Arial/Helvetica keeps supporting copy and data legible without external font requests.
- Layout: a blue founder cover with an angled studio calling card, ink contribution chart with a blue metric column, and alternating ink/blue project monograms give each content type its own visual hierarchy.
- The studio card's slight rotation suggests a physical calling card and connects the personal profile to its founder's company; it is static and does not imply an interactive control.
- Project initials are typographic cover art, not project logos; they make the repository index easier to scan without inventing product branding.
- Spacing: 32-unit margins and larger gaps around section headings keep dense GitHub content readable.
- Artwork: only the existing PRACODE mark is used; no decorative symbols, invented portraits, or fake product screenshots.
- Theme: fixed paper and ink panels intentionally reproduce PRACODE's brand contrast on both GitHub themes.
- Mobile: each card has separate artwork selected by `<picture>` below 600px, rather than shrinking desktop labels beyond readability.
- Modern Web Guidance informed responsive `<picture>` sources and descriptive text alternatives. SVGs declare their intrinsic dimensions and aspect ratio. HTML images use `width="100%"` with no fixed height because GitHub's Markdown CSS retains HTML height attributes on narrow screens. GitHub also sanitizes image-loading hints.
- Content: studio ownership was supplied by the owner; project descriptions and counts come from public GitHub repositories. No career history, certifications, or coding-time claims are inferred.

## Statistics scope

Contributions, active days, and longest streak cover the API's rolling 12-month calendar. The bar chart uses its most recent 12 calendar months (the first partial month of the rolling period is omitted). Language counts measure public original repositories by primary language, not bytes, commits, skill, or coding time. Data and update dates are committed with the SVGs so readers can see how recent a snapshot is.

## GitHub profile settings

The profile bio, company, and website can be updated with `gh api --method PATCH user`. Personal display name, avatar, and location do not need to change for this design. Pinned repositories are controlled by GitHub's **Customize your pins** interface; the public GraphQL API does not provide a repository-pin mutation. Suggested pins: `Qosmos`, `appSholawat`, `dbSholawat`, `praClean`, `jayyidsptr.github.io`.

## Verification / 2026-12-20

The Antislop delivery gate was scoped to this README and its SVGs. Hard Gate: pass. Purpose-Gate: pass with reasons above. Liveliness: ENERGY 3 / RHYTHM 3 / MOTION 1 verified. Craftsmanship and consistency: pass. Forms, app loading states, custom navigation controls, and performance field metrics are outside this static README's scope; GitHub supplies page behavior.

- Six unittest checks passed: monthly totals and streak resets, missing dates, zero activity, incomplete data, XML escaping, and WCAG AA text contrast.
- GitHub's Markdown API rendered the README, preserving `<picture>` and mobile sources.
- Desktop 1440px and mobile 390px/320px previews: all ten images loaded, correct desktop/mobile artwork selected, no horizontal overflow. Both light and dark page backgrounds checked.
- All twenty SVGs were parsed and measured in the browser: no text outside its canvas and no intersecting text bounding boxes after final spacing adjustments.
- Keyboard Tab focused the first native studio link with a visible outline in the preview. GitHub controls focus appearance on the live profile.
- Every unique link was clicked in the rendered preview: studio, personal portfolio, Instagram, GitHub overview, Qosmos, appSholawat, dbSholawat, praClean, repository list, studio contact, and CodePen all navigated to their intended pages. LinkedIn navigated to its authentication wall; public profile contents behind that wall were not inspected. Errors from external sites' advertising/tracking scripts are outside the README.

The browser's loopback access was unavailable, so the local visual preview embedded the exact SVG files as data URLs. The first live Actions run succeeded, including tests, API refresh, rendering, and committing updated cards. The live GitHub profile loaded all ten images. A GitHub-specific fixed-height issue found during the live mobile check was corrected by relying on the SVGs' intrinsic aspect ratios instead of HTML height attributes.
