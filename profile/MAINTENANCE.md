# Profile maintenance

`profile/README.md` is the source for the root profile README. The daily profile workflow refreshes the mobile light/dark cards from the committed GitHub data snapshot.

The desktop layout comes from GitAscii. Its exported `gitascii.json` lives on the `gitascii` branch; `.github/workflows/gitascii.yml` renders the dark and light SVGs into `profiles/default/`. The README selects the mobile cards on narrow screens and the GitAscii SVGs elsewhere.

```sh
python3 -m unittest discover -s profile -p 'test_*.py'
python3 profile/generate.py
python3 profile/generate.py --refresh
```

The GitAscii workflow is manually dispatched and uses the repository's built-in token. Its action is pinned to a full commit SHA.
