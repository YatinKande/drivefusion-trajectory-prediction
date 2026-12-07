# Publish the repository (no local execution required to display saved results)

1. Extract the ZIP and open the `DriveFusion-DataScience` folder, not the ZIP itself.
2. Log in to GitHub and visit https://github.com/new. Name it `drivefusion-trajectory-prediction`. Description: Vehicle trajectory forecasting and probabilistic state estimation | Python, scikit-learn, Kalman filtering, C++17. Start private if you still need to review the code. Do not initialize with a README or license: the package includes its README.
3. With Git installed, open a terminal in the extracted folder. Run:

```sh
git init
git add .
git status
git commit -m "Add trajectory forecasting portfolio prototype"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/drivefusion-trajectory-prediction.git
git push -u origin main
```

Replace YOUR_USERNAME, and configure Git identity if asked. Authenticate in the browser. Review staged files before committing; never include credentials or employer data. Alternative: GitHub Desktop > File > Add Local Repository (create a repository there if needed), commit and publish. The web upload interface may omit hidden files or directories; Git is more reliable. Do not upload the ZIP itself.
4. Open README and notebook in GitHub: saved figures and outputs should render without running any code. The `results` folder is already committed-ready. The CI workflow runs unit tests when pushed, but has not been executed on GitHub yet.
5. Suggested topics: autonomous-driving, trajectory-prediction, machine-learning, data-science, kalman-filter, python, cpp, ngsim.
6. Make public and pin to your GitHub profile only when you have reviewed the source and attribution. Keep the synthetic label visible. Do not represent this starter as a completed university assignment or claim real NGSIM evaluation unless you actually do that work.
7. Use the repository URL as the project hyperlink in your resume once public and your contributions are documented.
