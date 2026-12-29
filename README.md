# Cherish and Love

A static display archive based on the December 22, 2026 storefront capture. The 62 routes include Home, Our Story, the blog index, all 13 articles, and 46 product details. No customer data or raw store backups belong in this repository. The theme, content and photographs remain the property of their respective owners. Font licenses are under fonts/.

## Preview and publish

Run `python -m http.server 8000` from the repository and open http://localhost:8000/. For a project-path test, run the same command from its parent and open the repository subdirectory. Publish through **Settings → Pages → Deploy from a branch → main → /(root) → Save**. The expected address is https://callmerick.github.io/cherish-and-love-website/. The empty .nojekyll file keeps the site static. Use a public repository for Pages on GitHub Free. Wait for the Pages build to succeed and check the HTTPS address, a nested product, a blog article, and a nonexistent URL. Run the browser check against the live URL as described below.

## Conversion

Combine the handoff and pages archives in an input folder outside this repository. Place manifest.json, products.json, products.csv and pages/ at that folder's root. Existing originals and CSS in images/ and assets/ inside that input folder are preferred. Missing originals are fetched from the store's public CDN at build time. Python 3.11+ and curl are required. From the repository root run

```sh
python -m pip install beautifulsoup4 lxml pillow playwright
python -m playwright install chromium
python tools/prepare.py ../source
python tools/media.py ../source
python tools/extra.py ../source
python tools/build.py ../source
python tools/check.py ../source
python tools/check.py ../source https://callmerick.github.io/cherish-and-love-website/
```

Set CHROME to an existing Chromium executable if needed. Preserve downloaded inputs for offline builds. The extra step downloads five Google-hosted inline article photos. Those URLs may expire, so keep the committed web copies. Each original image keeps its manifest filename. Still photos get 360, 720 and 1440 pixel WebP versions where resolution permits. GIFs remain animated. Questrial and Merriweather are self-hosted Latin fonts from Fontsource.

The script uses manifest routes, reads the original sections and styles and strips storefront scripts, tracking, forms, payment badges, search, account links and commerce controls. The original section classes and inactive commerce selectors in the theme CSS explain remaining Shopify names. The Python tools reference the old provider to retrieve assets or remove links. The published pages make no requests to that service. Titles come from social metadata or visible headings because the captured title elements were payment SVG labels. Descriptions use the original social summaries.

Home hosts the complete catalog and collection filters. The captured blog index had only six cards, so seven cards use article headings, dates, images and metadata. The original navigation is simplified for this scope. Contact uses email. Policies, collaboration, opt-out and standalone collection routes are outside the selected scope. The malformed blog email was repaired. Both films autoplay muted, loop and play inline. The home film uses 90% of the container width, a maximum height of 800px and centered cover cropping without controls. Our Story uses the full text column and retains native controls, including unmute. The product galleries and founder article retain their still images. To regenerate the two H.264/AAC MP4 files with FFmpeg, run `bash tools/encode-videos.sh /path/to/home-original.mp4 /path/to/story-original.mov`. Keep the originals outside the repository.

## Product updates

Edit the corresponding source HTML under pages/ and its cards in the homepage and collection captures. Keep products.csv and products.json synchronized with the name and USD price. Rebuild, run both checks and inspect sale and compare-at prices. For a new product also add the page and media mappings to manifest.json, a matching collection card and catalog entries, then update explicit expected counts in tools. Commit the generated changes together. Direct edits to generated pages will be replaced on a rebuild.

## Custom domain later

Keep the old hosting active until verification is complete. Do not change MX, SPF, DKIM, DMARC or unrelated records. Check the [official GitHub instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) again at cutover.

1. Verify domain ownership, then set **Settings → Pages → Custom domain** to cherishandlovegifts.com and save. Branch publishing creates CNAME. Pull that commit before updating the repository.
2. Rebuild with `python tools/build.py ../source https://cherishandlovegifts.com/` to update social and canonical URLs, the error page and robots.txt. The sitemap already targets the final domain.
3. Replace only conflicting web records. Set apex A records to 185.199.108.153, 185.199.109.153, 185.199.110.153 and 185.199.111.153. Optional apex AAAA values are 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153 and 2606:50c0:8003::153. Point www via CNAME to callmerick.github.io without the repository path.
4. Allow up to 24 hours for DNS propagation and additional time for certificate issuance. Enable Enforce HTTPS once available. Test both hostnames, deep links, email delivery, 404 handling and the sitemap before retiring the old host.

### Transfer note

The Google-hosted inline image below “Natural Brazil Amethyst” in the globally sourced crystals article was unavailable during the final transfer. A second amethyst image from the same store (images/SEOon_amethyst_centered_543dee33-594e-47eb-89c8-fdc5d202ef0c-1241f494.gif) is used in its place. Running the conversion from the full HTML capture and all five downloaded article images restores the original. The archive has 234 manifest images, four supplemental article photos and the responsive derivatives.
