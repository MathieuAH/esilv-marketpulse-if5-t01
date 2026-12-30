# Individual Contribution — Lucas

## Feature 8: Interactive Dashboard

**Pull Request:** https://github.com/MathieuAH/esilv-marketpulse-if5-t01/pull/16  
**Branch:** `feature/issue-8-dashboard`

### Objective

Develop an interactive dashboard to visualize and compare the performance of two financial instruments against a common benchmark index.

### Work Completed

- Developed the dashboard using Dash and Plotly.
- Integrated the dashboard with the existing data retrieval and analytics modules.
- Connected the dashboard to the Yahoo Finance data provider.
- Implemented the visualization of the three financial time series.
- Added comparative performance indicators and graphical representations.
- Ensured compatibility with the existing project architecture.

### Technical Decisions

The dashboard was implemented as a separate application module in `src/app/dashboard.py`, keeping the visualization layer independent from the command-line interface in `src/main.py`.

The dashboard uses the existing `load_yahoo_snapshot()` function to retrieve and process market data.

### Validation

- Verified that the dashboard launches successfully.
- Checked the integration with the Yahoo Finance provider.
- Ran Ruff code quality and formatting checks.
- Ran the automated Pytest suite.

### Outcome

The project now includes a functional interactive dashboard allowing users to compare two financial instruments against a common benchmark through graphical visualizations and performance indicators.

This contribution made the analytical results more accessible and improved the overall usability of MarketPulse.