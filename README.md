# Olist Intelligence — Version 4 / Product experience

Complete seven-page static website for VS Code and GitHub Pages. Based on Version 3, retaining the ivory and forest-green palette, horizontal navigation, original Leaflet/OpenStreetMap map with the local SVG fallback, animated turtles and trucks, and the existing customer, review, predictive, simulator and methods pages. No Streamlit, Dash, backend or API keys.

## 1. Preview immediately (Windows)

Extract the ZIP into its own folder, open `olist-intelligence-v4` in VS Code, and open Terminal > New Terminal. Run:

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open http://localhost:8000 and select **Products**. Or double-click `run_website.bat`. Stop the server with Ctrl+C. If port 8000 is busy, stop the old server or use port 8001 and open the corresponding address.

The included preview uses six reported example categories, the 94,113-order reported weight analysis, existing platform-wide historical results and 34 manually curated English paraphrases of actual reviews from the uploaded annotation sample. These review examples are not representative; ratings, category associations and delivery outcomes are unavailable until verified by the local pipeline. No individual customer or order IDs or unredacted review text are included in published data. Product artwork is illustrative, not actual Olist listing photography.

## 2. Unlock the complete category catalogue and routes

From the new V4 folder in VS Code, stop the server (Ctrl+C), then run each command separately:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe python\build_all.py --source "C:\Users\Эврика\Desktop\Brazilian E-Commerce Dataset" --boundaries
```

Change the source path if your original folder is somewhere else. You can also run `setup.bat` to complete the first two commands. The pipeline reads the existing files in place, validates the main report counts (96,470 orders, 93,350 unique customers, 7,826 late orders) and creates `docs/data/local.json`. It does not modify original files or retrain models. `--boundaries` optionally downloads Brazilian state boundaries from IBGE; if this fails, the included Natural Earth outline remains available. Restart the server and refresh with Ctrl+F5. **Run the V4 pipeline even if you generated V3 data; V3 local.json lacks product routes and the expanded metadata.** Do not copy the old scripts over V4.

## 3. New product features

- Catalogue: searchable, sortable, paginated category cards with risk filter; all categories after local export.
- Category deep dive: Overview, Delivery, Reviews and Strategy tabs. Selecting a category updates the linked sections; keyboard arrows work in the tablist.
- Customer voices: curated anonymized real-review paraphrases; filters by category, editorial sentiment, theme, verified stars and delivery outcome; pagination. Select “All curated reviews” to see the broader sample. Some categories will have no curated review examples. The local pipeline uses the sample's normalized text hash and source IDs privately to match the original records; it does not publish those IDs.
- Portfolio: selectable axes, clickable points and legend, minimum order filter, median-based demand/satisfaction quadrants, historical late-rate colours and sales-scaled bubble areas where complete sales values exist. Equal-size points otherwise. Quadrants are descriptive thresholds, not validated business segments.
- Product delivery journey: same map engine as the homepage, category-specific state connections after export, local outline fallback, clickable route inspector, origin/destination and minimum order filters, critical-only filter, animated icons with pause and speed. Approximate capital-to-capital connections are not actual roads or historical GPS tracks.
- Weight explorer: movable slider, animated parcel and reported freight/delivery/negative-rating averages from six weight groups (94,113 orders). This independent report-level analysis does not change with category and is not a causal estimate.
- Product edit: dynamically ranked categories, minimum order threshold, clickable highlights. Missing metrics are omitted from rankings. No product battle (not selected).

## 4. Methodological scope

Main dataset: historical 2016–2018 delivered orders. Product sales exclude freight and are not Olist revenue. Product sales/item counts cover all delivered items of the category, while category delivery outcomes and mean order ratings use single-category orders. Unknown categories are grouped separately. Product routes additionally require a single known seller state and known customer state; totals may be lower than the category order count. The state map uses approximate capital anchors. Rating distributions count review records, whereas negative rating rates use order-average scores <=2. Written coverage counts orders with nonblank messages. Category sentiment is based on existing Gemini-scored written review records, deduplicated by review and order IDs; negative <40, neutral 40–60, positive >60. Themes use Python-compatible patterns from the existing R dictionary, and may overlap; negative share is whole-review sentiment. This extension is not a verified reproduction of the original R theme analysis. No raw texts or IDs are exported. Small samples should be interpreted cautiously.

Reported model metrics are retained because the simple state rule has unresolved tie-breaking differences; individual risk prediction remains unavailable until validated coefficients and preprocessing are exported. Financial simulator uses hypothetical assumptions, not observed profits. No unrelated new feature was added to the other six pages.

## 5. Tests

After installing requirements:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Six automated tests check base counts, routes, model metrics, financial arithmetic, weight group totals and the local export on a small synthetic unit-test fixture. JavaScript syntax and all seven page layouts/interactions were checked in an inline Chromium harness with both the actual bundled aggregates and a synthetic local-export fixture. Synthetic test inputs are not included in public website data. The environment blocked actual HTTP navigation and live map tile requests. Full original Olist data is on your computer, so live tiles, local HTTP serving and real full-data integration still require local validation.

## 6. GitHub Pages (after local validation)

Create a repository, upload the project code and `docs/` (only reviewed public aggregates), then choose Settings > Pages > Deploy from a branch > main > /docs. Keep source data, models, credentials and private data outside the repository. Inspect local.json for any personal information before publication. Verify dataset licence and attribution: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Online map attribution is displayed; comply with https://operations.osmfoundation.org/policies/tiles/. Offline country outline: Natural Earth, https://www.naturalearthdata.com/about/terms-of-use/. Optional state boundaries: IBGE.
