# Profile maintenance

Edit `profile/README.md` for copy and links, `profile/generate.py` for the profile artwork, and `profile/avatar.txt` for the ASCII logo. Root README and the four `profile/cards/profile-*.svg` files are generated.

```sh
python3 -m unittest discover -s profile -p 'test_*.py'
python3 profile/generate.py
python3 profile/generate.py --refresh
```

The daily Actions workflow uses the built-in repository token. No external rendering service or additional dependencies are needed. API failure preserves the committed snapshot; more than 100 original public repositories requires pagination before refresh can continue. GitHub may disable schedules after extended inactivity; re-enable the workflow in Actions if needed.

## Direction

The owner selected [GitAscii](https://github.com/Igorcbraz/GitAscii) as a new direction after finding the previous composition too stacked. This implementation borrows the compact ASCII/profile idea; no GitAscii code or assets were copied.

- ENERGY 2 / RHYTHM 1 / MOTION 1: one compact composition with native Markdown below.
- Color: PRACODE blue `#2563EB` on paper; lighter blue `#79A8FF` preserves contrast on dark backgrounds.
- Typography: monospace supports ASCII artwork and aligned information rather than simulating a terminal window.
- Logo: converted from the owner's PRACODE project, `public/brand/logo-black.webp`, into 58 columns and 36 rows. The owner explicitly requested their logo instead of a portrait. The committed ASCII file needs no image library at runtime.
- Mobile uses the original vector mark from `public/brand/bimi-logo.svg` (saved as `profile/logo.svg`) because ASCII glyphs become indistinct at phone sizes. Desktop keeps the ASCII artwork.
- Layout: logo and biography sit beside each other on desktop; mobile places compact numbers beside the logo and biography beneath. Native links and three short project entries replace oversized cards.
- Theme: four self-contained SVGs selected with `<picture>` cover desktop/mobile and light/dark. Intrinsic SVG dimensions with HTML `width="100%"` avoid GitHub's fixed-height behavior.
- Identity: founder status was confirmed by the owner. No career history, skill percentages, certifications, or private repository details are invented.

Contributions, active days, and longest streak use the rolling 12-month API calendar. Original repository counts exclude forks and private repositories. Numbers and dates are committed alongside the artwork; the expandable Markdown section explains their scope.

## Verification

Six unit checks pass, including empty datasets and light/dark AA text contrast. GitHub Markdown preserves the picture sources. Browser previews at 1440, 390, and 320 pixels load the correct artwork in both themes without horizontal overflow. SVG text stays inside its canvas; closely spaced ASCII rows intentionally form one logo illustration. The native details disclosure opens successfully. Existing link destinations are unchanged from the checked previous revision. The Antislop delivery gate is scoped to this static README; ENERGY 2 / RHYTHM 1 / MOTION 1 and the design decisions above were checked.

`github-avatar.png` is the original PRACODE logo converted to PNG for GitHub's avatar upload. Updating the account avatar requires an authenticated web session in Settings → Public profile → profile picture; the REST user update endpoint has no avatar parameter.
