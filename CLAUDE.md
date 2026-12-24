# India CPI inflation dashboard: handover

Read this before changing anything. It holds the purpose, decisions, formulas and setup of this project, so that work can continue without the original conversation. Status is as of 24 December 2026.

This repository is public. Never add passwords, email addresses, Firebase User UIDs or internal documents to it, including to this file.

## What this is

A one-page dashboard of India's consumer price inflation. Anyone with the link can view it. Approved people update it about once a month by uploading an Excel workbook on the page itself, and every viewer then sees the new figures.

- Site: https://skantbksc.github.io/cpi-dashboard/
- Hosting: GitHub Pages, from the root of `main`. A push to `main` goes live after a few minutes.
- Data: Google Firestore (Firebase project `cpi-dashboard-9e65f`), on the free Spark plan.

**This GitHub version is the one to work on.** Two earlier copies exist outside this repository: one hosted on Claude and one standalone HTML file that keeps uploads in a single browser. They do not share data or code changes with this one. Bring nothing over from them without comparing first.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole dashboard: styles, page, script and a built-in copy of the first data. This is the source. Edit it directly; there is no build step. |
| `xlsx.js` | SheetJS 0.18.5 (the `xlsx.full.min.js` build), unmodified. It loads only when someone uploads or downloads an Excel file. Keep the name and location. |
| `pptxgen.js` | PptxGenJS 4.0.1 (the `pptxgen.bundle.js` build), unmodified. It loads only when someone downloads a CPI review. Keep the name and location. |
| `CLAUDE.md` | This file. |

The built-in data is one very long line, `<script type="application/json" id="seed">`. Avoid printing that line in full.

## What the page shows

Tabs, in order:

1. **Inflation, y-o-y:** a rolling ticker, the headline figure, then three sections.
   - Ticker: headline, fuel, core and core ex precious metals for the present month, with the change from the previous month. This tab only. It pauses on hover or with its button, and stands still for people whose device is set to reduce motion.
   - Major components: tiles for food and beverages, fuel, core, and core ex precious metals, each with present and previous inflation.
   - Divisions: a dumbbell chart for the latest two months, sorted from highest to lowest in the latest month. Latest is orange, older is grey.
   - Groups: small sparklines, each on its own scale, because there are too many for full charts.
2. **Momentum, m-o-m:** the same layout, using month-on-month change.
3. **Contributions, %:** one view in percentage points that add up to headline y-o-y inflation, and one in shares that add up to 100%. Directly below them, two **diffusion** charts for the same months, headline and core: the weight of items whose annualised momentum is below 2%, 2–4%, 4–6% and above 6%, with the share above 4% over each bar.
4. **Definitions**

The first three tabs end with **Find an item**: a search box with a dropdown of every item in the workbook. It shows the chosen item's y-o-y inflation, m-o-m momentum or contribution, depending on the tab, for the present and previous month with a 12-month trend. The choice is kept when switching tabs. Item contributions show three decimals because most are very small. It is a single block (`#find`) that the script moves to the end of the open tab.

There is also a month picker, "Download data" and "Download CPI review" buttons on the first three tabs, a dark/white theme switch (dark by default, remembered per browser), "Choose Excel file…" at the top right, and "Saved versions" under the title.

## The CPI review PowerPoint

"Download CPI review" makes an editable seven-slide PowerPoint in the browser for the chosen month: cover, highlights, trends and contributions, diffusion, divisions, food, and non-food. Tables and charts are real PowerPoint objects. The owner asked for it, modelled on their own monthly review.

- Figures come from `reviewFacts`, sentences from `reviewText`, and slides from `reviewDeck`. This standard text follows fixed rules, so it cannot explain causes such as weather or policy.
- Momentum and base effect in basis points: momentum is headline m-o-m in the month, and base effect is the change in y-o-y inflation minus momentum. Together they equal the change in y-o-y inflation.
- The tolerance band is 2 to 6 per cent (`BAND`). Update it if the target changes.
- The pop-up has three optional fields: prepared by (remembered in that browser), projected headline inflation, and where the projection is from. None is saved to the database or sent to Gemini. No organisation name is built in, because the page is public.
- **Reviewed text, written once and used by everyone.** The owner asked for less mechanical wording with Gemini, at no cost, without every visitor using up the free limit. So one person with an update login opens "Write or edit the text", drafts it with Gemini or edits it by hand, and presses "Save for everyone". Each later download for that month uses the saved text and never calls Gemini. With no saved text, or if Gemini fails, the standard text is used.
  - Saved text lives in `cpiReviews/{month}-{code}`. The code is made from the printed figures the text rests on (`printOf`). If an upload or restore changes that month's figures, the code no longer matches and the text is not used. Adding a later month does not affect it. Changing `draftFacts` changes every code, so saved text would have to be written again. The diffusion shares (`X`) are left out of the code on purpose. Text saved before the diffusion slide existed still works, and that slide then has the standard text.
  - The model never types a figure. It writes marks such as `{vegetables.m}` and the page fills in the calculated value (`draftFacts`, `draftPrompt`, `fill`).
  - `checkBullet` rejects typed digits, unknown marks, a figure without its series name, a wrong direction, swapped months, a wrong position against the tolerance band, sums, forecasts and causes. If one bullet fails, that slide keeps the standard text. The checks cannot catch every mistake, so the text must be read before it is saved. Text edited by hand is not checked.
  - Gemini runs through Firebase AI Logic with the Gemini Developer API on the Spark plan. Do not link billing: usage would then be charged. On the free tier Google may use what is sent to improve its products, so send only the CPI figures.
  - The page checks that the account may save before it calls Gemini. In Firebase, "authenticated-users mode" for AI Logic and turning off sign-up enforce this. App Check with reCAPTCHA Enterprise must be enforced for **Firebase AI Logic only**. Do not enforce it for Cloud Firestore: the page reads Firestore without App Check, so the dashboard would stop loading new data.
  - `FIREBASE_APP_ID` and `RECAPTCHA_KEY` near the top of the script are public. While either is empty, only the Gemini button is hidden.
  - `AI_MODELS` lists two free models, both set to light thinking (`LOW`). The first version used a model that thinks at the highest level by default, which was slow. The second model is tried once if the first is slow, busy, over its limit or retired. Google retires models often. `why` turns errors into plain messages.
  - The Firebase libraries load from Google only when someone presses the Gemini button.
- A month can be chosen only if its year-earlier month holds real indices. See open point 1.

## How the figures are calculated

Everything is computed in the browser from item-level indices (base 2024 = 100) and the workbook's all-India weights. Parts of the basket are picked by the start of the `itemcode`.

| Measure | Items |
|---|---|
| Headline | all items |
| Food and beverages | `01.` |
| Fuel | `04.5.` (electricity, gas and other fuels) plus `07.2.2.` (fuels and lubricants for personal transport equipment) |
| Core | everything except food and beverages and fuel |
| Core ex precious metals | core without `13.2.1.1.1.01` (gold) and `13.2.1.1.1.02` (silver) |

The owner specified the fuel, core and core ex precious metals definitions. Do not change them without asking. The gold item in the data also includes diamond and platinum jewellery.

With `w` the item weight and `I(t)` the item index in month `t`:

- Index of a part: `sum(w × I(t)) / sum(w)`
- y-o-y: `index(t) / index(t−12) − 1`, in %
- m-o-m: `index(t) / index(t−1) − 1`, in %, not seasonally adjusted
- Contribution of a part, in points: `sum over the part of w × (I(t) − I(t−12)) / sum over all items of w × I(t−12) × 100`
- Diffusion (`spread`): each item's m-o-m change times 12, not compounded, sorted into the four brackets and added up by weight. Core shares are of the basket excluding food and fuel. The owner supplied reference charts for Oct and Nov 2025 and 2026: both 2025 months match exactly at one decimal, and 2026 matches within about 1 point, because a few items sit right at a bracket edge. Compounding does not match 2025.
- Share: contribution / headline inflation × 100. It is left blank when headline inflation is very close to zero.

The four parts on the contributions tab are food and beverages, fuel, core ex precious metals, and gold and silver. The last two together make core.

**Reference values for checking a change (first data, Nov 2026, y-o-y):** headline 6.17%, food and beverages 8.64%, fuel 5.87%, core 4.51%, core ex precious metals 4.15%. Headline for Oct 2026 is 6.09%.

These were checked with separate calculations in Python, and against the official MoSPI release for Nov 2026: headline, divisions and groups matched within 0.01, with one exception below.

## The Excel workbook

One row per item and one column per month. The header row must be within the first 10 rows of a sheet.

- Required columns: `itemcode`, `itemname`, `shareinallindia`, and month columns whose headings are dates, such as 01-12-2026.
- Used if present: `divisionname`, `groupname`.
- The first data has 358 items, from Jan 2024 to Nov 2026.

The page refuses a file with missing or repeated item codes, missing weights, missing index values, weights that do not add up to about 100, or food, fuel, gold or silver items that cannot be found under their usual codes.

Months in the file are added or replaced. Saved months that are not in the file are kept, but only if the list of items is the same; otherwise the file must contain every month. Before saving, the page shows what will change. A file that changes nothing is not saved.

## How data is stored

The page calls the Firestore and Firebase sign-in web addresses with `fetch`. It does not use the Firebase library, which keeps it fast.

| Document | Contents |
|---|---|
| `cpi/current` | `version`: the id of the version everyone sees |
| `cpiVersions/{id}` | `file`, `first`, `last`, `savedAt` |
| `cpiReviews/{month}-{code}` | `text`: the reviewed review text as JSON, `savedAt` |
| `cpiData/{id}` | `json`: a text copy of `{items: [{c, n, w}], names, months: {"YYYY-MM": [index per item, in item order]}}` |

- Every upload is a new version. Versions are never changed or deleted. Restoring only changes `cpi/current`.
- A save writes all its documents in one commit, so it fully succeeds or does nothing.
- If the saved data changed after a person chose their file, the save is refused and they choose the file again. This stops two people overwriting each other.
- The first save also stores the built-in data as version `v0-original`, so it can be restored.
- One document can hold up to 1 MiB, and the rules stop just below that. Each version is a small fraction of it today and grows a little every month.

**Loading:** the page draws at once from the last data this browser saw (localStorage `cpi-data`) or the built-in data, then asks Firestore for anything newer. If the database does not answer, it keeps showing those figures with a warning, retries, and blocks uploads. Keep this behaviour: quick loading was a specific request.

`FIREBASE_PROJECT` and `FIREBASE_KEY` near the top of the script are meant to be public. They only identify the project. Protection comes from the rules below. GitHub may still raise a secret-scanning alert about the key.

## Who can upload

Uploading and restoring need an email and password account created in the Firebase console, **and** that account's User UID listed in the Firestore rules. Being signed in is not enough, because Firebase can allow strangers to register themselves.

To add someone who only uploads the monthly file (they need neither GitHub nor Claude), the Firebase project owner should:

1. Add them under **Authentication > Users** and copy their User UID.
2. Add the UID to the list in **Firestore > Rules**, in quotes and separated by a comma, then publish.

The rules, with the UID list left out. **Do not publish this text as it is:** it would lock out everyone who can upload now. Copy the live UID list from the console first.

```
rules_version = '2';

// India CPI dashboard. Anyone can view. Only the accounts listed below can save or restore.
service cloud.firestore {
  match /databases/{database}/documents {

    function isUploader() {
      return request.auth != null && request.auth.uid in [
        'PASTE-USER-UID-HERE'
      ];
    }

    // One entry per upload. Entries can be added but never changed or deleted.
    match /cpiVersions/{id} {
      allow read: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.keys().hasAll(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.file is string && request.resource.data.file.size() <= 120
        && request.resource.data.first.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.last.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.savedAt == request.time
        && existsAfter(/databases/$(database)/documents/cpiData/$(id));
    }

    // The figures for each upload.
    match /cpiData/{id} {
      allow get: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['json'])
        && request.resource.data.json is string
        && request.resource.data.json.size() < 1000000;
    }

    // Which upload the dashboard shows now.
    match /cpi/current {
      allow get: if true;
      allow create, update: if isUploader()
        && request.resource.data.keys().hasOnly(['version'])
        && existsAfter(/databases/$(database)/documents/cpiVersions/$(request.resource.data.version));
    }

    // Reviewed text for the CPI review download, one entry per month and set of figures.
    match /cpiReviews/{id} {
      allow get: if true;
      allow list: if isUploader();
      allow create, update: if isUploader()
        && id.matches('^[0-9]{4}-[0-9]{2}-[0-9a-z]{1,12}$')
        && request.resource.data.keys().hasOnly(['text', 'savedAt'])
        && request.resource.data.text is string
        && request.resource.data.text.size() < 20000
        && request.resource.data.savedAt == request.time;
    }
  }
}
```

## Design decisions to keep

- Rising inflation is red and falling inflation is green. The owner asked for this.
- Dark panels with a blue accent, Inter and IBM Plex Mono fonts, plus a white theme. Check every change in both themes.
- No data table tab and no "Update data" tab. The owner had both removed in favour of the download button and the upload button at the top right. The upload preview, messages and saved versions open in a pop-up panel.
- The layout must work at phone width (about 380px) without sideways scrolling.
- Firestore was chosen over Supabase because the data changes only once a month and free Supabase projects pause when idle.
- Text from workbooks or the database is always added with `textContent`, never as HTML. Keep it that way.

## Open points

1. **2024 holds placeholders, not real indices.** In the first data every item is exactly 100 in all 12 months of 2024. Anything compared with such a month is not a real figure: before this was hidden, the dashboard gave 4.10% y-o-y for Dec 2025, and the official figure was 1.33%. The owner chose to hide these figures (24 December 2026). So y-o-y, contributions and the CPI review start from January 2026, and momentum starts from February 2025, on screen and in downloads. `flat` finds the placeholder months and `real` blocks the comparisons. If a workbook with real 2024 indices is uploaded, the hidden months appear without a code change.
2. **Beverages differ from the official release.** For Nov 2026 the dashboard gives 1.28% y-o-y for the Beverages group and MoSPI gives 1.18%. The Nov 2026 index is the same in both (104.79), so the workbook's Nov 2025 beverage values are the likely cause. The owner has been told and has not decided what to do.
3. **Safari has not been tested.** Tests used Chrome.

A save and a restore have both worked on the live database (23 December 2026). It then held two versions, with the one up to Nov 2026 in use.

## Working on it

- To run it locally, serve the folder with `python3 -m http.server` and open the address it prints. A local copy still talks to the **live** database, so a save there changes what everyone sees.
- To test saving safely, use the Firebase emulators for Auth and Firestore with a made-up project id, and send the page's calls to `firestore.googleapis.com` and `identitytoolkit.googleapis.com` to the emulators, for example with Playwright request routing. Never test saves on the live project without the owner's agreement.
- After a change, check: the reference values above; all four tabs; both themes; phone width; a valid upload, a faulty file, a wrong password, an account not in the rules, and a restore; and the page with the database unreachable.
- If you change the shape of the stored data, old versions must still open, and the rules may need the same change.
- Work on a branch and open a pull request, because `main` is the live site.

Useful places in the script: `flat` and `real` (placeholder months), `food`, `fuel`, `metal`, `core` and `BASKETS` (definitions), `parse` and `merge` (workbook), `infl` and `contrib` (calculations), `tiles` and `contributions` (drawing), `itemTile` and `matches` (item search), `ticker`, `save`, `restore` and `commit` (storage), `refresh` (loading), `sheet` (data downloads), `reviewFacts`, `reviewText`, `reviewDeck`, `writeDraft`, `savedReview` and `askGemini` (PowerPoint).
