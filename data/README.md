# Dataset and provenance

`synthetic_trajectories.csv` is a generated dataset, **not recorded vehicle data**. It contains 160 simulated vehicle IDs, 120 consecutive observations each (10 Hz), and 19,200 rows. The deterministic generator (`python -m src.simulate`) uses seed 42, smooth longitudinal motion and simplified lateral lane changes. Units: metres; `frame` is an integer time index. Vehicles are independent, with no interaction, road geometry, perception sensor frames, or calibrated traffic physics. Negative or unrealistic terminal speeds are possible under the simple acceleration model; this is an algorithmic benchmark, not realistic traffic simulation.

## External real-world dataset (not bundled or evaluated)

Source: U.S. DOT / FHWA, Next Generation Simulation (NGSIM) Vehicle Trajectories and Supporting Data. https://data.transportation.gov/Automobiles/Next-Generation-Simulation-NGSIM-Vehicle-Trajector/8ect-6jqj

The official source describes trajectory records extracted from roadway video. In the portal select one site **and one recording period**, export CSV, and save as `data/ngsim_raw.csv`. Do not mix recordings with reused Vehicle_ID values. Required columns are Vehicle_ID, Frame_ID, Local_X and Local_Y. Local_X/Y are in feet; the adapter converts to metres. Verify 10 Hz sampling and recording identity before running. Avoid downloading the entire multi-site export for a small experiment. Use the portal's metadata and data terms for any redistribution. Network access failed during package creation; no NGSIM rows or results are claimed.

Optional public example code for background: https://github.com/cemsaz/NGSIM-trajectory-animation (MATLAB visualization; not included/copied). The Python adapter and models in this repository are independently authored starter code. No third-party project output is represented as this project's work.
