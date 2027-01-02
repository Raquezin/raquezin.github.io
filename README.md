# My Personal Page

This is my personal blog built with [Hugo](https://gohugo.io/) and hosted on [GitHub Pages](https://pages.github.com/).

## Pull request checks

Every pull request to `main` builds the site with Hugo Extended and validates
the output with `scripts/check_site.py`. The checks run with read-only
repository access. Deployment runs separately after merge.

To reproduce the checks locally, use a fresh build directory so old files
cannot hide broken links.

```sh
hugo --minify --panicOnWarning --cleanDestinationDir
python3 scripts/check_site.py
```

The Python check validates local links, fragment IDs, responsive images and
social previews. Use WebP for raster images and SVG for vectors. Strip EXIF,
XMP and ICC data from WebP files and remove SVG metadata before committing.

## Local Lighthouse audit

Lighthouse CI runs locally in Chrome (not in GitHub Actions) on both
homepages, the roadmap, a project and a blog post, using `lighthouserc.json`:

```sh
hugo --minify --panicOnWarning --cleanDestinationDir
npx --yes --package=@lhci/cli@0.15.1 lhci autorun
```

Each page must score at least 90 for performance and 95 for accessibility.
Reports are written to `lighthouse-reports/`.
