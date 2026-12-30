---
description: "Getting started with the Brinkpy command line: install Brinkpy, copy the example problems, run a first reliability analysis, and read what the terminal shows."
---

# CLI Essentials

This page covers what you need to run Brinkpy from a terminal: a first run step by step, what the terminal shows, where results are saved, and the usage limits.

!!! note "Prerequisites"
    You need Python 3.11 or newer and a working terminal. An IDE is optional but recommended for editing problem files, especially if you are new to Python. If you are starting from scratch, guides such as [Getting Started with Python in VS Code](https://code.visualstudio.com/docs/python/python-tutorial) and PyCharm's [Create and Run Your First Project](https://www.jetbrains.com/help/pycharm/creating-and-running-your-first-python-project.html) walk you through the setup. Outside an IDE, create and activate a virtual environment first (see Python's [venv](https://docs.python.org/3/library/venv.html) documentation). On Windows, Microsoft's [Python setup guide](https://learn.microsoft.com/windows/dev-environment/python) installs Python and VS Code with WinGet. When VS Code asks whether you trust the authors of your project folder, choose to trust it, or the Python extension stays off. When you create a virtual environment, VS Code asks at the top of the window which packages to install. Choose to skip it, or the creation waits.

## What Is a CLI?

A command-line interface (CLI) lets you run software by typing commands in a terminal.

To run an analysis, design, or simulation with Brinkpy, the pattern is:

```text
brinkpy <command> [<profile>] [options]
```

Replace the parts in `< >` with your own values. Parts in `[ ]` are optional. A profile is a named settings file, and Brinkpy includes a built-in one called `default`. Without a profile, Brinkpy uses `default`.

Example:

```bash
brinkpy analyze default --include-sorm --plot-rfad
```

## Choosing a Command

| Command | Use it to | Details |
|---|---|---|
| `analyze` | Estimate the failure probability, the reliability index, and the design point with FORM, with SORM and Monte Carlo as options. | [Analyze](analyze.md) |
| `design` | Calibrate partial factors with Inverse FORM or Inverse SORM, or minimize an objective with reliability-based design optimization. The problem file needs a `DesignProblem` section. | [Design](design.md) |
| `simulate` | Estimate the failure probability, including of rare events, with Monte Carlo simulation, importance sampling as an option, and FORM and SORM to compare. | [Simulate](simulate.md) |

`analyze` and `simulate` can both run FORM and Monte Carlo. Use `analyze` when FORM is the result you need, and `simulate` when the simulation is.

## First-Run Checklist

1. Open a terminal in your project folder. In VS Code or PyCharm, this is the folder or project you opened, and the IDE's terminal already starts there. In a terminal outside an IDE, create the folder and move into it:

    ```bash
    mkdir brinkpy-work
    cd brinkpy-work
    ```

    Brinkpy reads and writes its `problems/`, `profiles/`, and `results/` folders in the folder you run it from, so always run it from your project folder.

2. Install Brinkpy:

    ```bash
    pip install brinkpy
    ```

    To upgrade later, run `pip install --upgrade brinkpy`, and to uninstall, run `pip uninstall brinkpy`. Uninstalling leaves your project folders and your sign-in file in place (see [Authentication Notes](../auth.md#authentication-notes)). The changes in each version are listed in the [release notes](https://github.com/BrinkPy/brinkpy-cli/releases).

3. Confirm the CLI is available and check its version:

    ```bash
    brinkpy --version
    ```

4. Copy the packaged example problems:

    ```bash
    brinkpy examples copy
    ```

5. Run a first analysis and select one of the example problems from the file picker:

    ```bash
    brinkpy analyze
    ```

    The first time you run an analysis, Brinkpy asks you to sign in through your browser.

    To run Brinkpy on a tablet, or on any device with only a web browser, see [Running Brinkpy in a Browser](browser.md). To run it from a notebook, see [Using Brinkpy in a Jupyter Notebook](jupyter.md).

## What the Terminal Shows

The `analyze`, `design`, and `simulate` commands print the same kind of output while they run. This is a first analysis with the `default` profile and the packaged `BeamPlasticMoment.py`:

![Terminal output of a brinkpy analyze run: the profile notice, the command and profile, the options table, the file picker prompt, validation, the request ID, the results folder, the saved files, and the closing line](images/run-terminal-6e2be.svg)

From top to bottom:

1. **Profile notice.** Shown only with the `default` profile, as a reminder that you can name a profile of your own (see [Profiles](../profiles/index.md)).
2. **Command and profile.** The command that runs and the profile it uses.
3. **Options table.** The command options of this run: `True` for each option that is on, `False` for the others. These options come from the command line, not from the profile. When an option needs another one, Brinkpy turns the other one on, prints a warning above the table, and shows it as `True`. The columns depend on the command (see [Analyze](analyze.md#terminal-output), [Design](design.md#terminal-output), and [Simulate](simulate.md#terminal-output)).
4. **Sign-in.** On your first run, Brinkpy asks you to sign in through your browser. Later, when your sign-in has expired, it prints `Refreshing access token...` and renews it.
5. **Problem file.** A file picker opens in the `problems/` folder. If the folder has no problem files, Brinkpy first offers to copy the packaged examples into it. If you decline, or you close the picker without choosing a file, Brinkpy stops with a message. Where no file picker can open, as in a cloud environment, Brinkpy lists the problem files in the terminal instead (see [Choosing a Problem File](browser.md#choosing-a-problem-file)).
6. **Validated problem module.** Before sending the problem, Brinkpy loads the module and calls its `Problem()` function. If that fails, the message points to the line of your module that caused the error, and nothing is sent. On your first run, and again when the Terms of Service change, Brinkpy then asks you to accept them by typing `yes` (see [Terms of Service](../auth.md#terms-of-service)).
7. **Processing.** While the problem runs, a spinner shows `Processing BeamPlasticMoment.py...`. It disappears when the run finishes, so it isn't in the picture above.
8. **Run completed.** The problem name and the request ID of the run. The last five characters of the request ID end the names of the result files. Include the request ID when you contact support about a run.
9. **Results folder.** The timestamped folder in `results/` where the files are saved.
10. **Saved files.** The problem JSON file, then the Excel workbook, and the PDF and pickle files when the run produced figures. Brinkpy returns all of them with the results of the run. A run without figures has no PDF or pickle file. Design runs never make figures. See [Result Files](results-files.md).
11. **Copied problem file and profile.** The copies of your problem module and of the profile, kept with the results.
12. **Results are ready.** Shown when you didn't use `--open-results` (`-o`). With `-o`, Brinkpy opens the Excel and PDF files instead, and shows the plots until you press Enter.

If the run fails, Brinkpy prints an error message instead of the lines after the failure and stops.

## Understanding Outputs

Brinkpy saves run outputs in timestamped folders inside `results/` in your project folder.

See [Result Files](results-files.md) for path and filename patterns. To reopen the plots of an earlier run, use `brinkpy plots` (see [Opening Saved Plots](results-files.md#opening-saved-plots)).

## Usage Limits

The Brinkpy service runs problems for many users on shared servers. These limits keep it responsive for everyone, and they may be raised as the service grows. They count the runs of each signed-in user, so people who share a network, such as a class on a campus network, each have their own. Someone running problems one at a time, editing between runs, won't reach them.

| Limit | Value |
|---|---|
| Runs in progress at the same time | 2 per user |
| Runs started (`analyze`, `design`, `simulate`) | 20 per minute and 500 per day, per user |
| Runs started from one network address, all users together | 240 per minute and 5,000 per day |
| Other requests (`brinkpy user status`, accepting the terms) | 10 per minute and 500 per day, per network address |
| `brinkpy user subscribe` and `brinkpy user billing` | 5 per minute and 20 per day, per network address |
| Time for one run | 4 minutes 45 seconds |

Each per-minute and per-day limit starts counting at the first request it covers. After one minute or 24 hours, the count goes back to zero, and the next request starts a new count. So the daily limit resets 24 hours after the request that started its count, not at midnight. When a run would go over a limit, Brinkpy refuses it before it starts, names the limit, and suggests what to do. For example, a 21st run started within a minute:

![Terminal output of brinkpy analyze refused by the rate limit: the profile notice, the options table, the file picker prompt and validation, then a yellow Rate limit exceeded panel naming the endpoint, the minute limit of 20 requests per minute per user, all the limits, the reason, and the suggestion to wait a minute and try again](images/rate-limit-terminal.svg)

Refused attempts count toward the limits too, so trying again right away doesn't help. Wait as the message suggests, then run the command again. A run that takes longer than the time limit in the table, including any wait for a free server, ends with a timeout error and no results. A Monte Carlo simulation usually stops in time instead: when its next cycle of samples wouldn't leave time to report the results, it stops and returns them. A note then gives the number of samples the target coefficient of variation would need and what to try, such as importance sampling (`-i`). To shorten a run, reduce the problem's size or the number of Monte Carlo samples (see [Monte Carlo Settings](../profiles/profile-reference.md#monte-carlo-settings)). The size of a problem has its own limits (see [Problem Size Limits](../problem-authoring/index.md#problem-size-limits)).

## Useful Help Commands

```bash
brinkpy --help
brinkpy analyze --help
brinkpy design --help
brinkpy simulate --help
brinkpy plots --help
brinkpy examples --help
brinkpy profile --help
brinkpy user --help
```

## Common Beginner Tips

- Use `cd <folder>` to move into your project folder before running commands.
- Start with packaged examples before editing your own problem modules.
- If a command fails, run `brinkpy --help` or `brinkpy <command> --help` and verify the options you entered.
