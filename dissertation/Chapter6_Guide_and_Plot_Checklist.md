# Chapter 6: Discussion of Results — Guide and Plot Checklist

This document supports writing **Chapter 6: Discussion of Results** in line with your university’s requirements. It maps your Chapters 1–5 content to discussion points, research objectives, and (where applicable) hypothesis-style claims, and lists **notebook plots to capture** for the thesis.

---

## 1. University requirements (quick reference)

| Requirement | What to do in Chapter 6 |
|-------------|--------------------------|
| **(a)** Discuss results of *previous* chapters; no new work | Only refer to findings already presented in Ch2–Ch5. Do not introduce new experiments or results. |
| **(b)** Explain results of *your* work | Focus on your empirical results (metrics, figures, tests). Keep literature citations minimal; major references belong in Ch2. |
| **(c)** Link results to research objectives | For each specific objective (Ch1), state what was found and how the evidence meets it. |
| **(d)** If hypotheses were made, validate them | Your thesis uses **objectives** rather than formal H₀/H₁. Treat “research propositions” implied by the objectives and validate them with your results. |

---

## 2. Suggested Chapter 6 structure (sections)

### 6.1 Introduction (short)

- State that this chapter discusses the findings and achievements of the study.
- Clarify that the discussion is based on results already presented in Chapters 3 (methodology/results), 4 (system design), and 5 (implementation and testing).
- Briefly list what will be covered: (i) findings relative to research objectives, (ii) validation of the research propositions/objectives, (iii) how the results address the problem statement (Ch1), and (iv) main achievements including the dashboard.

---

### 6.2 Findings and achievements (requirement a)

Summarise **your** results only (no new work). Organise by theme:

**6.2.1 Structural break and data**

- **Finding:** Structural break at/near March 2020 was confirmed (e.g. ADF, Chow, CUSUM from Ch3/notebook).
- **Achievement:** Clear separation of pre-COVID training, Test A (normal), Test B (disruption), and recovery evaluation period.

**6.2.2 Baseline model comparison (Phase 1)**

- **Finding:** Under normal conditions (Test A), hybrid models (LSTM-ARIMA, SVM-ARIMA) versus ARIMA — report your actual RMSE/MAE and which model(s) performed best.
- **Finding:** Under COVID disruption (Test B), all models degraded; report extent of degradation and relative ranking.
- **Achievement:** Two reference points (normal vs disrupted) as stated in the abstract/objectives.

**6.2.3 Anomaly mitigation strategies (Phase 2)**

- **Finding:** Among No Mitigation, Strategy 1 (Exclusion), Strategy 2 (Synthetic replacement), Strategy 3 (LSTM imputation), which strategy (and with which model) achieved the best RMSE/MAE on the recovery holdout (July–Oct 2021).
- **Finding:** Best combination reported in your notebook (e.g. LSTM-ARIMA under Strategy 1: RMSE ≈ 13.77 kW, MAE ≈ 10.53 kW).
- **Achievement:** Evidence-based comparison of mitigation strategies under a common evaluation period.

**6.2.4 Statistical significance (Diebold–Mariano)**

- **Finding:** DM test results (Phase 1: Test A and Test B; Phase 2: within-strategy and within-model). Which pairwise differences were statistically significant (p < 0.05)?
- **Achievement:** Not only point estimates but statistically tested comparisons.

**6.2.5 Deployed system**

- **Finding:** The dashboard (Ch4–Ch5) successfully delivers: (i) KPI overview, (ii) LSTM-ARIMA (Strategy 1) forecasts via API, (iii) evaluation API with cleaning pipeline and baseline metrics.
- **Achievement:** An operational tool for Strathmore University energy managers.

---

### 6.3 Meeting the research objectives (requirement c)

Map **each specific objective** from Chapter 1 to your results. Use a short subsection per objective.

| Objective (Ch1) | Evidence to cite in Ch6 |
|-----------------|-------------------------|
| **i.** Compare baseline performance (ARIMA vs LSTM-ARIMA vs SVM-ARIMA) under normal conditions using pre-pandemic data | Phase 1, Test A: table of RMSE/MAE by model; DM tests; state which model(s) were best and by how much. |
| **ii.** Evaluate three anomaly mitigation strategies for COVID-19 disruptions | Phase 2: performance table (RMSE/MAE) by strategy and model; which strategy improved most over “No Mitigation”. |
| **iii.** Assess differential impact of mitigation strategies on traditional vs hybrid models | Phase 2: compare ARIMA vs LSTM-ARIMA vs SVM-ARIMA *within* each strategy; and compare strategies *within* each model (DM Set A and Set B if you ran them). |
| **iv.** Deploy an interactive energy-monitoring dashboard | Ch4–Ch5: architecture, three pages (Overview, Forecast, Evaluate), forecast API, evaluation API, screenshots. |

**Suggested wording pattern:**  
“Specific Objective i was to compare baseline forecasting performance under normal operating conditions. This was addressed in Phase 1 using Test A (Jan–Feb 2020). The results showed that [e.g. LSTM-ARIMA achieved the lowest RMSE/MAE]. The Diebold–Mariano test indicated [e.g. that the hybrid model was significantly more accurate than ARIMA at α = 0.05]. Thus, Objective i is met.”

Repeat for objectives ii, iii, and iv.

---

### 6.4 Validation of research propositions (requirement d — “if hypothesis were made”)

Your thesis does not state formal null/alternative hypotheses; it states **general and specific objectives**. To satisfy “if hypothesis were made, validate them”:

**Option A — Frame as “research propositions”**

- **Proposition 1 (from Obj. i):** Under normal conditions, hybrid models (LSTM-ARIMA, SVM-ARIMA) outperform traditional ARIMA.  
  **Validation:** Phase 1 Test A results and DM tests; state whether supported or not.

- **Proposition 2 (from Obj. ii):** Anomaly mitigation strategies improve post-pandemic forecasting compared with no mitigation.  
  **Validation:** Phase 2 comparison of each strategy vs No Mitigation (RMSE/MAE and, if available, DM).

- **Proposition 3 (from Obj. iii):** The relative advantage of hybrid over traditional models depends on the mitigation strategy used.  
  **Validation:** Phase 2 results by strategy and model; describe whether the “best” model or the size of improvement varied by strategy.

- **Proposition 4 (from Obj. iv):** An interactive dashboard can operationalise the best-performing model for use by energy managers.  
  **Validation:** Ch4–Ch5: deployed dashboard, forecast and evaluation APIs, and (if applicable) any usability/validation from Ch5.

**Option B — State explicitly**

- Add one short paragraph in 6.1 or 6.4: “This study was framed by research objectives rather than formal statistical hypotheses. The following subsections treat each objective as a testable proposition and assess the extent to which the empirical results support it.”

Then in 6.3/6.4, for each objective, state clearly: “This result supports / partially supports / does not support the proposition that …”

---

### 6.5 Addressing the problem statement (requirement c, extended)

Chapter 1 problem statement centres on:

- Lack of systematic methodologies for handling structural breaks in university electricity forecasting.
- Uncertainty for energy managers about model choice and data treatment in post-pandemic scenarios.
- Need for performance benchmarks under normal and disrupted conditions and for anomaly mitigation.

**In 6.5, explicitly state:**

1. **Structural break:** Your structural break tests (ADF, Chow, CUSUM) provided empirical justification for treating March 2020 as a break and for using separate test periods (normal vs disrupted vs recovery).
2. **Model selection:** Phase 1 and Phase 2 results, plus DM tests, give evidence-based guidance on which model (and under which strategy) performs best for your data.
3. **Data treatment:** Phase 2 compared three mitigation strategies plus no mitigation; the best strategy (e.g. Exclusion with LSTM-ARIMA) is identified and deployed in the dashboard.
4. **Operational tool:** The dashboard translates these findings into a usable tool (visualisation, forecasting, evaluation), reducing the “uncertainty” described in the problem statement.

---

### 6.6 Summary of achievements and limitations (optional but recommended)

- **Achievements:** (1) Comparative framework (ARIMA vs two hybrids) under identical conditions; (2) Three mitigation strategies evaluated on a common holdout; (3) Statistical testing (DM) of differences; (4) Deployed dashboard with forecast and evaluation APIs.
- **Limitations:** Acknowledge limitations already mentioned in Ch3/Ch5 (e.g. weather/solar excluded, single site, computational constraints on full LSTM/SVR cross-validation, uncertainty quantification not in dashboard). Do not introduce new results here.

---

## 3. Screenshots to take from the notebook

Run **`Thesis_walter_march_2.ipynb`** from top to bottom (or at least through the sections below). For each item, **run the cell**, then either use the notebook’s **Save figure** option or ensure the cell uses `plt.savefig('...')` so the file is written. Copy the resulting PNGs into your thesis figure folder (e.g. `Chapter6/Figs/` or `Chapter3/Figs/`) and reference them in the thesis. Use **150 dpi** or higher for print quality.

### 3.1 Essential (use in Chapter 6 and/or Chapter 3)

| # | What to capture | Where in notebook | Filename (notebook saves as) |
|---|----------------|-------------------|------------------------------|
| 1 | **Phase 1 baseline** — Two panels: Test A (Actual vs ARIMAX vs LSTM-ARIMA vs SVM-ARIMA) and Test B (same). | Search for `phase1_baseline_results.png` or the cell that plots `test_a`, `test_b` with the three model forecasts. | `phase1_baseline_results.png` |
| 2 | **Phase 2 mitigation strategies** — Four time series: actual (grey) vs No Mitigation, Strategy 1 (Exclusion), Strategy 2 (Synthetic), Strategy 3 (LSTM imputation) on recovery period. | Search for `phase2_mitigation_strategies.png` or the cell that plots `y_strategy1`, `y_strategy2`, `y_strategy3`. | `phase2_mitigation_strategies.png` |
| 3 | **Phase 2 performance bars** — Bar chart of RMSE (and/or MAE) by Strategy and Model. | Search for `phase2_performance_bars.png`. | `phase2_performance_bars.png` |
| 4 | **Phase 2 forecast comparison** — One panel per strategy: actual vs ARIMAX vs LSTM-ARIMA vs SVM-ARIMA on evaluation period. | Search for `phase2_forecast_plots.png`. | `phase2_forecast_plots.png` |

### 3.2 Supporting (EDA / structural break — for Ch3 or Ch6)

| # | What to capture | Where in notebook | Filename |
|---|----------------|-------------------|----------|
| 5 | **Full series + structural break line** — Hourly active power with vertical line at 2020-03-01. | EDA section; cell with `plt.axvline(pd.Timestamp('2020-03-01'))` and `savefig('eda_full_series.png')`. | `eda_full_series.png` |
| 6 | **Seasonality profiles** — Average active power by hour of day and by day of week (two subplots). | Cell with `eda_seasonality_profiles.png`. | `eda_seasonality_profiles.png` |
| 7 | **Missing data analysis** — Panels for missingness (e.g. by time, by variable). | Cell with `savefig('eda_missing_values.png')`. | `eda_missing_values.png` |
| 8 | **Seasonal decomposition** — Trend, seasonal, residual (if you reference it). | Cell with `decomp.plot()` (no savefig; use screen capture or add `plt.savefig('ch6_decomposition.png')`). | `ch6_decomposition.png` (add savefig if needed) |

### 3.3 Optional

| # | What to capture | Note |
|---|----------------|-----|
| 9 | **Correlation heatmap** (raw or retained variables) | Only if you discuss variable relationships in Ch6. |
| 10 | **ACF/PACF** of active power or residuals | Only if you discuss ARIMA identification in the thesis. |

### 3.4 Where figures are saved

By default the notebook writes files to the **current working directory** (usually the folder containing the notebook). After running the notebook, look there for `phase1_baseline_results.png`, `phase2_mitigation_strategies.png`, `phase2_performance_bars.png`, `phase2_forecast_plots.png`, and `eda_*.png`. Copy them into your LaTeX figure path (e.g. `final latex/.../Chapter6/Figs/`) and reference with `\includegraphics{...}`.

---

## 4. Ready-to-use tables (LaTeX)

The file **`Chapter6_Tables.tex`** in this folder contains thesis-ready LaTeX tables generated from your notebook outputs. You can **\input{}** it in Chapter 6 (or Chapter 3) or copy individual tables into your chapter files. Required packages: `booktabs`, `float`.

| Table label | Description | Use in |
|-------------|-------------|--------|
| `tab:structural_break` | ADF, CUSUM, Chow test results (break at 2020-03-01) | Ch3 or Ch6 |
| `tab:phase1_baseline` | Phase 1 RMSE/MAE by model and condition (Test A, Test B) | Ch6 (and optionally Ch3) |
| `tab:phase2_mitigation` | Phase 2 RMSE/MAE/train time by strategy and model | Ch6 |
| `tab:phase2_best` | Best combination: LSTM-ARIMA, Strategy 1, RMSE 13.77, MAE 10.53 | Ch6 |
| `tab:dm_phase1` | Phase 1 DM tests (Test A and Test B) | Ch6 |
| `tab:dm_phase2_setA` | Phase 2 DM Set A: model comparison within each strategy | Ch6 |
| `tab:dm_phase2_setB` | Phase 2 DM Set B: strategy comparison within each model (selected pairs) | Ch6 |
| `tab:phase2_mae_improvement` | MAE % change vs No Mitigation by model and strategy | Ch6 |

Update each `\label{...}` to match your thesis numbering (e.g. `tab:ch6_phase1_baseline`) and ensure caption numbering is consistent with your document.

---

## 5. Flow of Chapter 6 (logical order)

1. **6.1 Introduction** — What this chapter does; no new work; list of topics.
2. **6.2 Findings and achievements** — Your results only: structural break, Phase 1 comparison, Phase 2 strategies, DM tests, dashboard.
3. **6.3 Meeting the research objectives** — Objective-by-objective: what was done (which chapter/section) and what was found (evidence and conclusion).
4. **6.4 Validation of research propositions** — Treat objectives as propositions; state supported / partially supported / not supported with reference to specific results.
5. **6.5 Addressing the problem statement** — How the findings reduce the gaps (methodology, model choice, data treatment, operational tool).
6. **6.6 Summary and limitations** — Bullet-point achievements; short recap of stated limitations (no new experiments).

---

## 6. Checklist before submission

- [ ] All results cited in Ch6 appear in Ch3/Ch4/Ch5 or in the notebook (no new work).
- [ ] Each specific objective (i–iv) has a clear “met / partially met” statement with evidence.
- [ ] Research propositions (or objectives as propositions) are explicitly validated in 6.4.
- [ ] Problem statement (Ch1) is explicitly linked in 6.5.
- [ ] Plots listed in Section 3 are captured and saved; key ones are referenced in Ch6 (and optionally in Ch3).
- [ ] Figure numbers and captions in the thesis are consistent (e.g. “Figure 6.1”, “Figure 6.2”).
- [ ] Literature is not re-reviewed in Ch6; citations are minimal and only to support interpretation of your results.

---

*Document prepared to support systematic writing of Chapter 6 and consistent capture of notebook outputs for the thesis.*
