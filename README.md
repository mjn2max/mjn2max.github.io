# mjn2max.github.io

The site of Huy D.: apps, blog posts and privacy pages. Built with [Hugo](https://gohugo.io), published by GitHub Actions.

## Run it

```bash
brew install hugo
```

```bash
hugo server -D
```

Open http://localhost:1313. `-D` also shows drafts.

## Add an app

```bash
hugo new content apps/my-app
```

This makes `content/apps/my-app/index.md`; the page address will be `/my-app/`. Use the app's name in lowercase, with words joined by hyphens: Clock Plus is `clock-plus`.

1. Fill in the settings at the top. Categories and platforms must be on the lists in `hugo.toml`.
2. Add `icon.png` (at least 512 × 512) and exactly 4 portrait screenshots, `screenshot-1.webp` to `screenshot-4.webp`, to the same folder. They fill one row. A landscape one, such as `screenshot-mac.webp`, is extra and shows below the text. Hugo makes the smaller sizes and the link preview.
3. Remove `draft: true`.

`app_store` is the number in the App Store link. With it the page shows the download button, QR code and iPhone banner; without it, "Soon". `requires` is the oldest system the app runs on, as the App Store lists it.

A privacy page goes in `content/legal/my-app-privacy.md` with `url: /my-app/privacy/`, a support page in `my-app-support.md`. The app page links to them by itself. Pages in `content/legal` carry no analytics; the site's own policy is `site-privacy.md`.

## Add a post

```bash
hugo new content blog/2027/my-post
```

The address will be `/my-post/`. Add `cover.jpg` for the link preview. List app folder names under `apps:` to link the post and those apps.

## Home

`content/_index.md` holds the large app at the top, the About text and skills. `featured: 1` to `6` in an app's settings puts it in Featured apps.

Categories, filters and counts appear once there are 30 apps or 30 posts (`showFiltersFrom` in `hugo.toml`).

## Check

```bash
hugo --panicOnWarning --printPathWarnings && python3 scripts/check.py public
```

The same check runs before every publish. A problem stops it, and the live site stays as it was. It also stops a page whose HTML, CSS and JavaScript pass 20 KB compressed (`MAX_CODE` in `scripts/check.py`).

Images often carry hidden information, such as the name of who made them. The check stops these too. To remove it without changing the picture:

```bash
python3 scripts/clean_images.py
```

Links to other sites are checked on the 1st of each month. If one is broken, the "Check outside links" run fails in the Actions tab. To check now:

```bash
python3 scripts/check_links.py
```

## Publish

Pushing to `main` publishes. Settings > Pages > Source must be "GitHub Actions".

## Custom domain

1. Add the DNS record: for a subdomain, a `CNAME` pointing to `mjn2max.github.io`.
2. Enter the domain in Settings > Pages, and turn on Enforce HTTPS when it becomes available.
3. Run the Publish workflow again from the Actions tab.

Nothing changes in the code. GitHub then redirects every `mjn2max.github.io` address to the same page on the domain.
