# Phronesis Readers Club Website

A plain HTML, CSS and JavaScript website. No build step and no dependencies.

## Folder layout

```
public/                  Everything that goes live
  index.html             Home
  about.html             About
  events.html            Events
  hangouts.html          Hangouts
  become-a-member.html   Join form
  contact.html           Contact form
  404.html               Page not found
  _headers               Cloudflare security and cache rules
  _redirects             Cloudflare redirects (/home and /join)
  robots.txt, sitemap.xml
  assets/
    css/                 site.css (shared) + one file per page
    js/                  site.js (shared) + one file per page
    favicon.svg
scripts/
  localize-images.py     Optional: downloads images from the old CDN
```

## Run it on your computer

```
cd public
python3 -m http.server 8000
```

Open http://localhost:8000

## Put it on GitHub

```
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/phronesis-readers-club.git
git push -u origin main
```

## Deploy on Cloudflare Pages

1. In Cloudflare, go to Workers & Pages, then Create, then Pages, then Connect to Git.
2. Pick this repository.
3. Use these settings:
   - Framework preset: None
   - Build command: leave empty
   - Build output directory: `public`
4. Click Save and Deploy. Every push to `main` will redeploy the site.
5. To use the real domain, open the project, go to Custom domains, and add `www.phronesisreaders.club`.

Prefer the command line? From the project folder run:

```
npx wrangler pages deploy public --project-name phronesis-readers-club
```

## Blog

The blog pages are generated, then committed, so Cloudflare still needs no build step.

```
content/blog/articles.json     All article text and publishing details (edit here)
content/blog/PUBLISHING-LOG.md Word counts, status and missing images (rewritten on each build)
content/blog/archive/          Copies of the pages that were replaced on 30 December 2026
scripts/build-blog.py          Builds public/blog.html and public/blog/*.html
public/assets/css/blog.css     Blog styling
```

After you change `articles.json`, run `python3 scripts/build-blog.py`, then commit the changed files.

- **Held articles.** Articles 22 and 38 have `"hold": true`. They are not built, not in the sitemap and nothing links to them. When Daniel approves one, set `"hold": false` and rebuild. The links from the other articles appear on their own.
- **Featured images.** Save the photo as `public/assets/img/blog/<slug>.jpg` (or `.webp` or `.png`) and rebuild. The image shows on the article and is added to its structured data.
- **Internal links.** Each article's "Link to" list from the publishing pack is stored in `articles.json`. Where the link wording already sits in the text, it is linked there. Otherwise the link appears in a "Keep reading" block at the end.

## Things to know

**Forms.** Both forms (Become a Member and Contact) post to Formspree (`xkjwekbb`) and send the person to the WhatsApp community link after they submit. To change either one, search for `formspree.io` and `chat.whatsapp.com` in the HTML files.

**Images and videos.** They still load from the old Systeme.io CDN (`d1yei2z3i6k35z.cloudfront.net`). If you close the Systeme.io account, they may stop working. Run `python3 scripts/localize-images.py` on your computer to save all images into `public/assets/img` and update the links. Videos are not downloaded because they are too big for Git. Move them to Cloudflare Stream or R2 before you cancel Systeme.io.

**Page links.** Links use `.html` so the site also works when opened from a folder. Cloudflare Pages automatically shows them as clean URLs like `/about`.

**Editing.** Each page has its own CSS and JS file in `public/assets`. Shared menu and footer markup is repeated in each HTML file, so change it in all six when you edit it.
