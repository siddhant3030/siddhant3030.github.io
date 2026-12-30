# siddhant3030.github.io

My personal site: career, work and writing. Plain HTML, no dependencies.

## Add a blog post
1. Add an entry to `posts.json` (topics: `ai`, `data`, `backend`, `field`, `personal`).
2. Run `python3 build.py`.
3. Commit and push. GitHub Pages updates in a minute or two.

To show a post with a picture at the top of Writing, give it a `feature` in `posts.json` (`order`, `image`, `headline`, `alt`). The first in order is the large one.

Edit any other text in `template.html`, then run `python3 build.py`. Do not edit `index.html` by hand; the build overwrites it.
