# Computational environment

Use the repository virtual environment and its documented editable installation. The study used Python 3.14.6 with pandas, NumPy, PyArrow, exchange-calendars, Matplotlib and pytest. See the exact installed versions in [the verification receipt](../provenance/verification.json). The project Pylance basic profile uses the installed VS Code Pylance distribution and the repository interpreter. No additional dependencies, credentials, external market data or network access are required for the analytical commands.

The reference archives and funded ledgers are local research artifacts. Supply the authenticated files in [the input manifest](../INPUT_MANIFEST.csv) in their project-relative locations. Run from the repository root. Matplotlib requires a writable cache directory. The pandas Arrow reader may print a sandbox CPU-probe warning on macOS.
