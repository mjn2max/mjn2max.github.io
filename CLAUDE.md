# mjn2max.github.io

Huy D.'s site: apps, blog posts and privacy pages. Built with Hugo, no theme and no npm. How to add an app or a post is in `README.md`.

## Commands

- Preview: `hugo server -D`
- Build and check: `hugo --panicOnWarning --printPathWarnings && python3 scripts/check.py public`
- Outside links on the live site: `python3 scripts/check_links.py`

CI uses the Hugo version in `.github/workflows/publish.yml`.

## Rules

- Pushing to `main` publishes the live site. Commit or push only when asked.
- An app's address is its name in lowercase, with words joined by hyphens: Clock Plus is `/clock-plus/`. Its folder in `content/apps` and its files in `content/legal` start with the same name. Choose it before the first store submission, because apps and listings link to it.
- Never remove an address from `KEEP` in `scripts/check.py`. App Store listings and other sites link to them. Add new permanent addresses there.
- Pages in `content/legal` must not load analytics; `scripts/check.py` enforces it. If what the site collects changes, update `content/legal/site-privacy.md` and its date.
- Privacy policies are statements to users. Don't guess what an app does with data; ask.
- App facts must match the released version on the App Store.
- Categories and platforms must be on the lists in `hugo.toml`. A new one also needs a line in `params.schemaCategories` or `params.systems`.
- Feed entry ids in `layouts/home.feed.xml` keep the original address, even with a custom domain.

## Style

- Text: plain words, short sentences, no hype. `content/apps/clock-plus/index.md` is the model for app pages.
- Code: plain CSS and JavaScript in one file each (`assets/css/main.css`, `assets/js/site.js`), no libraries. Pages must work without JavaScript.
- Check changes at phone and desktop width, in light and dark.
- An app page has exactly 4 portrait screenshots, so they fill the row. Landscape ones don't count: they show below the text, named for what they show, such as `screenshot-mac.webp`. `scripts/check.py` enforces it.
- Give images `alt`, `width` and `height`. Portrait screenshots are 828 px wide WebP named `screenshot-N.webp`, with a caption under `resources`.
