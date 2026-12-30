---
title: "Using Brinkpy in a Jupyter Notebook"
description: "Run Brinkpy from Jupyter notebook cells, on your computer or in Google Colab: install, sign in, write a problem file in a cell, and show the results and plots."
---

# Using Brinkpy in a Jupyter Notebook

A Jupyter notebook keeps the problem, the commands that run it, and the results in one document, which suits course assignments and lecture examples. Brinkpy runs from a notebook cell: a command that starts with an exclamation mark, such as `!brinkpy analyze`, runs as it would in a terminal, and its output appears below the cell. The results are then available to the Python code of the next cells.

This page applies to Jupyter on your computer, in JupyterLab, Jupyter Notebook, or the notebooks of VS Code, and to [Google Colab](https://colab.research.google.com/). It was tested in VS Code notebooks on macOS and in Colab. To run Brinkpy in a browser without a notebook, see [Running Brinkpy in a Browser](browser.md).

## Installing Brinkpy

Install Brinkpy in a cell with `%pip`, which installs it in the Python that the notebook runs on:

```python
%pip install brinkpy
```

Then restart the notebook's kernel, its Python process: in JupyterLab, select **Kernel**, then **Restart Kernel**, in VS Code, select **Restart** in the notebook's toolbar, and in Colab, select **Runtime**, then **Restart session**. Colab starts with an older version of Matplotlib already loaded, and the plots Brinkpy returns open only with the version it installs.

Brinkpy reads and writes its `problems/`, `profiles/`, and `results/` folders in the notebook's folder, which is its project folder. In Colab, that's `/content`, which is deleted when the session ends (see [Google Colab](browser.md#google-colab)).

## First Run

Run each command in a cell of its own:

1. Copy the packaged examples into `problems/`:

    ```python
    !brinkpy examples copy
    ```

2. Sign in. On your computer, the sign-in page opens in your browser. Colab runs on a computer of Google's, which can't open a page in your browser, so there select the link that Brinkpy prints, sign in in the new tab, and return to the notebook. The cell finishes by itself once you have signed in.

    ```python
    !brinkpy user auth
    ```

3. Accept the Terms of Service. The first command shows the link to the terms. After you read them, the second records your acceptance:

    ```python
    !brinkpy user terms
    ```

    ```python
    !brinkpy user terms --yes
    ```

4. Run an analysis, giving the problem file with `--problem-file`:

    ```python
    !brinkpy analyze --problem-file problems/BeamPlasticMoment.py -s -m
    ```

On your computer, `brinkpy analyze` without `--problem-file` opens the usual file dialog. On a Jupyter server without a screen, Brinkpy can't ask which file to use, so give it with `--problem-file`.

## Writing a Problem File in a Cell

A cell that starts with `%%writefile` saves the rest of the cell as a file, so the problem can stay in the notebook. To start from an example, copy the contents of a packaged problem file, such as `problems/BeamPlasticMoment.py`, into a cell, and add a first line with the name of the new file:

```text
%%writefile problems/MyBeam.py
(the contents of the problem file)
```

Run the cell to save the file, then run the problem:

```python
!brinkpy analyze --problem-file problems/MyBeam.py
```

After each change to the problem, run the `%%writefile` cell again before the analysis. See [Problem Definition](../problem-authoring/index.md) for what a problem file contains.

## Results in the Notebook

Each run saves its result files in a timestamped folder in `results/` (see [Result Files](results-files.md)). The run folders sort by date and time, so the last one is the newest. The JSON file holds the results as Python data. For example, the reliability index and the probability of failure of the newest analysis:

```python
import json
from pathlib import Path

run = sorted(Path("results").glob("*/*/"))[-1]  # the newest run folder
data = json.loads(next(run.glob("*.json")).read_text())
results = data["AnalysisResults"]["components"]["LSF"]
print("FORM:", results["FORMdata"]["beta"], results["FORMdata"]["pf"])
print("SORM:", results["SORMdata"]["beta"], results["SORMdata"]["pf"])

mc = data["SimulationResults"]["MonteCarlo"]
print("Monte Carlo:", mc["beta"], mc["pf"], "coefficient of variation:", mc["cv"])
```

For a problem with one limit state function, its FORM and SORM results are under `LSF`. `SORMdata` is there only when the run included SORM (`-s`), and `SimulationResults` only when it included Monte Carlo, with `-m` or with `simulate`. A `simulate` run that doesn't include FORM has no `AnalysisResults`. The other values of the results tables, described in the [Results Tables Reference](../problem-authoring/results-tables.md), are in the same dictionary.

To show the plots of the newest run below a cell, use `show_plots`:

```python
from brinkpy.notebook import show_plots

show_plots()
```

For an earlier run, give its folder, such as `show_plots("results/2026-12-30/11-37-35")`. When a command tries to open plot windows, as `brinkpy plots` and `--open-results` (`-o`) do, Brinkpy prints the line to paste into a cell. If the notebook still has an older Matplotlib loaded, `show_plots` says so and asks you to restart the kernel, as in [Installing Brinkpy](#installing-brinkpy).

To open the Excel workbook and the PDF file on your computer, add `-o` to the command. In Colab, download them from the **Files** panel (see [Result Files and Plots](browser.md#result-files-and-plots)).

## What Works Differently in a Notebook

A notebook cell shows the output of a command but, in Jupyter on your computer, can't pass it a typed answer. Where Brinkpy would ask a question in a terminal, it tells you what to run instead:

| In a terminal, Brinkpy | In a notebook cell, it |
|---|---|
| Asks you to type `yes` to accept the Terms of Service. | Says to run `brinkpy user terms --yes`. |
| Offers to copy the examples when `problems/` is empty. | Says to run `brinkpy examples copy`. |
| Lists the problem files to choose from, where no file dialog can open. | Says to give the file with `--problem-file`. |
| Asks you to confirm `brinkpy profile delete`. | Leaves the profile and says how to delete it. |
| Opens the plots in windows. | Prints the line that shows them in a cell. |

Colab passes typed answers to commands, so there Brinkpy asks its questions as it would in a terminal.

A notebook also makes it easy to run a problem many times, for example in a loop over the mean of a variable. Each run counts toward the [usage limits](index.md#usage-limits): 20 runs a minute and 500 a day, with 2 in progress at a time.
