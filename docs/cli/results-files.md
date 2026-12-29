---
description: "Where Brinkpy saves the results of each run and what each file contains: the Excel workbook, the problem JSON file, the PDF of the plots, and the pickle file."
---

# Result Files

Every run of `analyze`, `design`, or `simulate` saves its output files in a new folder inside `results/` in your project folder.

## Where Results Are Saved

Each run gets its own folder, named after the date and time of the run:

```text
results/<YYYY-MM-DD>/<HH-MM-SS>/
```

Inside that folder, files are named:

```text
<ProblemName>-<suffix>.<ext>
```

- `<ProblemName>` is the `Name` key of the problem definition, with each space and dot, and each character that Windows doesn't allow in file names (`/ \ : * ? " < > |`), replaced by an underscore. For example, `"Pile Axial Capacity"` becomes `Pile_Axial_Capacity`.
- `<suffix>` is the last 5 characters of the server request ID. It changes on every run.
- `<ext>` is the file type (see below).

The profile file is the exception. It is saved as `profile-<suffix>.yaml`.

## What Each File Contains

| File | Contents | Saved when |
|---|---|---|
| `.xlsx` | Summary of the results for the command you ran | `save_excel_summary` is `true` (default) |
| `.pdf` | All plots generated during the run | `save_plots_to_pdf` is `true` (default) and the run produces plots |
| `.pickle` | The same plots as Matplotlib figure objects, which you can reopen and edit | `save_plots_to_pickle` is `true` (default) and the run produces plots |
| `.json` | The problem definition, the values and settings Brinkpy derived from it (such as distribution parameters and correlation matrices), and all results | Always |
| `.py` | A copy of your original problem file | Always |
| `profile-<suffix>.yaml` | The profile used for the run, with every option including the defaults, and the command line of the run as a comment at the top | Always |

The PDF file has one page per plot, in the order Brinkpy made them. The worked examples in this documentation number their figures by these pages, so a page that shows only some of the plots skips numbers.

The Excel file is the main place to read your results. The JSON file contains the same results in raw form, so most users will not need it.

The `.py` and `.yaml` files are saved so that each results folder is self-contained. They let you check the problem setup and settings that produced the results, and repeat the run later. They are also a useful reference when learning how problem files and profiles work.

The saved profile starts with the command of the run, for example:

```yaml
# Saved from the run: brinkpy analyze myprofile --include-sorm --plot-rfad
```

To repeat the run, copy the profile into `profiles/` under the profile name in that command, or under a new name you then use in the command. The command options, such as `--include-sorm`, come from the command line, not from the profile.

## Choosing Which Files Are Saved

Three options in the `reporting_options` section of your profile control which files are created. All three are `true` by default:

```yaml
reporting_options:
  save_plots_to_pdf: true
  save_plots_to_pickle: true
  save_excel_summary: true
```

Set an option to `false` in your profile to skip that file. See [Reporting Options](../profiles/profile-reference.md#reporting-options) for details.

## Opening Saved Plots

To open the results automatically when a run finishes, including the plots, add `--open-results` (`-o`) to the command.

To reopen the plots of an earlier run, use the `plots` command:

```bash
brinkpy plots
```

A file picker opens at the most recent run in `results/` that saved plots, where you choose a `.pickle` file. The figures open in Matplotlib windows. Press Enter in the terminal to close them. Where no window can open, as in a cloud environment, `brinkpy plots` prints the path of the most recent run's PDF instead (see [Result Files and Plots](browser.md#result-files-and-plots)). To skip the file picker, give the path of the file:

```bash
brinkpy plots results/2026-10-30/14-05-12/Beam_Plastic_Moment_Correlated-ab12c.pickle
```

!!! warning "Open only pickle files that Brinkpy created"
    Loading a pickle file can run code stored in it. Open only `.pickle` files from your own Brinkpy runs, never files from an unknown source.

### Editing Saved Plots

To edit the figures, for example to change labels or styles for a report, load the `.pickle` file in Python:

```python
import pickle
import matplotlib.pyplot as plt

with open("results/2026-10-30/14-05-12/Beam_Plastic_Moment_Correlated-ab12c.pickle", "rb") as f:
    figures = pickle.load(f)  # a list of Matplotlib figures

for fig in figures:
    plt.figure(fig.number)
plt.show()
```

Replace the path with the one for your run. Once loaded, the figures can be edited like any other Matplotlib figure. Run the script in the same Python environment where Brinkpy is installed.

!!! note "Matplotlib and NumPy versions"
    A pickle file opens only with the same Matplotlib minor version that created it (for example 3.11.x) and with NumPy 2. Brinkpy installs those versions. If you install Brinkpy into an environment that already has another Matplotlib version, or upgrade Matplotlib later, the plots may not open. `brinkpy plots` then says which version the file needs. To open the plots, install that version, for example `pip install "matplotlib==3.11.*"`, or open the PDF file of the run, which shows the same plots with any software. The plots in the PDF file are vector graphics, so a vector editor such as Inkscape or Adobe Illustrator can also change their labels and styles, with no version requirement.

## Design Runs

`design` runs do not generate plots, so no `.pdf` or `.pickle` file is created for them.

!!! info "API-side file retention"
	The API deletes the problem file and the result files when the run ends (see [Data handling](../index.md#execution-model)).
