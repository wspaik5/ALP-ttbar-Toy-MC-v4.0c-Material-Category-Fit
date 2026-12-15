# ALP–tt̄ Toy MC v4.0c — Material Categories in a 17 MeV Displaced ALP Dielectron Search (Exploratory Pilot)

Won Shik Paik · Independent Researcher, Auckland, New Zealand · 16 December 2026

v4.0c is an **exploratory toy Monte Carlo pilot**, separate from the v4.0b registration and its outcomes. It asks whether near/far material categories improve a binned dielectron mass analysis using exactly the same candidates after a fixed full-tag cut. The 17 MeV benchmark, simplified VELO geometry, and conversion background come from v4.0b. This is a single-setting toy study and contains no collision data.

## Headline result

| Method | Nominal expected signal-strength upper-limit indicator |
|---|---:|
| One mass spectrum, full-tag cut | 0.006254 |
| Near/far joint fit, same full-tag cut | 0.005796 |
| Near/far joint fit, final full-tag cut released | 0.011957 |

The matched comparison gives a ratio of about **0.927**, or **7.3% lower** in this pilot. The third row keeps the inherited conversion-tail trimming and drops only the final full-tag threshold. It is a separate diagnostic. All limits are dimensionless and refer to the toy signal normalisation.

## Reproduce

Python and package versions used for the archived run are listed in `requirements.txt` and below. Extract the ZIP with its directory structure intact and run these commands from the package root.

```sh
python -m pip install -r requirements.txt
python pilot.py --output rerun.json
python verify_results.py rerun.json
```

The run uses v4.0b A1, event arm M, overlay x = 0, calibration seed 460 and evaluation seeds 450–457. The upstream scan sets the full-tag threshold of 9.0 using seed 460. The pilot then uses fixed 0–60 MeV bins on both selections. The upstream files are included unchanged. The pilot creates a new output and refuses to replace an existing one. It does not invoke the upstream registered runner.

On Linux, the archived run used Python 3.12.16 with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. The optional report generator needs Matplotlib, ReportLab and the DejaVu fonts. For nonstandard font paths set `ALP_REPORT_FONT_DIR`.

```sh
python generate_report.py
sha256sum -c SHA256SUMS
```

Run the checksum command **before** regenerating the archive's PDF or figure, because they are included in the manifest. The report generator writes to a new directory, `rebuilt_report/`, by default.

## Statistical scope

The per-seed histograms are averaged into weighted expected-count templates, one model exposure. Results are from fits to those mean templates. The eight seeds do not constitute eight independent limits. The nominal model treats these templates as known, uses the same background floor of 0.05 in each underlying category-by-mass bin, and sums those bins for the one-category reference. A finite set of 16,000 Poisson experiments per hypothesis is used to approximate a 0.05 modified-frequentist crossing at a background-only median statistic. This can be discrete in sparse bins. The additional 20% background rescaling is a fixed-model diagnostic with a different pseudoexperiment seed, not an uncertainty interval or a profiled background model. See the paper for limitations and the proposed independent validation.

## Archive

- `pilot.py`, `verify_results.py`, `requirements.txt`
- `pilot_results.json` with full configuration, matched weighted histograms and nominal and rescaled limits
- `pilot_run.log` with the archived execution output
- `generate_report.py`, the report PDF and the figure
- `upstream/` with the v4.0b event-generation code and imported reference data
- `SHA256SUMS` with per-file checksums

Parent v4.0b report DOI: [10.5281/zenodo.25177633](https://doi.org/10.5281/zenodo.25177633). Parent v4.0b pre-registration DOI: [10.5281/zenodo.25147235](https://doi.org/10.5281/zenodo.25147235). These identify the source study. This pilot has no assigned DOI in this package.

Code is distributed under MIT, consistent with the supplied parent package's code notice. The report and figures are CC BY 4.0. See `LICENSE`.
