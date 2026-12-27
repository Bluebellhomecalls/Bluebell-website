# Bluebell Home Calls website

Static website for bluebellhomecalls.co.uk. Deployed from this repository on Render.

## Town and service pages

The pages in `areas/`, `services/` and `thank-you/`, the sitemap, and the "Request a call back" form in `index.html` are built from the words in `scripts/build_pages.py`. Change them there, run `python3 scripts/build_pages.py`, and commit the result.

The form posts to the Bluebell app (`/website-enquiry`), which saves the request under Alerts and emails the office.
