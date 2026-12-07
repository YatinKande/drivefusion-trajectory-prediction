# DriveFusion | Vehicle Trajectory Prediction & State Estimation

**Python · pandas · NumPy · scikit-learn · Matplotlib · Kalman filtering · C++17**

A data-science research prototype for autonomous-driving motion prediction and probabilistic state estimation. It compares learning-based forecasts with a kinematic baseline and measures state-estimation error under simulated sensor noise. This is an assistant-generated portfolio starter with executed results, not completed university coursework or a production vehicle system.

> **Data status:** All results below use the included seeded synthetic dataset. The public U.S. DOT NGSIM real-world dataset is linked and an ingestion adapter is provided, but the real dataset could not be downloaded or evaluated in the delivery environment. No real-world accuracy or sensor-fusion claim is made.

## Results at a glance

19,200 position records | 160 simulated vehicles | 2,520 training windows | 840 held-out windows | 1-second prediction horizon.

| Forecast method | ADE (m) | FDE (m) | p95 FDE (m) |
|---|---:|---:|---:|
| Constant velocity | 0.3326 | 0.7682 | 1.5598 |
| Ridge regression | 0.0456 | 0.1224 | 0.2261 |
| Random forest | 0.1505 | 0.3229 | 0.9657 |

On this simplified synthetic dataset, Ridge reduced average displacement error by approximately 86.3% against the constant-velocity baseline. The separate synthetic-noise experiment reduced position RMSE from 0.3490 m to 0.2187 m using a causal Kalman filter (37.3%). The forecasting experiment uses clean simulated input, not the filtered observations. These are demonstrations, not road-test measurements. Five Python unit tests passed; the compiled C++17 evaluator reproduced Python FDE values.

![Model comparison on simulated data](results/model_comparison.png)

## Architecture

```mermaid
flowchart LR
 A[Simulated or normalized public trajectories] --> B[Clean and segment contiguous windows]
 B --> C[Group split by vehicle]
 C --> D[Kinematic baseline and ML models]
 D --> E[Holdout ADE FDE and error plots]
 E --> F[C++ independent FDE check]
 A --> G[Separate synthetic noise experiment]
 G --> H[Causal Kalman filter]
 H --> I[Position RMSE]
```

## Analysis and visualizations

Open the [executed Jupyter notebook](notebooks/trajectory_analysis.ipynb) directly in GitHub. Its outputs are embedded; local execution is not required to view them.

![Example future trajectory](results/trajectory_forecast.png)

![Prediction error by horizon](results/horizon_error.png)

![Kalman filter experiment](results/kalman_filter.png)

![Exploratory speed distribution](results/eda_speed.png)

## Repository layout

```
src/                          Python generator, preprocessing and models
notebooks/trajectory_analysis.ipynb  Executed EDA and evaluation notebook
data/                         Included synthetic CSV; public data instructions
results/                      Metrics JSON, predictions CSV, plots and test logs
cpp/fde.cpp                   Independent C++17 metric calculation
tests/                        Five automated tests
.github/workflows/tests.yml   CI configuration (not yet run on GitHub)
docs/                         Methodology and GitHub publishing instructions
requirements.txt              Python dependencies
```

## Reproduce the results (optional before viewing)

From the repository root with Python 3.11+:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.simulate
python -m src.pipeline
```

To run the notebook locally, additionally install `jupyter matplotlib ipython` and launch `jupyter notebook`. To check C++ results independently with GCC:

```bash
g++ -std=c++17 -O2 cpp/fde.cpp -o fde
./fde results/predictions.csv
```

Windows: use a C++17-capable compiler and run the produced executable. The checked run used Python 3.13.5, scikit-learn 1.8.0 and NumPy 2.3.5; exact results can vary slightly across versions. Timing in `metrics.json` excludes loading, feature extraction and I/O.

## Public dataset extension: NGSIM

The Federal Highway Administration's [Next Generation Simulation vehicle trajectories dataset](https://data.transportation.gov/Automobiles/Next-Generation-Simulation-NGSIM-Vehicle-Trajector/8ect-6jqj) contains real vehicle trajectories extracted from roadway video. Use one site and recording period, export CSV, and save to `data/ngsim_raw.csv`. See [dataset instructions](data/README.md) for schema, units and provenance. The adapter is unit-tested on a tiny constructed example, not on the real downloaded data.

```bash
python -m src.ngsim --input data/ngsim_raw.csv --output data/ngsim_normalized.csv
python -m src.pipeline --input data/ngsim_normalized.csv --out results/ngsim
```

Do not use `--synthetic` for real data. Keep new results separate and verify sampling, recording identity, missing observations and licensing. No downloaded dataset files are included.

## Methodology and limits

See [experiment design](docs/METHODOLOGY.md) for windowing, group split, metric formulas and limits. Smooth independent trajectories make this task much easier than actual multi-agent traffic prediction. The project does not perform camera perception, object detection, fusion, planning, control, or embedded deployment. Future work includes NGSIM evaluation, independent site/time holdout, and neural sequence models.

## Publish and customize

See [GitHub upload guide](docs/GITHUB_UPLOAD.md). Review and modify the code before representing it as your own achievement; keep provenance and synthetic labels visible. A public example of NGSIM visualization for further study is [cemsaz/NGSIM-trajectory-animation](https://github.com/cemsaz/NGSIM-trajectory-animation) (not incorporated in this code). No external project code or results were copied. Dataset attribution remains with USDOT/FHWA.
