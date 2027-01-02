# India CPI inflation dashboard: handover

Read this before changing anything. It holds the purpose, decisions, formulas and setup of this project, so that work can continue without the original conversation. Status is as of 27 December 2026.

This repository is public. Never add passwords, email addresses, Firebase User UIDs or internal documents to it, including to this file.

## What this is

A dashboard of India's consumer price inflation, with further pages for wholesale prices (WPI), producer prices (PPI) and retail food prices (DOCA). Anyone with the link can view it. Approved people update it about once a month by uploading an Excel workbook on the page itself, and every viewer then sees the new figures.

- Site: https://skantbksc.github.io/cpi-dashboard/
- Hosting: GitHub Pages, from the root of the branch chosen in Settings > Pages. A push to that branch goes live after a few minutes. The owner wants this to be `main` (25 December 2026). It was `skant` on 24 December, so check the setting before relying on it. The news workflow always runs from `main`.
- Data: Google Firestore (Firebase project `cpi-dashboard-9e65f`), on the free Spark plan.

**This GitHub version is the one to work on.** Two earlier copies exist outside this repository: one hosted on Claude and one standalone HTML file that keeps uploads in a single browser. They do not share data or code changes with this one. Bring nothing over from them without comparing first.

## Files

| File | What it is |
|---|---|
| `index.html` | The CPI page, which is the home page: styles, page, script and a built-in copy of the first data. This is the source. Edit it directly; there is no build step. |
| `xlsx.js` | SheetJS 0.18.5 (the `xlsx.full.min.js` build), unmodified. It loads only when someone uploads or downloads an Excel file. Keep the name and location. |
| `pptxgen.js` | PptxGenJS 4.0.1 (the `pptxgen.bundle.js` build), unmodified. It loads only when someone downloads a CPI review. Keep the name and location. |
| `.github/news.py`, `.github/workflows/news.yml` | Collect the headlines for the News panel. See "The News panel". |
| `cpi2012.json`, `.github/old_series.py` | 2012-base indices of the items both baskets have, and the script that made the file. See "The long history of items". |
| `wpi.html`, `wpi.json` | The WPI page and the data that comes with it. See "The WPI page". |
| `ppi.html`, `ppi.json` | The PPI page and the data that comes with it. See "The PPI page". |
| `doca.html` | The retail prices page. It holds no prices. See "The retail prices page". |
| `CLAUDE.md` | This file. |

The built-in data is one very long line, `<script type="application/json" id="seed">`. Avoid printing that line in full.

## What the page shows

A **News** button in the top bar, beside the theme button, opens a panel of headlines from Indian dailies about inflation and the prices that drive it, with their publication dates. Each opens in a new tab. The panel is on the right, and on a phone it slides up from the bottom, where the button is only an icon. An orange dot on the button shows when this browser has not yet shown some of the headlines.

Tabs, in order:

1. **Inflation, y-o-y:** the headline figure, then four sections. The headline line is taller (140 pixels, `tall` in `spark`) than the others, because the owner found it too straight at 64. They chose it without a figure for each month, and then the same height and zero line (`ZERO`) for inflation and momentum on the CPI, WPI and PPI pages (1 January 2027). `spark` is the same in the three files, so change them together.
   - Major components: tiles for food and beverages, fuel, core, and core ex precious metals, each with present and previous inflation.
   - Diffusion: two charts, headline and core, at first for up to 12 months. Past 14 months the figures on the bars are left out. They show the weight of items whose y-o-y inflation is below 2%, 2–4%, 4–6% and above 6%, with the share above 4% over each bar. They were on the contributions tab until the owner moved them here (26 December 2026), because they show how widespread inflation is, not what adds up to it.
   - Divisions: a dumbbell chart for the latest two months, sorted from highest to lowest in the later month. The later is orange, the earlier grey. On this tab its calendar chooses any two months to compare, and "Previous month" goes back to the default.
   - Groups: small sparklines, each on its own scale, because there are too many for full charts. The number and arrow beside each line are for the last month of the section's period. The download icon at the right opens the choice of level: division, group or class (`levelBook`). The file covers all divisions, with the figures of the open tab, the indices behind them, and a note. The owner asked for this in place of an icon on each division, and left out item level (26 December 2026).
   - **Calendars** (`picker`; the owner asked for them on this tab and the next, 27 December 2026, linked to both the charts and the Excel files): Major components, Diffusion and Group trends each have a period of their own, at first 1Y ending in the month picked at the top. It sets the section's charts and its download, including the last month in the Excel chart. The large figures on the tiles stay on the month picked at the top; only their lines follow the period. The headline line follows Major components, whose file includes headline. The periods are kept when switching tabs, not after a reload.
2. **Momentum, m-o-m:** the same layout, using month-on-month change, without the diffusion charts, which are about y-o-y inflation. Momentum by division is a heatmap (`drawHeat`), which the owner chose in place of the dumbbell (27 December 2026): headline and the divisions in rows, months in columns, at first 1Y ending in the month picked at the top, with a calendar of its own. Its colours are those of all momentum heatmaps (see below), with the key above the chart (`drawKey`). Cells show two decimals, one on a phone, where 12 months fit without sideways scrolling, and none when they are too narrow; a tap or hover gives the exact figure. Its download icon, which the owner asked for (27 December 2026), saves the same rows and months in the same colours, with the indices on a second sheet. `shade` adds the colours to the Excel file. An earlier version with bars and a "Previous month" or "Same month last year" choice is in commit c1a2e3b. A clear dotted line marks zero (`ZERO`), as the owner agreed (27 December 2026): with a "0" beside it on the headline and major components lines, and on the group lines only where one crosses zero, because each has its own scale. On 1 January 2027 the owner asked for it on the headline and major components lines of the inflation tab too. The group lines there keep their faint line.
   - **Cumulative** (the owner, 1 January 2027): each section of this tab has a switch of its own (`flip`), off at first, and with it off nothing differs from before. The one on Major components also sets the headline, like its calendar. The heatmap of Find a sub-group (WPI) and Find a group (PPI) has the same switch, in the momentum view only.
     - A figure is the change in the index since the month before the period's first month (`soFar`), which is what the monthly changes compound to, not their sum. So over 12 months it equals y-o-y inflation.
     - With it on, the large figures on the tiles are for the whole period, ending in the calendar's last month, with that month's own momentum below. The cells show the cumulative figure, and their colour is its rate for a full year (`yearly`, `hue`, `CUMSAY`) on the y-o-y scale (`TINTS`), which the owner agreed to (1 January 2027), because 1.5% in 3 months looked mild although it is about 6% a year. A tap or hover gives that rate. Each cell's months are in `age`, and in Excel each number of months has its own colour steps (`ages` in `bandRules`). The Excel files and the picture follow the switch.
     - In Find a class the build-up starts again at the dotted line, because the 2012 and 2024 series are not joined (`oldSoFar`). An item with no index in the month before the period starts from its first month with one.
3. **Contributions, %:** one view in percentage points that add up to headline y-o-y inflation, and one in shares that add up to 100%.
4. **Definitions**

Retail prices were a fifth tab until 1 January 2027, when Shubham asked for a page of their own.

The first three tabs end with **Find a class**: a search box with a dropdown of the 92 classes. The owner asked for it in place of "Find an item" (31 December 2026): a reader enters a class name and sees every item in that class.

- The class opens as a heatmap (`drawClass`, `classShapes`): the class on top, a row for each item from the largest weight to the smallest, and a column for each month. The owner asked for this order on all three pages (1 January 2027). Before that the items ran from the highest to the lowest figure in the last month. Typing an item's name lists the class that holds it. The period, the two download icons, the colours and the long history work as described below for one item. The class row has no figures from the 2012 series. The colour scale of momentum and contributions is set for the whole class, from its items only.
- **Sub-classes** (the owner, 1 January 2027, because some classes have many items): 20 classes have buttons for their sub-classes, and the reader can choose any number (`subsOf`, `drawSubs`, `pickSubs`). With none chosen, the sub-classes are rows under the class, above all the items. With some chosen, only these are shown, each followed by its own items. Selecting a sub-class row chooses it. The choice is kept when switching tabs or opening an item, and ends with the class. The Excel file and the picture follow it, and the file has a sub-class column. No buttons appear where a class has one sub-class or each sub-class has one item, because they would only repeat the other rows.
  - A sub-class is the first four parts of the item code. The workbook has no names for them, so `SUBS` holds MoSPI's names, from `https://api.mospi.gov.in/api/cpi/getCPIData?base_year=2024` (1 January 2027). For November 2026, 158 of the 162 match MoSPI's y-o-y inflation within 0.01. The other four are beverages: see open point 2.
- Selecting an item opens its own heatmap, which is the former "Find an item" chart, with a button back to the class. It was kept so that the long history stays within reach. The combined "(all)" entries are links under the chart ("Taken together"), on every class that holds one of their items.
- About half of the classes hold one item. They show that item's heatmap at once.
- The line under each heading names the levels above with a label, such as "Group: ... Division: ..." (`placed`; on the WPI page also Sub-group and Major group). The owner agreed to this on 31 December 2026, after reading the bare names under Solid fuels as saying that electricity was counted in it.

**Colours of all momentum heatmaps** (CPI, WPI and PPI; the owner, 31 December 2026): the brackets of y-o-y inflation divided by 12, so 2, 4 and 6% a year become 0.17, 0.33 and 0.50% a month. The owner asked for darker reds for rises far above 0.5%, so the red darkens up to 5%. Falls have a darker green, with a clear step at zero, so that a fall does not look like a small rise. The first colours looked too dark to the owner, who asked for some transparency (1 January 2027). `MOMS` therefore has solid, paler versions of them, the same in both themes, because real transparency would darken them further on the dark theme. `MOMS` has the scale, `MOMK` the points on the key, `momKey` draws the key at equal steps, and `MOMSAY` is the explanation. The scale is the same for every item. In Excel the colours are narrow steps (`bandRules`, with the steps in `MOMX`), because an Excel colour scale holds only three colours. On 1 January 2027 the owner asked for the same thresholds and colours throughout, so all y-o-y heatmaps on the three pages also share one scale: `TINTS` on the page, `YOYX` for Excel and `YOYSAY` for the explanation. These parts are in `index.html`, `wpi.html` and `ppi.html`, so change them together. The retail prices page has its own colours.

The rest of this part is about the chart of one item. It shows the item's y-o-y inflation, m-o-m momentum or contribution, depending on the tab, as a heatmap: a row for each year, newest first, and a column for each month. The owner asked for the search on 26 December 2026, and for a heatmap in place of its bar chart on 28 December 2026 (the bars are in commit c3d48e4). On the inflation tab the cells use one smooth scale (`TINTS`, `tint`) blended from the four colours of the diffusion charts, the same for every item. The owner asked for those colours because many cells were red before, although India's tolerance band is 2–6%, and then for a gradation in place of four flat colours (28 December 2026). 1, 3, 5 and 7% have the four colours, so 2 and 6% lie halfway between two, and 4% has a yellow. It darkens down to −4% and up to 12%, and stops there. The owner had the four colours (`BANDS`) softened on 1 January 2027, here, on the diffusion charts and in their Excel file, to match the momentum heatmaps. On the momentum tab the colours are those of all momentum heatmaps (see below). On the contributions tab, red is a rise and green a fall, and the strongest colour stands for a size set for each item (`capOf`): about four in five of its figures, over the whole series, are below it. A key under the chart shows the colours. The owner had the present and previous figures above the chart removed the same day, so do not put them back. The class and the opened item are kept when switching tabs. Item contributions show three decimals because most are very small. It is a single block (`#find`) that the script moves to the end of the open tab.

- The chart starts with up to 12 months ending in the month picked at the top. The reader can choose 6 months, 1, 3, 5 or 10 years, or all, or press the calendar button and apply a start and an end month (`picker`). The owner asked for the calendar, from a picture (27 December 2026). It offers months, not days, because the data is monthly. 6M, 1Y and All are always offered, and longer choices once the data is longer than them. Months before the first real figure cannot be chosen. For most items the earlier figures come from the 2012-base series: see "The long history of items".
- Two subtle line icons above the chart, at the right, download the data (Excel) and the chart (PNG). The owner asked for icons in place of buttons (26 December 2026). Both are for the item, measure and months in the chart. The PNG is always on white, for reports and slides. `heatShapes` lays out both the chart on the page and the PNG, so they stay alike.

Each section on the first three tabs has an "i" button beside its heading that holds its explanation, as on the retail prices page. The owner asked for this (26 December 2026), so do not put explanations back under the headings. The texts are in `about`; those that name a month or a figure are written when the tab is drawn.

There is also a month picker and a "Download CPI review" button on the first three tabs, a dark/white theme switch (dark by default, remembered per browser), "Choose Excel file…" at the top right, and "Saved versions" under the title. The owner had the "Download data" button beside the month picker removed (27 December 2026), because Group trends has its own download. Instead, the same subtle icon as on Group trends sits at the right of six headings and saves an Excel file (`BOOKS`, written by `saveBook`), in one tap except for the last two. The files for major components, diffusion and momentum by division cover the section's period, and the one for "What adds up to headline inflation" every month with real figures. For contributions by division and by group, the icon opens a panel that asks for the months of the file (`filePicker`), at first 1Y, and each section keeps its own choice. Those sections show only the month picked at the top, which now stands beside the heading. The panel replaced a calendar beside the heading that looked as if it set the figures, which confused the owner (28 December 2026).

- Major components: headline and the four components, with weights and indices, for the open tab's measure.
- Diffusion: the four brackets and the share above 4%, for headline and core.
- Momentum by division, on the momentum tab only: headline and every division, as in the heatmap.
- "What adds up to headline inflation": contributions in points and shares for headline and the major components only.
- "Contributions by division": the same for the divisions, with headline as the total (27 December 2026).
- "Contributions by group": the same for the groups only, each with its division named, and headline as the total. The owner had divisions and groups moved out of the major components file, and then asked for this one at group level (27 December 2026).

Three of these files open on a sheet named "Chart", with editable Excel charts and the cells they follow (27 and 28 December 2026). For the first two, the owner gave a picture of each and asked for that format strictly, so keep the titles (with "a." and "b."), names, order, colours and layout.

- Major components, on the inflation tab only (`compsChart`): bars for the last month of the section's period, which starts as the month picked at the top, and the month before. January 2026 has one bar each, because December 2025 is not a real figure.
- Contributions (`partsChart`): stacked columns for food, fuel and core, with a line for headline. It covers the six months ending in the month picked, or fewer where there are not that many real figures. The owner's picture had April to November 2026, and the owner then asked for the latest six (27 December 2026).
- Diffusion (`diffChart`): two charts, headline and core, one below the other, for the months in the section's period. The owner asked for them (28 December 2026). They look like the charts on the page, and past 14 months the figures are left out, as there. The share above 4% over each bar is the label of an unseen line on a second, invisible axis with a very long scale, so that every label sits level. Labels tied to single cells, literal values and a deleted second axis were tried, and LibreOffice got each of them wrong.
- SheetJS cannot write charts. `chartXml` writes the chart and `addChart` puts it into the finished file. The chart's figures are not rounded first, so a label can differ by 0.1 from rounding the two-decimal figure on the page: 4.148 is 4.1 on the chart and 4.15 on the page.
- All text in these charts is in Arial, as the owner asked (27 December 2026).
- Do not set right alignment on the category axis (`algn` or `lblAlgn`). With it, Excel on the owner's Mac drew every name about half a category below its bars, which LibreOffice did not show. The shorter lines of each name start with fixed spaces instead, so that they end level at the axis. LibreOffice ignores those spaces. The owner confirmed in Excel that the names now line up (27 December 2026).

## The long history of items

The owner asked for a long series of y-o-y inflation and m-o-m momentum for the items common to the 2012 and 2024 baskets, in Find an item, now Find a class, on the first two tabs (28 December 2026). Inflation goes back to January 2015 and momentum to February 2014, the earliest that MoSPI's item indices allow (Footwear (all) goes a year further back). The contributions tab has no long history.

- **The two series are never joined or scaled.** Every figure compares two months of the same series. The saved 2024-base data is used wherever it has real figures, and the 2012 base before that: inflation up to December 2025 and momentum up to January 2025. So no figure that the page showed before has changed. A dotted line between the cells marks the change on the chart and the PNG, and the Excel file names the series behind each figure.
- **The level can shift at the line**, because the series differ in weights, markets and sometimes what an item covers. Gold is the clearest case: 68.7% in December 2025 on the 2012 base (gold), and 46.8% in January 2026 on the 2024 base (gold, diamond and platinum jewellery).
- **Which items are common:** 200 of the 358 match one to one, with 77% of the weight. With the combined ones below, long history covers 249 items and 90% of the weight. MoSPI was not found to publish a list, so `SAME` in `old_series.py` was made by hand from the item names. Clearly widened items (such as gutka) are left out, and so are "Other ..." items, because their contents depend on the rest of the list. House rent is included, although MoSPI changed how it is measured.
- **Footwear (all)**, just before the footwear items in the list, is all footwear taken together (28 December 2026). The owner asked why footwear was not matched and agreed to this. The 2012 base divides it by material and the 2024 base by wearer, so single items cannot be matched. The figures use MoSPI's 2012-base Footwear subgroup index, which starts in January 2013, so inflation goes back to January 2014 and momentum to February 2013. Its April and May 2020 values are MoSPI's estimates. From the 2024 base it is group `03.2`, weighted as usual. `WHOLE` in `index.html` and in `old_series.py` list such entries, and `choices` adds them to the items that can be opened. It is only in Find a class, so nothing is counted twice.
- **Other split or merged items** (28 December 2026, all 21 approved by the owner): 17 combined entries whose names end in "(all)", such as wheat and atta, bus and tram fares, and tuition fees, and 4 present items that two 2012 items were merged into (besan and gram products, dhoti/lungi, school uniforms, clothing materials). `JOINED` in `old_series.py` has the 2012 items and `WHOLE` in `index.html` the 2024 ones. Where two 2012 items are added up, the weights are from Annexure III of MoSPI's "CPI: Changes in the Revised Series". With them, the pulses, clothing, transport and household subgroups come out within 0.14 of MoSPI's own indices. Bags and suitcases are left out, because the two series moved in opposite directions in 2025.
- **Wheat and atta** keeps the PDS part at its 2012 weight throughout. MoSPI's own cereals index gives PDS grain almost no weight from 2023, when it became free. Without the PDS part, inflation would differ by up to 0.84 points (December 2023).
- **The line under the chart** (`splitText`) names the 2012 and 2024 items that were combined. The owner wanted it there, not behind an "i" button or in a list (28 December 2026). It is also on the PNG.
- **Gaps:** MoSPI published no item indices for March to May 2020. It left item inflation blank for March to June 2021; the page can work out June 2021, because both indices exist. Seasonal items have no index outside their season.
- **Source:** `https://api.mospi.gov.in/api/cpi/getItemIndex?base_year=2012`, all India, rural plus urban. The series ended in December 2025, so the file does not need updating. Inflation worked out from these indices equals MoSPI's own item inflation in all 36,748 cases (28 December 2026).
- The file (about 53 KB compressed) loads only when an item is chosen on the first two tabs, so the page opens as fast as before. Without it, the chart shows the 2024-base figures and a message.
- If a workbook with real 2024 indices is uploaded, its figures replace the 2012-base ones for those months without a code change.

## The retail prices page

`doca.html`, the DOCA link in the switch. Retail prices were a tab of the CPI page from 24 December 2026, at the request of Shubham, who is growing this into a wider price dashboard. On 1 January 2027 Shubham asked for a page like WPI and PPI, and approved it for all branches the same day. The file holds **no prices**: the page stays empty until someone uploads the workbook. Do not add prices to this public repository without asking.

It covers 41 items and has two views:

- **History:** how prices moved over time. One set of choices (day, week or month; one calendar month over the years; momentum, cumulative momentum, change on a year earlier or price; start and end) sets the chart and the table below it. Up to four items can be compared. With one item, the monthly chart can switch to a year-by-month table.
- **CPI comparison:** the same items in CPI and DOCA. See below.

**"Compare two dates" is gone.** Shubham said it added nothing new and asked for its information inside History (1 January 2027). So the table has a "Start to end" column, a switch to "Same dates in earlier years" with both prices, "Largest changes", "Largest change first", and quick choices such as "Since March". Every figure equalled the old view. Nothing on this page should repeat something else on it (Shubham, 24 December 2026).

- **Cumulative** (Shubham, 2 January 2027) is a choice under "Show" in both views, right after Momentum, and "Show" comes first among the controls. Shubham chose this over the switch of the CPI page, for this page only. An earlier version that started again every April was replaced the same day: the figure follows the period chosen.
  - As on the CPI page, a figure is the change since the month (week, day) before the period starts (`base`, `baseOf`), so 12 months equal the change on a year earlier. An item with no price then starts from its first one, and its row says from when.
  - In History it replaced "Change since start", which differed only by one month. The quick choices start one month later than for momentum (`quickOf`), and "Since March" becomes "Since April".
  - In the CPI comparison (`build`) both sources start again after January 2025, because the two CPI series are not joined, and so always cover the same months. A total in the 2012 series keeps the same items over the whole period: those with both figures in the first and last month.
  - "Months shown" is hidden for it, because a running total needs every month.
- **Colours** (`tintCell`, `colourKey`; Shubham, 2 January 2027): one rule in both views. A rise is red, a fall is green, a bigger change is stronger, and the text has one colour. Changes over a month, week or day are strongest at 5% (`SHORT1`) and all others at 15% (`LONG1`). The scales of the CPI page (`MOMS`, `TINTS`) were tried here first. Shubham found them wrong, because small rises were green like falls, and wants the tables understood at a glance. So this page differs from the CPI page on purpose.
- **"i" buttons** (`NOTE`): for tables they say what each column shows, for the view chosen. Shubham asked for this and for no explanation of colours in them (1 January 2027). Keep these texts true when a section changes.
- **Calendars** (`datePick`) are in the style of the CPI page, for days, weeks and months, and for "As on" in the weekly review. Shubham noticed that the browser's own date box did not match (1 January 2027).
- The tables open with a short list (`MAIN`, `SHORT`) and a row chooser (`buildPick`), because all rows at once were too many.

### CPI comparison

The code is `versus`. Shubham asked for it on 1 January 2027, with one month over the years and older CPI figures.

- `PAIRS` matches 38 items with CPI item codes. The combined index and the groups leave out garlic and ginger, whose DOCA prices start in January 2026. Palm oil and broken rice have no CPI item. Soya and sunflower oil are averaged to match CPI's refined oil.
- CPI figures come from the CPI page's own data (`cpi/current`, and the same localStorage copy `cpi-data`), so a new CPI upload shows here without a code change. They are asked for only when the view is opened.
- A DOCA month is the plain average of its daily prices. So the unfinished month is compared with the whole month before, unlike in History, which compares the same days.
- **Older years** use `cpi2012.json`, and the two CPI series are never joined: every change is within one series, as in Find a class. Momentum uses the 2012 series up to January 2025 and inflation up to December 2025. A dotted line marks the change. Price shows only the 2024 series.
- For months in the 2012 series, a total is the average change of the items with both figures, by today's CPI weights, and is blank below two thirds of the weight. Before August 2024 that is about 18 items, with 73% of the weight. The page says how many items are covered. Wheat and atta have no separate figure in the 2012 series.
- From the 2024 series, each item starts at its CPI level in the first common month, and totals are weighted averages of these levels on both sides.
- Checked on 1 January 2027 with a separate calculation: 16,017 figures, none different. For November 2026 the combined index shows 11.10% y-o-y in CPI and 9.03% in DOCA, and +1.93% and +1.32% m-o-m. On 2 January the cumulative figures were checked the same way: 1,598 in this view and 2,501 in History, none different. From January 2025 to November 2026 the combined index shows +11.99% in CPI and +8.22% in DOCA.

### Workbooks and calculations

**Workbooks**

- *Retail Food Items*, sheet `GM - AVG`: a `Dates` column and one column for each item, one row a day. Only these daily prices are read. Everything else is worked out in the page.
- *DCA Commodities*, sheet `GM - AVG (5 days)`: used only for 2015 to March 2016, which the main workbook does not have. These days are weekdays only.
- Days in a file are added or replaced, and other saved days are kept. Missing columns, repeated dates and text in place of a new price are refused. Prices far from the previous ten are listed as a warning.
- `ODD` leaves out prices known to be wrong: four days that hold one centre's prices, and April 2016 for atta and four dals.

**Calculations**

- Weeks average Monday to Friday and are named by their Friday. Months average every day, or Monday to Friday if chosen. An unfinished week is not shown.
- The unfinished month is compared with the same days of the other month, as in the workbook.
- Group and overall prices are `sum(weight x price) / sum(weight)`, as in the workbook's "Price Momentum" sheets. The weights in `RETAIL` equal `shareinallindia` in CPI_Combined, so update them if the CPI basket changes. Butter, coriander, turmeric, garlic and ginger are first put on the workbook's common unit.
- Garlic and ginger are left out of averages, except in the rows that say they include them. Refined oil is the average of soya and sunflower oil. Palm oil and broken rice have no weight.

Checked on 24 December 2026 against the workbooks: weekly averages, both Price Momentum tables and the changes since March match. Known differences come from the workbooks: the October 2026 column in "Price Momentum (M-o-M, GM)" compares with August, the January and May 2026 averages in "GM - AVG (5 days)" include days of the next month, and March to May 2025 in "DCA (Apr-Dec) (MoM)" repeats 2024.

"Show on this device only" draws a file without saving it, and it goes when the page reloads.

### The weekly review

Added on 28 December 2026, at Shubham's request. The team sends a weekly note every Monday, and "Weekly review" at the top right of this page makes it as an editable Word file, in the team's format: a blue box, Table 1 with 15 items, the text and four Annex charts. The code is `weekly`: `facts` for the figures, `words` for the text and `file` for the Word file.

- It opens on the latest Monday with prices. Any day with prices can be chosen.
- Table 1 compares single days: the same date a week, a month and a year earlier. Shubham chose the same calendar date a year earlier even when it is a Sunday (28 December 2026), although Sunday prices are a little lower. Rows are sorted by the change over last month within each group.
- The charts show the change since 31 March for 2015, 2023, the year before and the present year, using the last weekday, as in the DCA Commodities workbook. A year with no saved prices is left out and the window says so. 2015 appears once DCA Commodities has been uploaded.
- The text follows the monthly change printed in Table 1: above +0.5% "firmed up", below −0.5% "corrected", otherwise "rangebound" (`LIMIT`). It cannot know reasons, so a person adds them. Edits stay for that date until the page is closed, and are not saved to the database.
- The group and item weights printed in the table are typed in `GROUPS`. Update them if the CPI basket changes.
- The Word file is written from scratch with the zip writer in `xlsx.js`. Each chart holds its own small workbook, so "Edit Data" works. Do not add the team's own Word file to this repository: it is an internal document and holds internal links.
- Checked against the team's review of 21 December 2026: all 60 chart bars match. In Table 1 the review had rice and wheat, and tur and gram dal, the wrong way round, and wrong year-ago changes for potato, onion and tomato. The button gives the right ones. It was tested in LibreOffice, not in Microsoft Word.

## The News panel

The owner asked for clickable price and inflation news from major dailies (24 December 2026), then for its own strip named News below "Saved versions", with publication dates, and for news on world crude and edible oil prices and other things that matter for India's inflation (25 December 2026). The headlines first ran sideways in one line. The owner asked for three or four at once with an automatic vertical scroll, and did not want them grouped by subject (25 December 2026). An earlier ticker of inflation figures was removed the same day, at the owner's request. On 28 December 2026 the owner said that news is not the most pertinent thing to hold the top centre, and chose a button and a panel in place of the strip. The headlines no longer move.

- The papers' feeds cannot be read from a visitor's browser, and the page has no server. So a GitHub Actions workflow reads them and saves `news.json` to the branch `news`, which always holds one commit. The page reads that file from `raw.githubusercontent.com`. Do not save it to `main`: a push made by a workflow does not rebuild GitHub Pages, and it would fill the history.
- The feeds are read twice a day, once from 6 AM and once from 5 PM India time, as the owner asked (31 December 2026; no hours were given). GitHub skips or delays many scheduled runs: asked for every half hour, it started three to five a day. So several are asked for in each half of the day, and `due` in `news.py` lets only the first one read the feeds. A run started by hand always reads them.
- Scheduled workflows run only from `main`, so changes to the collector take effect after a merge. To run it at once, use **Actions > News headlines > Run workflow**. GitHub can pause schedules in a public repository after 60 days without activity; the same page turns them on again.
- Papers: Economic Times, Business Standard, Mint, BusinessLine and Financial Express, from their own RSS feeds on the economy, commodities, farming, markets and industry. To add one, change `PAPERS` in `news.py` and `NEWS_SITES` in `index.html`, `wpi.html`, `ppi.html` and `doca.html`. Google News is not used, because its terms bar public display. Short Reuters and Bloomberg items in the printed BusinessLine, such as on palm oil, are not in its feeds. A feed with them was looked for on 29 December 2026: the terms of Business Recorder, The Star (Malaysia) and Investing.com do not allow it.
- Only the headline, link, paper, time and subject are kept. Do not add article text or pictures.
- `subject` in `news.py` sorts headlines by their words into `inflation`, `crude`, `edible`, `metal` (gold and silver) and `other` (farm goods, fuel, fertiliser, metals, monsoon, a sharply weaker rupee), or drops them. Other countries' inflation, share tips and trading advice are dropped. So are daily gold and silver rates by city, futures, and forecasts of prices, as the owner asked (31 December 2026; `RATES`, `FORECAST` and `SKIP`). Forecasts of India's inflation and of the monsoon are kept, because the request was read as being about prices of goods. It can miss a story or let an odd one in. No AI is used, and nobody reviews the choice. The log lists the headlines it passed over, for improving the word lists. "Stocks" drops a headline as share-market news unless it follows or precedes a food or grain word, such as "FCI stocks". On 29 December 2026 the owner asked why such a story was missed.
- The page shows every collected headline from the last three days, newest first, with no limit on the number and nothing older, even on quiet days (owner, 29 December 2026; the limits by subject and the five-day fallback are gone). The page applies the three days itself (`NEWS_DAYS`), also while it stays open, because the collector often runs late. The collector uses the same limit (`DAYS`). The subjects only decide what is collected. It accepts only `https` links on the listed papers' domains.
- The page never waits for headlines. It first draws the last ones this browser saw (localStorage `cpi-news`). With none to show, the button is hidden. The headlines already shown are kept in localStorage `cpi-news-seen`, for the dot.
- The WPI page has the same button and panel (owner, 29 December 2026), with a copy of the same code, and so have the PPI and DOCA pages, so change all four files. The pages share the saved headlines and the dot.

## The WPI page

The owner asked for a page on wholesale price inflation (28 December 2026) and accepted the layout the same day. The CPI, WPI, PPI and DOCA switch (`.sw`) links the four pages. It is centred in a top row of its own (`.swrow`), and nothing else goes in that row. The logo and name are at the left of the row below, and the upload, News and theme buttons at its right. The owner asked for this (28 December 2026), after turning down a full-width switch, the page heading as the switch, and a switch beside the buttons. Only the switch row stays in view when scrolling. On phones the buttons are icons, so that the name fits. Its styles are in all four files, so change them together.

- `wpi.html` is one page of its own, so the CPI page is untouched. Its styles and small charts are copied from `index.html`. It shows the headline and three major groups in one section, contributions, group trends and a sub-group search. Four download icons save each section as Excel, as on the CPI page. On 28 December 2026 the owner had the food index taken out of the major groups, because its two parts are under the groups, and asked for the Group trends file to hold groups only. Group trends and "Headline and major groups" each have a switch between inflation and momentum (`measures`), and their files follow it. In the latter the switch replaced a separate momentum heatmap, at the owner's request (29 December 2026). The momentum file has its figures as a heatmap, on the second sheet (`shade`), which the owner asked for the same day. The owner also had the headline moved into this section and named it, so that the headline follows the switch too. The legend of "What adds up to WPI inflation" has a row of its own above the chart, so that the download icon stays at the right (the same day, both at the owner's request). The food index is still in the data, the data file, the upload checks and the WPI review.
- Each of the four files opens on a sheet named "Chart", with editable Excel charts and the cells they follow (`chartCells`, `chartXml`, `addCharts`). The owner asked for editable charts (28 December 2026). Major groups has the last two months as bars and the period as lines, for the view chosen. Contributions has the stacked columns with a headline line, and the ten largest groups with "Others", as on the page. Group trends has the 29 groups as bars for the last month, for the view chosen, and Find a sub-group has the items as bars, or one line for a single item. They were checked in LibreOffice, not in Microsoft Excel. This chart code is simpler than the one in `index.html`, whose formats the owner fixed, so the two are kept apart.
- `wpi.json` holds the published indices (2022-23 = 100) from April 2023, from `https://api.mospi.gov.in/api/wpi/getWpiRecords?base_year=2022-23` (100 rows a page at most). It is the data that comes with the page. **There is no automatic update, because the owner said not to do one for now** (28 December 2026). DPIIT revises the last two months, so an upload should include them.
- The portal gives no weights. Group weights are from DPIIT's November 2026 release, and they rebuild every published major group and headline index within 0.05. Items have no contributions on the page.
- **Find a sub-group** replaced "Find an item" (owner, 31 December 2026), like Find a class on the CPI page, whose drawing code (`classShapes`, `yearShapes`, `heatKey`, `drawSubs`, `pickSubs`) is copied here. The reader chooses one of 144 sub-groups and sees all its items as a heatmap, from the largest weight to the smallest, at first for 1Y. Typing an item finds its sub-group. Selecting an item opens the former item chart, with all months. A sub-group with one item opens that chart at once.
  - **Sub-sub-groups** (`S_S_Group` in the official file) narrow the items, like the sub-classes on the CPI page (the owner, 1 January 2027): the reader can choose any number, and each is then followed by its own items (`subsOn`, `subsOf`). The official file has only four: cereals and pulses in food grains, and vegetables and fruits in fruits and vegetables. So only these two sub-groups have the buttons. The four are no longer separate entries in the list. The owner first asked for a search by group with a choice of sub-groups, and withdrew it the same day, before it was published.
  - `subGroups` makes 148 entries, of which `tops` leaves out the sub-sub-groups for the search: the 142 sub-groups, the 4 sub-sub-groups (cereals, pulses, vegetables, fruits), and mineral oils and crude petroleum and natural gas, which are groups with no sub-groups. Names are shown in sentence case without "Manufacture of" (`subName`).
  - A sub-group's index is worked out from its items and their weights, and rounded to one decimal, because an upload may not hold it. An item with no price is left out within its own sub-sub-group, as DPIIT does. Of 6,512 published indices up to November 2026, 28 differ, all by 0.1.
  - Item weights (`w` in `wpi.json`) are from the Economic Adviser's December 2026 file and add up to 100. The same file gave four coal items that the portal lacks (coking coal, and non-coking coal in three grades). Versions saved before have neither, so `whole` adds both from `wpi.json` when a version is opened.
- Find a sub-group starts blank, with a line that asks the reader to choose, as on the CPI page. The owner had the default (onion) removed here and on the PPI page (31 December 2026).
- The heatmaps use the same scales for inflation and momentum as the CPI page, and so do the major groups and sub-group Excel files (the owner, 1 January 2027). The 2-6% band is India's target for CPI, so here it is only a common yardstick, and the "i" text says so.

### Uploading WPI data

"Choose Excel file…" at the top right, or "Update or restore" beside the data month, opens the panel. `parse` reads three layouts: the page's own data file ("Download the data file") with a column added, a WPI download from the eSankhyiki portal, and a table with one row for each commodity and one column for each month, as DPIIT gives. The third was made without a real file, and refused the owner's download from the Economic Adviser's site (`wpi_monthly_index_202612.xlsx`, 31 December 2026), because that file gives the headline the level "ALL" and puts the food index in a last row without a level. Both are now read (`LOWER` in `fromTable`), and all the file's indices equal those on the page, except that it has no October 2026 index for green peas, where the portal had 126.6. `ALSO` holds items the file names differently. The number in the file's name is the month of release, so that file ends in November 2026.

- `finish` refuses text in place of an index, a missing group, and groups that do not add up to the major groups and headline within 0.15. `merge` refuses a gap between months, a headline index more than 5% from the saved one, and a headline move above 15% in a month. Up to 10% of the items may be missing. Large changes are listed before saving.
- Saving, conflicts, versions and restoring work as on the CPI page, with `wpi/current`, `wpiVersions/{id}` and `wpiData/{id}`. They need the `wpi` parts of the rules below, which the owner published on 28 December 2026. The first save on the live database was on 31 December 2026, from the Economic Adviser's file.

### The WPI review

"WPI review" makes an editable Word file for the chosen month, in the format of the owner's own review and **without the name of a department or division** (28 December 2026). Never add those, or the owner's file, to this repository. The code is `review`: `facts`, `words`, `chartsOf` and `file`.

- It has the text, two charts and five annexes. Each chart holds its own small workbook, so "Edit Data" works. The text can be changed in the window before the download. It follows fixed rules and cannot explain causes.
- **Base effect here is the month-on-month change of the same month a year earlier, with the sign turned**, as in the owner's review. In the CPI review it is what is left after momentum. So here the two do not add up exactly to the change in inflation.
- Non-food manufactured products are manufactured products without manufactured food products, by weight.
- Checked against the owner's November 2026 review: the text is the same word for word, and 351 of the 353 figures in the tables match. The two others are the food group's monthly changes in June and July 2026, which differ by 0.1. The owner approved the sample (28 December 2026).
- The earliest month is May 2024.

## The PPI page

The owner asked for it on 29 December 2026, "on similar lines as WPI", with a PPI review of their own as the sample. `ppi.html` began as a copy of `wpi.html` and has the same parts, so a fix in one often belongs in the other. What differs:

- **Two series.** The output PPI covers all commodities from April 2023, in four major groups. The input PPI is a trial series for manufacturing only, from March 2026. It has no y-o-y inflation until March 2027, and the page shows none.
- **Output and input prices in manufacturing** (`pairs`, `inOut`) compares the two by industry. It has the same switch between y-o-y inflation and m-o-m momentum as the other sections, and its file follows it. The owner asked for this in place of a "Since March" view (29 December 2026). The input PPI has no y-o-y inflation until March 2027, so until then that view shows output prices, "n/a" for input prices and a line that says why, and the section opens on momentum. The input PPI has motor vehicles and other transport equipment as one industry, so the two output groups are combined by weight. "Without coke and refined petroleum" is worked out from indices and weights.
- **"Since March" in the PPI review is the change in the index between the two months.** The chart in the owner's sample adds up the monthly changes instead, which gives slightly different figures (input prices of coke and refined petroleum: 4.3 against 3.2). The owner was told on 29 December 2026.
- **Items** are the 125 SUT product categories of the output PPI. The official file also has the items below them, which the page does not use.
- **Find a group** replaced "Find an item" (owner, 31 December 2026), like Find a sub-group on the WPI page, from which its code is copied. It covers the 31 groups of the output PPI, each with all its items as a heatmap, at first for 1Y. Typing an item finds its group, and selecting an item opens its own chart. The top row is the published group index, not one worked out from the items. Ten groups hold one item and open that item's chart at once. The input PPI has no items, so it is not in the search.
- **Data:** `ppi.json` rests on the Economic Adviser's December 2026 files (`eaindustry.nic.in/indx_download_2223/`, `oppi_monthly_index_` and `trial_ippi_monthly_index_`), which also give every weight. MoSPI's portal (`api.mospi.gov.in/api/oppi/getOppiRecords` and `/api/ippi/getIPPIRecords`) had the same figures up to August 2026, but was late: on 29 December it had no November output PPI and still the first estimate for September. So prefer the files. The file has no index for spices in May 2024, where the portal's 136.0 is used. An index of 0 means no price, as for mangoes out of season. The weights rebuild every published index within 0.05.
- **Uploads** can hold several files, because the two series are published separately. `parse` gives one part for each series, and `merge` refuses a new month without the output PPI. The page's own data file, portal downloads and the official layout are read. The official layout was tested with files made to look like it, not with the original files.
- Saving needs the `ppi` parts of the rules below. **On 29 December 2026 the owner had not published them yet.** Until then the page works and says that saving is not switched on. Saving and restoring were tested only against a stand-in for the database.

**The PPI review** has the text, three charts and two tables, in the format of the owner's sample. Never add that file, or the name of a department, to this repository. It follows fixed rules: groups are compared by printed y-o-y inflation, and the industries named are those that did most to move the index (`drivers`), so their order and choice can differ from a person's. Before April 2026 the parts on input prices are left out. All 322 monthly changes in the two tables match the owner's November 2026 review.

**Reference values (November 2026):** output PPI 11.60% y-o-y and 0.18% m-o-m, agriculture 8.79%, mining 16.15%, manufactured products 12.54%, electricity 8.18%, input PPI −0.55% m-o-m.

## The CPI review PowerPoint

"Download CPI review" makes an editable seven-slide PowerPoint in the browser for the chosen month: cover, highlights, trends and contributions, diffusion, divisions, food, and non-food. Tables and charts are real PowerPoint objects. The owner asked for it, modelled on their own monthly review.

- Figures come from `reviewFacts`, sentences from `reviewText`, and slides from `reviewDeck`. This standard text follows fixed rules, so it cannot explain causes such as weather or policy.
- Momentum and base effect in basis points: momentum is headline m-o-m in the month, and base effect is the change in y-o-y inflation minus momentum. Together they equal the change in y-o-y inflation.
- The tolerance band is 2 to 6 per cent (`BAND`). Update it if the target changes.
- The pop-up has three optional fields: prepared by (remembered in that browser), projected headline inflation, and where the projection is from. None is saved to the database or sent to Gemini. No organisation name is built in, because the page is public.
- **Reviewed text, written once and used by everyone.** The owner asked for less mechanical wording with Gemini, at no cost, without every visitor using up the free limit. So one person with an update login opens "Write or edit the text", drafts it with Gemini or edits it by hand, and presses "Save for everyone". Each later download for that month uses the saved text and never calls Gemini. With no saved text, or if Gemini fails, the standard text is used.
  - Saved text lives in `cpiReviews/{month}-{code}`. The code is made from the printed figures the text rests on (`printOf`). If an upload or restore changes that month's figures, the code no longer matches and the text is not used. Adding a later month does not affect it. Changing `draftFacts` changes every code, so saved text would have to be written again. The diffusion shares (`X`) are left out of the code on purpose. The diffusion lines are saved under `diffy`. Text saved without them, or with lines for the earlier momentum version (`diff`), still works, and that slide then has the standard text.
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
- Diffusion (`spread`): each item's y-o-y inflation, sorted into the four brackets and added up by weight. Exactly 2% and 4% count in the higher bracket, and exactly 6% in 4–6%. Core shares are of the basket excluding food and fuel. The owner first asked for annualised momentum (m-o-m times 12) and changed it to y-o-y on 24 December 2026.
- Share: contribution / headline inflation × 100. It is left blank when headline inflation is very close to zero.

The four parts on the contributions tab are food and beverages, fuel, core ex precious metals, and gold and silver. The last two together make core.

**Reference values for checking a change (first data, Nov 2026, y-o-y):** headline 6.17%, food and beverages 8.64%, fuel 5.87%, core 4.51%, core ex precious metals 4.15%. Headline for Oct 2026 is 6.09%.

These were checked with separate calculations in Python, and against the official MoSPI release for Nov 2026: headline, divisions and groups matched within 0.01, with one exception below.

## The Excel workbook

One row per item and one column per month. The header row must be within the first 10 rows of a sheet.

- Required columns: `itemcode`, `itemname`, `shareinallindia`, and month columns whose headings are dates, such as 01-12-2026.
- Used if present: `divisionname`, `groupname`, `classname`. Names not in the file come from `NAMES`. Class names are shown without the workbook's (D), (SD), (ND) and (S) marks.
- The first data has 358 items, from Jan 2024 to Nov 2026.

The page refuses a file with missing or repeated item codes, missing weights, missing index values, weights that do not add up to about 100, or food, fuel, gold or silver items that cannot be found under their usual codes.

Months in the file are added or replaced. Saved months that are not in the file are kept, but only if the list of items is the same; otherwise the file must contain every month. Before saving, the page shows what will change. A file that changes nothing is not saved.

**No automatic update.** A GitHub job that pulled the new month from MoSPI's portal was added on 27 December 2026 and dropped the next day, at the owner's request, before any release. It never saved any figures. CPI data comes in only through the upload, so do not bring the job back without asking. The code is in the history (pull requests 22 and 25).

## How data is stored

The page calls the Firestore and Firebase sign-in web addresses with `fetch`. It does not use the Firebase library, which keeps it fast.

| Document | Contents |
|---|---|
| `cpi/current` | `version`: the id of the version everyone sees |
| `cpiVersions/{id}` | `file`, `first`, `last`, `savedAt` |
| `cpiReviews/{month}-{code}` | `text`: the reviewed review text as JSON, `savedAt` |
| `cpiData/{id}` | `json`: a text copy of `{items: [{c, n, w}], names, months: {"YYYY-MM": [index per item, in item order]}}` |
| `doca/current` | the same as `cpi/current`, for the retail prices page |
| `wpi/current`, `wpiVersions/{id}`, `wpiData/{id}` | the same three for the WPI page. `json` is `{months, rows}`, as in `wpi.json` |
| `ppi/current`, `ppiVersions/{id}`, `ppiData/{id}` | the same three for the PPI page, as in `ppi.json` |
| `docaVersions/{id}` | `file`, `first`, `last`, `savedAt`, and `parts`: `2015=id,2016=id,...`, the document that holds each year |
| `docaData/{id}` | `json`: a text copy of one year, `{items: [workbook heading], days: [[date, price per item]]}` |

- Retail prices are split by year because all of them together are over the size limit of one document. A year that did not change is not saved again: the new version points to the document it already has. So a `docaData` document can belong to several versions. Never delete one.
- The retail prices page keeps its last data in localStorage `doca-data`.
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

The parts for `doca` belong to the retail prices page, the parts for `wpi` to the WPI page, and the parts for `ppi` to the PPI page. Without them, that page cannot read or save, and says so.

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

    // Retail prices tab. One entry per upload, listing one document of prices for each year.
    match /docaVersions/{id} {
      allow read: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['file', 'first', 'last', 'parts', 'savedAt'])
        && request.resource.data.keys().hasAll(['file', 'first', 'last', 'parts', 'savedAt'])
        && request.resource.data.file is string && request.resource.data.file.size() <= 120
        && request.resource.data.first.matches('^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
        && request.resource.data.last.matches('^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
        && request.resource.data.parts is string && request.resource.data.parts.size() <= 5000
        && request.resource.data.savedAt == request.time;
    }

    // One year of daily retail prices.
    match /docaData/{id} {
      allow get: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['json'])
        && request.resource.data.json is string
        && request.resource.data.json.size() < 1000000;
    }

    // Which upload the retail prices tab shows now.
    match /doca/current {
      allow get: if true;
      allow create, update: if isUploader()
        && request.resource.data.keys().hasOnly(['version'])
        && existsAfter(/databases/$(database)/documents/docaVersions/$(request.resource.data.version));
    }

    // WPI page. The same three parts as for CPI: entries, figures, and the one in use.
    match /wpiVersions/{id} {
      allow read: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.keys().hasAll(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.file is string && request.resource.data.file.size() <= 120
        && request.resource.data.first.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.last.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.savedAt == request.time
        && existsAfter(/databases/$(database)/documents/wpiData/$(id));
    }

    match /wpiData/{id} {
      allow get: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['json'])
        && request.resource.data.json is string
        && request.resource.data.json.size() < 1000000;
    }

    match /wpi/current {
      allow get: if true;
      allow create, update: if isUploader()
        && request.resource.data.keys().hasOnly(['version'])
        && existsAfter(/databases/$(database)/documents/wpiVersions/$(request.resource.data.version));
    }

    // PPI page. The same three parts as for CPI: entries, figures, and the one in use.
    match /ppiVersions/{id} {
      allow read: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.keys().hasAll(['file', 'first', 'last', 'savedAt'])
        && request.resource.data.file is string && request.resource.data.file.size() <= 120
        && request.resource.data.first.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.last.matches('^[0-9]{4}-[0-9]{2}$')
        && request.resource.data.savedAt == request.time
        && existsAfter(/databases/$(database)/documents/ppiData/$(id));
    }

    match /ppiData/{id} {
      allow get: if true;
      allow create: if isUploader()
        && request.resource.data.keys().hasOnly(['json'])
        && request.resource.data.json is string
        && request.resource.data.json.size() < 1000000;
    }

    match /ppi/current {
      allow get: if true;
      allow create, update: if isUploader()
        && request.resource.data.keys().hasOnly(['version'])
        && existsAfter(/databases/$(database)/documents/ppiVersions/$(request.resource.data.version));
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

- By default, nothing over time on the CPI tabs shows more than one year, ending at the latest month (the owner, 27 December 2026). A reader can still choose longer periods. The retail prices page is left out: the owner asked to keep it untouched, so its two views open at 3 years. Shubham decides what changes on that page.
- Rising inflation is red and falling inflation is green. The owner asked for this. (The retail prices page follows it strictly: see "Colours" there.) The diffusion charts and the item heatmap of inflation use the four bracket colours instead, blended into a smooth scale on the heatmap. The momentum heatmaps use the same soft colours, with the brackets divided by 12.
- Dark panels with a blue accent, Inter and IBM Plex Mono fonts, plus a white theme. Check every change in both themes.
- No data table tab and no "Update data" tab. The owner had both removed in favour of downloads and the upload button at the top right. The upload preview, messages and saved versions open in a pop-up panel.
- Every calendar and Excel panel on the CPI tabs chooses a year and then a month from two small grids (`monthGrid`), because the owner did not want long lists to scroll when the series grows (28 December 2026). After the start month it moves on to the end month.
- The layout must work at phone width (about 380px) without sideways scrolling.
- Firestore was chosen over Supabase because the data changes only once a month and free Supabase projects pause when idle.
- Text from workbooks or the database is always added with `textContent`, never as HTML. Keep it that way.

## Open points

1. **2024 holds placeholders, not real indices.** In the first data every item is exactly 100 in all 12 months of 2024. Anything compared with such a month is not a real figure: before this was hidden, the dashboard gave 4.10% y-o-y for Dec 2025, and the official figure was 1.33%. The owner chose to hide these figures (24 December 2026). So y-o-y, contributions and the CPI review start from January 2026, and momentum starts from February 2025, on screen and in downloads. `flat` finds the placeholder months and `real` blocks the comparisons. If a workbook with real 2024 indices is uploaded, the hidden months appear without a code change.
2. **Beverages differ from the official release.** For Nov 2026 the dashboard gives 1.28% y-o-y for the Beverages group and MoSPI gives 1.18%. The Nov 2026 index is the same in both (104.79), so the workbook's Nov 2025 beverage values are the likely cause. The owner has been told and has not decided what to do.
3. **Safari has not been tested.** Tests used Chrome.
4. **On the live database, two retail prices uploads have worked** (24 December 2026). A conflict, a refused account and restoring were tested only on Firebase's local emulator.
5. **Financial Express refuses the news workflow.** Up to 25 December 2026 it answered every run with an error or a faulty page. Do not work around this. The owner has been told it could be replaced with another paper. The other four papers' feeds all worked on 25 December 2026. The log under **Actions > News headlines** has a line for each feed, starting `ok` or `FAILED`.

A save and a restore have both worked on the live database (23 December 2026). It then held two versions, with the one up to Nov 2026 in use.

## Working on it

- To run it locally, serve the folder with `python3 -m http.server` and open the address it prints. A local copy still talks to the **live** database, so a save there changes what everyone sees.
- To test saving safely, use the Firebase emulators for Auth and Firestore with a made-up project id, and send the page's calls to `firestore.googleapis.com` and `identitytoolkit.googleapis.com` to the emulators, for example with Playwright request routing. Never test saves on the live project without the owner's agreement.
- After a change, check: the reference values above; the four tabs of the CPI page and the other three pages; both themes; phone width; a valid upload, a faulty file, a wrong password, an account not in the rules, and a restore; and the page with the database unreachable.
- If you change the shape of the stored data, old versions must still open, and the rules may need the same change.
- Work on a branch and open a pull request, because `main` is the live site (see Hosting). New versions go to `skant` for the owner to check, then to `main`.

Useful places in `doca.html`: `doca` holds everything: `readPrices`, `mergePrices`, `savePrices`, `history`, `chart`, `grid` (the table), `pair`, `spans` and `then` (start to end, and earlier years), `datePick`, `buildPick`, `versus` (CPI comparison: `work`, `build`, `two`, `match`, `table`, `eachYear`) and `weekly` for the weekly review.

Useful places in `index.html`: `flat` and `real` (placeholder months), `food`, `fuel`, `metal`, `core` and `BASKETS` (definitions), `parse` and `merge` (workbook), `infl` and `contrib` (calculations), `tiles` and `contributions` (drawing), `classes` and `matches` (class search), `drawClass`, `classShapes`, `classBook` and `openItem` (items of a class), `picker` (calendar and quick periods), `filePicker` (months of a file), `loadOld`, `oldInfl`, `itemNote`, `WHOLE`, `splitText` and `choices` (long history of items), `drawChosen`, `heatShapes`, `yearShapes`, `heatKey`, `paintChosen` and `capOf` (item heatmap), `iBtn` and `about` ("i" buttons), `getNews`, `pickNews`, `drawNews`, `newsDot` and `sawNews` (News panel), `save`, `restore` and `commit` (storage), `refresh` (loading), `levelBook`, `BOOKS` and `saveBook` (section downloads), `shade` (coloured cells), `compsChart`, `partsChart`, `diffChart`, `chartXml` and `addChart` (Excel charts), `reviewFacts`, `reviewText`, `reviewDeck`, `writeDraft`, `savedReview` and `askGemini` (PowerPoint).
