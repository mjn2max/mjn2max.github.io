# mjn2max.github.io

Source of [mjn2max.github.io](https://mjn2max.github.io), a Jekyll site hosted on GitHub Pages. Pushing to `main` publishes it.

## Run it locally

Needs the Ruby version in `.ruby-version`.

```bash
bundle install
bundle exec jekyll serve
```

Check links, images and markup after a build:

```bash
JEKYLL_ENV=production bundle exec jekyll build && bundle exec ruby Rakefile
```

If the build stops on an "Invalid US-ASCII character" error, set `LANG=en_US.UTF-8` first.

## Add content

- **Blog post:** add `_posts/YYYY-MM-DD-name.markdown` with `category: blog`. The address is `/name/`.
- **App:** the same, with `category: project`, `projects: true` and `hidden: true` (keeps it off the Blog page). Set `icon` to a 320 px WebP for the site, and `image` to a PNG for link previews.
- **Privacy or support page:** copy `clock-privacy.md` or `clock-support.md` and change the `permalink`.
- **Colors:** `_sass/base/variables.sass`, light and dark.
- **Icons:** `_includes/icon.html`.

There is no code highlighting theme, as no post has code yet.

Based on the [Indigo theme](https://github.com/sergiokopplin/indigo) by Sérgio Kopplin.
