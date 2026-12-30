# Bluebell Home Calls website

Static website for bluebellhomecalls.co.uk. Deployed from this repository on Render.

## Town and service pages

The pages in `areas/`, `services/` and `thank-you/`, the sitemap, and the "Request a call back" form in `index.html` are built from the words in `scripts/build_pages.py`. Change them there, run `python3 scripts/build_pages.py`, and commit the result.

The form posts to the Bluebell app (`/website-enquiry`), which saves the request under Alerts and emails the office.

## Short links for posts and profiles

`/fb`, `/fbgroup`, `/fbpage` and `/ig` go straight to the home page with tags, so Google Analytics can tell a visit from our Facebook posts, Facebook groups, Facebook page button or Instagram profile apart from the paid ads. They are listed in `SHORT` in `scripts/build_pages.py`.

## WhatsApp button for Facebook and Instagram visitors

`js/whatsapp.js` runs on every page. When someone arrives from Facebook or Instagram (`utm_source` is fb, facebook, ig or instagram), the WhatsApp buttons open with "Hey, I saw you on Facebook" or "Instagram" already typed. It carries this between pages as `?from=` in the address and stores nothing on the visitor's device.
