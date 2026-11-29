# Reproduction environment

The original run used Python 3.14.6 on Apple silicon with NumPy 2.5.3, pandas 3.0.6, PyArrow 23.0.1, SciPy 1.18.1, Matplotlib 3.10.8, exchange-calendars 4.13.2 and torch 2.10.0. The package was installed in the repository virtual environment. A stored forecast panel supplies predictions. The observer imports archived classes through the original package and repository namespace.

For editor-aligned type checking, the measured environment used Pyright 1.1.414 with the VS Code Pylance 2026.4.1 bundled stubs and typeshed. The checker discovers the installed extension under the ordinary VS Code extensions directory. Install that extension for exact editor parity. The empirical run uses a noninteractive Matplotlib backend. No new packages or secrets were added to the project.
