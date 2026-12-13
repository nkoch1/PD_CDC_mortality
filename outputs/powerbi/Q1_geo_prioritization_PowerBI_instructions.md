# Q1_geo_prioritization — Building the stakeholder dashboard in Power BI Desktop

This walkthrough rebuilds the **section 10 stakeholder summary dashboard** of
[q1_geographic_prioritization.ipynb](../../notebooks/q1_geographic_prioritization.ipynb)
(the HTML version is `outputs/figures/q1_stakeholder_dashboard.html`) in the Power BI Desktop application.

The finished page has:

* a **title** and subtitle that change with the selected sex
* one **Sex** dropdown (All persons / Women / Men) that switches *everything* at once
* four **KPI cards**
* a **US map** with states coloured by recommended action
* a **priority-states chart** (% above the rest of the US, with 95 % CI and a 10 % threshold line)
* a **checklist table** of the priority states and their three evidence checks

Allow about 45–60 minutes the first time.

---

## 0. Before you start

**You need**

* Power BI Desktop (Windows, free from the Microsoft Store or microsoft.com/power-bi). These steps were written for the 2025–2026 interface. Menu names in older versions can differ slightly.
* The folder `outputs/powerbi/` from this project, copied to the Windows machine that runs Power BI, for example `C:\PD_CDC\outputs\powerbi\`.

**Files in this folder**

| File | Used in step | Purpose |
|---|---|---|
| `Q1_geo_prioritization_states.csv` | 2 | Main data: one row per state × sex (51 states incl. DC × 3 = 153 rows) |
| `Q1_geo_prioritization_kpis.csv` | 2 | National rate and deaths per sex, plus notebook KPI values for checking |
| `Q1_geo_prioritization_scope.csv` | 2 | The three Sex options, with their titles and subtitles |
| `Q1_geo_prioritization_actions.csv` | 2 | Recommended-action categories, sort order and colours |
| `Q1_geo_prioritization_PowerQuery.m` | 2 | Power Query code that loads the four CSVs with the right data types |
| `Q1_geo_prioritization_measures.dax` | 4 | DAX measures (KPIs, title, colours, checks) |
| `Q1_geo_prioritization_theme.json` | 1 | Report theme (colours, fonts, table style) |
| `Q1_geo_prioritization_priority_chart_deneb.json` | 6b (optional) | Exact copy of the notebook's dot-and-CI chart for the Deneb visual |

**Refreshing later.** The CSVs are written by notebook cell **10.1 Export for Power BI**. To update the dashboard, re-run the notebook, copy the CSVs over the old ones, then click **Home → Refresh** in Power BI.

**Power BI orientation** (used throughout):

* **Left bar:** *Report view* (canvas), *Table view* (data grid), *Model view* (relationships).
* **Right side:** the **Filters** pane, the **Visualizations** pane and the **Data** pane. The Visualizations pane has three tabs: *Build visual* (fields), *Format visual* (paintbrush) and *Analytics* (magnifying glass).
* **fx** buttons next to a format setting open *conditional formatting*. This is how colours are taken from the data.

---

## 1. Create the report and apply the theme

1. Open Power BI Desktop → **Blank report**.
2. **File → Save as** → `Q1_geo_prioritization.pbix` (save often).
3. Ribbon **View → Themes** (expand the theme gallery with the down arrow) → **Browse for themes** → select `Q1_geo_prioritization_theme.json` → **Open**. A "Theme imported successfully" message appears.

---

## 2. Load the four tables with Power Query

### 2a. Create the folder parameter

1. Ribbon **Home → Transform data**. The Power Query Editor window opens.
2. In Power Query: **Home → Manage Parameters → New Parameter**.
3. Fill in:
   * Name: `DataFolder`
   * Type: **Text**
   * Suggested values: Any value
   * Current value: the full folder path **ending with a backslash**, e.g. `C:\PD_CDC\outputs\powerbi\`
4. **OK**.

### 2b. Add the four queries

Repeat for each of the four blocks in `Q1_geo_prioritization_PowerQuery.m`:

1. **Home → New Source → Blank Query**. A query called *Query1* appears on the left.
2. With it selected: **Home → Advanced Editor**.
3. Delete everything in the editor. Paste one block: from its `let` line to its `in … Typed` lines. Leave out the `// ----` comment line above it. Click **Done**.
4. Right-click the query on the left → **Rename** → use the name from the block header:
   * `Q1_geo_prioritization_states`
   * `Q1_geo_prioritization_kpis`
   * `Q1_geo_prioritization_scope`
   * `Q1_geo_prioritization_actions`

   The names matter: the DAX measures refer to them.
5. Check the preview. `Q1_geo_prioritization_states` should show 153 rows. The `is_priority` column should show TRUE/FALSE, and the numeric columns should be right-aligned.

### 2c. Apply

**Home → Close & Apply**. The four tables appear in the **Data** pane on the right.

> **If a step shows an error:** check the `DataFolder` value (path and trailing `\`). The file names must match exactly.

> **Simpler alternative:** **Home → Get data → Text/CSV** for each file, then **Load**. Afterwards, in **Table view**, check that `is_priority`, `is_investigate_first` and `chk_*` are *True/false*. Check that `rate`, `rate_ratio`, `rr_*` and `excess_*` are *Decimal number*, and `deaths` and `priority_rank` are *Whole number*.

---

## 3. Set up relationships and column properties

### 3a. Relationships (Model view)

1. Click **Model view** on the left bar.
2. Power BI may have created relationships automatically. Delete any that differ from the table below: click the line → **Delete**.
3. Create each relationship by dragging the column from the first table onto the same column in the second table. Then double-click the line to check its settings.

| From (one side) | To (many side) | Column | Cardinality | Cross-filter direction |
|---|---|---|---|---|
| `Q1_geo_prioritization_scope` | `Q1_geo_prioritization_states` | `scope` | One to many (1:*) | Single |
| `Q1_geo_prioritization_scope` | `Q1_geo_prioritization_kpis` | `scope` | One to one (1:1) | Both (Power BI requires Both for 1:1) |
| `Q1_geo_prioritization_actions` | `Q1_geo_prioritization_states` | `action` | One to many (1:*) | Single |

These relationships are what make the one Sex slicer filter every visual.

### 3b. Column properties (Table view)

Click **Table view**. In the **Data** pane, select a table and click a column header. The **Column tools** ribbon then shows its properties.

| Table | Column | Setting |
|---|---|---|
| `…_scope` | `scope_label` | **Sort by column** → `scope_order` (dropdown order: All persons, Women, Men) |
| `…_states` | `action` | **Sort by column** → `action_order` |
| `…_actions` | `action` | **Sort by column** → `action_order` |
| `…_states` | `state`, `state_abbr` | **Data category** → *State or Province* |
| `…_states` | `map_location` | **Data category** → *Place* |
| `…_states` | `rate`, `rest_rate` | Format: decimal, **1** decimal place |
| `…_states` | `rate_ratio` | Format: decimal, **2** decimal places |
| `…_states` | `deaths` | Format: whole number, thousands separator (**,**) on |
| `…_states` | `deaths`, `rate`, `rest_rate`, `rate_ratio`, `rr_lcl`, `rr_ucl`, `excess_pct`, `excess_lcl_pct`, `excess_ucl_pct`, `priority_rank`, `years_above` | **Summarization** → *Don't summarize* |

"Don't summarize" is safe here: each state has exactly one row per sex, and the slicer always selects one sex.

---

## 4. Add the DAX measures

1. Ribbon **Home → Enter data**. Name the table `_Measures`, leave the single empty column as it is, click **Load**.
2. In the **Data** pane, click `_Measures`.
3. For each measure in `Q1_geo_prioritization_measures.dax`:
   * Ribbon **Home → New measure** (or **Table tools → New measure**).
   * In the formula bar, replace the text with the whole measure, e.g.

     ```DAX
     Priority States =
     CALCULATE (
         COUNTROWS ( Q1_geo_prioritization_states ),
         Q1_geo_prioritization_states[is_priority] = TRUE ()
     ) + 0
     ```

   * Press **Enter** (or click ✓).
   * Create them in file order, because later measures use earlier ones. The `//` comment lines can be left out.
4. Measure formats (select the measure → **Measure tools** ribbon):

| Measure | Format |
|---|---|
| `US Rate` | Decimal number, 1 decimal place |
| `Priority States`, `Investigate First States` | Whole number |
| `Investigate First Share` | **Percentage**, 1 decimal place |
| `Investigate First Deaths`, `US Deaths` | Whole number, thousands separator |

5. Optional: once `_Measures` has measures, delete its empty `Column1`. The table then moves to the top of the Data pane with a calculator icon.

| Measure | What it does |
|---|---|
| `Selected Scope`, `Scope Who` | Which sex is selected; adds "(women)"/"(men)" to the KPI labels |
| `Dashboard Title`, `Dashboard Subtitle` | Title and subtitle for the selected sex |
| `US Rate`, `Priority States`, `Investigate First States`, `Investigate First Share` | The four KPI values |
| `KPI1 Label` … `KPI4 Label` | The KPI card captions |
| `Action Color`, `Action Font Color` | Colours from the data, for conditional formatting |
| `State Tooltip` | Text tooltip for the map and chart |
| `Check Priority Count`, `Check Investigate First Count` | Check against the notebook ("OK" / "MISMATCH") |

---

## 5. Lay out the page

1. Go to **Report view**. Click an empty part of the canvas so nothing is selected.
2. **Visualizations → Format page (paintbrush) → Canvas settings** → Type **Custom**, Width **1400**, Height **1600**.
3. Optional: **View → Page view → Fit to width**.
4. Use the target positions below. To place a visual exactly, select it and open **Format visual → General → Properties → Size / Position**.

| Element | X | Y | Width | Height | Built in step |
|---|---|---|---|---|---|
| Title + subtitle | 20 | 10 | 1150 | 80 | 5a |
| Sex slicer | 1180 | 20 | 200 | 70 | 5b |
| KPI card 1–4 | 20 / 365 / 710 / 1055 | 110 | 325 | 140 | 5c |
| Map | 20 | 270 | 680 | 620 | 5d |
| Priority chart | 710 | 270 | 670 | 620 | 6 |
| Checklist table | 20 | 910 | 1360 | 670 | 7 |

```
┌──────────────────────────────────────────────────────────────┬────────────┐
│ Title (changes with sex)                                     │ Sex ▼      │
│ Subtitle                                                     │            │
├──────────────┬──────────────┬──────────────┬─────────────────┴────────────┤
│ US rate      │ Priority     │ Investigate  │ Share of US PD deaths        │
│ 13.9         │ 17           │ first 6      │ 13.5 %                       │
├──────────────┴──────────────┼──────────────┴──────────────────────────────┤
│ Map: states coloured by     │ Priority states: % above rest of US,        │
│ recommended action          │ 95 % CI, dotted 10 % threshold              │
├─────────────────────────────┴─────────────────────────────────────────────┤
│ Checklist table: # · State · Action · Rate · vs rest of US · Deaths ·     │
│ Years above · ✔/✘ checks · P(≥10 %) women · men · Main caveat             │
└───────────────────────────────────────────────────────────────────────────┘
```

### 5a. Title and subtitle (dynamic)

1. Ribbon **Insert → Text box**. Place it at the title position.
2. In the text box, click **+ Value**. In "How would you calculate this value?" type `Dashboard Title` and pick the measure. Click **Save**.
3. Press **Enter** for a new line, click **+ Value** again and add `Dashboard Subtitle`.
4. Select the title value and make it **bold, 18 pt**. Make the subtitle **10 pt, grey (#636363)**.

*Alternative:* two **Card** visuals showing `Dashboard Title` and `Dashboard Subtitle`, with category labels off.

### 5b. Sex slicer — the single switch for the whole page

1. Click an empty area. In **Visualizations → Build visual**, click the **Slicer** icon. If your version has both a new and a "(legacy)" slicer, either works.
2. Drag `Q1_geo_prioritization_scope[scope_label]` into **Field**.
3. **Format visual**:
   * **Slicer settings → Options → Style** → **Dropdown**.
   * **Slicer settings → Selection** → **Single select** On. Also turn on **Force selection** / "Require single selection" if your version shows it.
   * **Slicer header** → On, title text `Sex`.
4. Choose **All persons** in the dropdown. The report opens on whatever is selected when you save.

Because of the relationships in step 3a, this one slicer filters the states and KPI tables. Every other visual and measure therefore follows it.

### 5c. KPI cards

Create four cards. For each one: click an empty area → **Card** visual → drag the measure from `_Measures` into **Fields**.

| Card | Field (value) | Caption measure | Value format |
|---|---|---|---|
| 1 | `US Rate` | `KPI1 Label` | 0.0 |
| 2 | `Priority States` | `KPI2 Label` | whole number |
| 3 | `Investigate First States` | `KPI3 Label` | whole number |
| 4 | `Investigate First Share` | `KPI4 Label` | 0.0 % |

For each card, open **Format visual**:

1. **Visual → Category label** → **Off**.
2. **Visual → Callout value** → font about **40 pt**, bold. Use dark red `#b2182b` for cards 2–3 if you want to match the notebook emphasis.
3. **General → Title** → **On**. Next to **Text**, click **fx** → *Format style* **Field value** → *What field should we base this on?* → the caption measure (e.g. `KPI1 Label`) → **OK**. Font about 12 pt, word wrap on, centred.
4. Optional: **General → Effects → Visual border** on, light grey, rounded corners about 6.

> With the newer **Card (new)** visual you can put all four measures in one visual. Set the caption under *Callout → Label* per series. Four classic cards are simpler and closer to the notebook.

### 5d. Map — all states coloured by recommended action

**Recommended: Shape map.** It works offline, has no tenant restrictions, and shows Alaska and Hawaii as insets.

1. If **Shape map** (map icon with a state outline) isn't in the Visualizations pane: **File → Options and settings → Options → Preview features** → tick **Shape map visual** → **OK** → close and reopen Power BI Desktop.
2. Click an empty area → **Shape map**.
3. **Build visual**:
   * **Location** ← `Q1_geo_prioritization_states[state_abbr]`
   * **Legend** ← `Q1_geo_prioritization_states[action]`
   * **Tooltips** ← `rate`, `rate_ratio`, `deaths`, `tier` (set each to *Don't summarize* or *First*)
4. **Format visual → Map settings**:
   * **Map type** → *United States: States*. If it isn't listed, choose **Custom map** and supply a US-states TopoJSON file.
   * **Projection** → **Albers USA**.
   * Click **View map keys** and check that every state is matched. If abbreviations don't match, put `state` (full name) in **Location** instead.
5. **Format visual → Fill colors**. Each legend category has its own colour picker. Use **Custom color** with the hex codes below, from `Q1_geo_prioritization_actions.csv`:

   | Action | Colour |
   |---|---|
   | Investigate first | `#b2182b` |
   | Investigate, with caveat | `#ef8a62` |
   | Lower confidence | `#fddbc7` |
   | Watch list | `#ffffbf` |
   | Not different | `#d9d9d9` |
   | Low (comparator) | `#4393c3` |

   All six categories occur for every sex, so set the colours once with **All persons** selected. Then switch to Women and Men to confirm they carry over. If a future data refresh drops a category for one sex, set its colour while that sex is selected.
6. **Format visual → Border** (if shown) → grey `#636363`. **Legend** → On, position **Top**, title "Recommended action".
7. **General → Title** → "Recommended action by state".

**Alternative: Azure Maps** (or the older *Filled map*, which is being retired). Only use this if your organisation allows map visuals:

* **Location** ← `map_location`. **Legend** ← leave empty.
* **Format → Fill colors → Colors → fx** → *Format style* **Field value** → `Action Color`. Colours then come straight from the data and need no manual setting.
* Hide roads and labels for a cleaner look: *Map settings → Style → Grayscale light* or *Blank*.

Power BI maps don't draw lakes, so the notebook's `showlakes=False` needs no equivalent setting.

---

## 6. Priority-states chart

The notebook shows each Priority state's **rate ratio vs the rest of the US** as a dot with a 95 % CI and a dotted line at 1.10 (10 % threshold).

### 6a. Native bar chart (no add-ins; same numbers on a "% above" scale)

1. Click an empty area → **Clustered bar chart** (horizontal bars).
2. **Build visual**:
   * **Y-axis** ← `Q1_geo_prioritization_states[state]`
   * **X-axis** ← `Q1_geo_prioritization_states[excess_pct]`. Click the field's down arrow → **Sum** is fine, because there is one row per state.
   * **Tooltips** ← `rate`, `rest_rate`, `deaths`, `caveat`, `State Tooltip`
3. **Filters pane → Filters on this visual** → drag in `is_priority` → *Basic filtering* → tick **True**.
4. **Sort**: hover over the chart → **… (More options) → Sort axis → excess_pct**, then **Sort descending**. The highest excess appears at the top.
5. **Bar colours from the data:** **Format visual → Visual → Bars → Colors → fx** → *Format style* **Field value** → *Based on field* `Action Color` → **OK**.
6. **Confidence intervals:** **Analytics** tab (magnifying glass) → **Error bars** → expand the series → **Enable** On.
   * **Upper bound** ← `excess_ucl_pct`. **Lower bound** ← `excess_lcl_pct`. *Relationship to measure* → **Absolute**.
   * **Bar** style: colour `#636363`, width 2. Markers off.
7. **10 % threshold line:** **Analytics → Constant line** (X-axis) → **+ Add line** → Value `10` → colour grey → style **Dotted** → **Data label** On, text "10 % threshold".
8. **Axis titles:** *X-axis → Title* "% above the rest of the US (age-adjusted, 95 % CI)". *Y-axis → Title* Off.
9. **Data labels** (optional): On, *Display units* None, 0 decimals. This matches `excess_label`.
10. **General → Title** → "Priority states".

Reading: `excess_pct = (rate ratio − 1) × 100`, so **+35 %** is the notebook's **1.35×**.

### 6b. Exact replica with Deneb (optional)

This reproduces the notebook's dot-and-interval chart on the rate-ratio scale.

1. **Visualizations → … (Get more visuals) → Get more visuals** → search **Deneb** → **Add**. Deneb is free and Microsoft-certified.
2. Click an empty area → **Deneb** visual.
3. **Build visual → Values** ← `state`, `rate_ratio`, `rr_lcl`, `rr_ucl`, `action`, `action_color`, `rate`, `rest_rate`, `deaths`, `caveat`. For every numeric field, use the down arrow → **Don't summarize**.
4. **Filters on this visual** → `is_priority` = **True**.
5. On the visual: **… → Edit** → choose **Vega-Lite** → **Empty specification** → **Create**.
6. Open the **Specification** tab, delete its contents, paste all of `Q1_geo_prioritization_priority_chart_deneb.json` → **Apply** (or Ctrl+Enter) → **Back to report**.

---

## 7. Evidence checklist table

1. Click an empty area → **Table** visual.
2. **Build visual → Columns** — add in this order. To rename a column in this visual, double-click its field in the Columns well.

   | Field (`Q1_geo_prioritization_states`) | Rename to |
   |---|---|
   | `priority_rank` | # |
   | `state` | State |
   | `action` | Action |
   | `rate` | Rate |
   | `excess_label` | vs rest of US |
   | `deaths` | Deaths 2018–24 |
   | `years_label` | Years above |
   | `chk_specific_mark` | Parkinson's-specific |
   | `chk_underlying_mark` | Holds as underlying cause |
   | `chk_model_mark` | Model-confirmed |
   | `p_sexes_label` | P(≥ 10 %) women · men |
   | `caveat` | Main caveat |

   Numeric fields must show the values themselves: down arrow → **Don't summarize**. Otherwise Power BI adds a total row.
3. **Filters on this visual** → `is_priority` → **True**.
4. Click the **#** column header to sort ascending (the dashboard order: action category, then rate ratio).
5. **Colour the Action cells:** **Format visual → Cell elements** → *Apply settings to* **Action**:
   * **Background color** On → **fx** → *Format style* **Field value** → `Action Color` → OK.
   * **Font color** On → **fx** → **Field value** → `Action Font Color` → OK (white text on dark red).
6. **Format visual → Totals** → Off.
7. **Format visual → Specific column**: set **Alignment Center** for the numeric and ✔/✘ columns. **Column headers → Text wrap** On, **Values → Text wrap** On.
8. Widen **Main caveat** by dragging its header edge. It should be the widest column.
9. **General → Title** → "Priority states: evidence checklist".

---

## 8. Interactions and finishing touches

* **Cross-filtering:** the notebook dashboard has no click-to-filter. To match it, select the map → ribbon **Format → Edit interactions** → click the **None** icon (⊘) above the chart and the table. Repeat for the chart and the table. Leave the **slicer** interactions at *Filter*. Keeping cross-highlighting is a reasonable Power BI extra.
* **Footnote:** **Insert → Text box** at the bottom:
  *"Source: CDC WONDER Multiple Cause of Death, 2018–2024; G20 anywhere on the death certificate; rates per 100,000 age-adjusted to the 2000 US standard; comparator = rest of the US. These are states where Parkinson's appears more often on death certificates than expected — not a direct measure of disease burden (see notebook section 9)."*
* **Lock the layout:** **View → Lock objects**.
* Select **All persons** in the slicer and **save**.

---

## 9. Check the dashboard against the notebook

1. Add a temporary **Table** visual with:
   * `Q1_geo_prioritization_scope[scope_label]`
   * `US Rate`
   * `Priority States`
   * `Investigate First States`
   * `Investigate First Share`
   * `Check Priority Count`
   * `Check Investigate First Count`
2. Select the table and set **Edit interactions** from the slicer to **None** on it, so all three rows show.
3. The values must match:

   | Sex | US rate | Priority | Investigate first | Share of US deaths | Checks |
   |---|---|---|---|---|---|
   | All persons | 13.9 | 17 | 6 | 13.5 % | OK, OK |
   | Women | 9.1 | 16 | 3 | 9.4 % | OK, OK |
   | Men | 20.8 | 18 | 6 | 8.4 % | OK, OK |

4. Switch the Sex slicer between All persons, Women and Men. The title, KPI captions ("(women)"/"(men)"), map colours, chart bars and table rows should all change together.
5. Spot-check one state: with **All persons** selected, Nebraska should be *Investigate first*, +35 % (1.35×), 3,185 deaths, 7/7 years, ✔ ✔ ✔.
6. Delete the temporary table.

---

## 10. Troubleshooting

| Problem | Fix |
|---|---|
| Visuals don't change with the Sex slicer | Check the step 3a relationships. The slicer must use `scope_label` from the **scope** table, not from the states table. |
| KPI cards show blank | The slicer has no selection or more than one. Turn on single select / force selection, and pick one option. |
| KPI shows "MISMATCH" or wrong numbers | A table was loaded under a different name, or `is_priority` loaded as text. Re-check the query names (2b) and data types. |
| Chart or table shows sums or a total row | Set the numeric fields to **Don't summarize** (3b) and turn **Totals** off. |
| Map states blank or wrong | In Shape map, **View map keys** and switch Location between `state_abbr` and `state`. For Azure/Filled maps, set the Data category (3b) and use `map_location`. |
| Map/Azure visuals disabled | Your admin has disabled map visuals. Use Shape map. |
| Dropdown order is Men, Women, All persons | Set **Sort by column** on `scope_label` → `scope_order`. |
| Action legend/table order looks alphabetical | Set **Sort by column** on `action` → `action_order` in both tables. |
| ✔/✘ characters look wrong | Load the CSVs with UTF-8 encoding (65001, as in the M code). |

---

## Notes

* The **Women** and **Men** views use their own sex-specific rates, rest-of-US comparators, all-cause context, underlying-cause tests and model fits. They are not the all-persons results filtered. The `P(≥ 10 %) women · men` column shows both sexes in every view, as in the notebook.
* Keep the caveats from notebook section 9 next to the dashboard when sharing it. The shortlist shows where Parkinson's appears more often on death certificates than expected. It flags states for a closer look and is not, on its own, a basis for setting priorities.
