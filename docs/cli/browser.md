---
title: "Running Brinkpy in a Browser"
description: "Run Brinkpy from a web browser, on a tablet or any computer, with GitHub Codespaces or Google Colab: setup, sign-in, choosing problem files, and results."
---

# Running Brinkpy in a Browser

Brinkpy runs on any device with a web browser, including an iPad or another tablet, through a cloud environment: a computer on the internet that you use from a browser tab. The problems still run on the Brinkpy service, so the cloud environment only needs to run the CLI. This page describes two free options, [GitHub Codespaces](https://github.com/features/codespaces) and [Google Colab](https://colab.research.google.com/). Both were tested from Safari on an iPad.

An iPad can't run Brinkpy by itself, because it has no terminal and can't install the Python packages Brinkpy needs.

| | GitHub Codespaces | Google Colab |
|---|---|---|
| What it is | VS Code in the browser, with a terminal | A Python notebook in the browser, with a terminal |
| Account | GitHub | Google |
| Files, installation, and sign-in | Kept when the codespace stops | Deleted when the session ends |
| Best for | A course, or regular use | A single class session or a quick try |

Both have free use within limits that GitHub and Google set and may change. Verified students and teachers get more Codespaces use through [GitHub Education](https://github.com/education). See the [GitHub Codespaces documentation](https://docs.github.com/en/codespaces) for the current limits.

A keyboard connected to the tablet helps a lot. The on-screen keyboard has no arrow keys and doesn't always appear when you tap in the editor. Tapping the text twice usually brings it up.

## GitHub Codespaces

1. Sign in at [github.com](https://github.com) and create a repository. It can be private. Make sure **Add a README file** is on, so that the repository isn't empty.
2. In the repository, select **Code**, then the **Codespaces** tab, then **Create codespace on main**. VS Code opens in the browser, with a terminal at the bottom. The repository's folder is your project folder.
3. In the terminal, install Brinkpy and copy the examples:

    ```bash
    pip install brinkpy
    brinkpy examples copy
    ```

4. Run a first analysis:

    ```bash
    brinkpy analyze
    ```

    On your first run, Brinkpy asks you to sign in. The sign-in page usually opens in a new browser tab by itself. If it doesn't, select the link that Brinkpy prints. Then choose the problem file from the list (see [Choosing a Problem File](#choosing-a-problem-file)).

5. The result files appear in `results/` in the file explorer on the left. Select a file to open it in a new tab, PDF files included. To save a file on your device, right-click it (on a tablet, touch and hold), then select **Download**.

A codespace stops after 30 minutes without use, by default, for example when you close the browser tab. To return to it, open [github.com/codespaces](https://github.com/codespaces) and select it. Your files, the installation, and the sign-in are still there. GitHub deletes a codespace that has been stopped for 30 days, by default, even if it has files you haven't saved elsewhere. To keep it, select the three dots next to it on [github.com/codespaces](https://github.com/codespaces), then **Keep codespace**. To keep your problem files outside the codespace, download them or commit them to the repository. See GitHub's [automatic deletion of codespaces](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces).

## Google Colab

1. Open [colab.research.google.com](https://colab.research.google.com/), sign in with a Google account, and create a new notebook.
2. Open the terminal with the **Terminal** button at the bottom left of the window. You can also type the commands in a code cell, each one with an exclamation mark in front, such as `!brinkpy analyze`.
3. Install Brinkpy and copy the examples:

    ```bash
    pip install brinkpy
    brinkpy examples copy
    ```

4. Run a first analysis:

    ```bash
    brinkpy analyze
    ```

    On your first run, Brinkpy asks you to sign in. The sign-in page doesn't open by itself in Colab. Select the link that Brinkpy prints, sign in in the new tab, and return to Colab. Then choose the problem file from the list (see [Choosing a Problem File](#choosing-a-problem-file)).

5. The result files appear in `results/` in the **Files** panel on the left. To save a file on your device, select the three dots next to it, then **Download**. To edit a problem file, double-click it in the **Files** panel (on a tablet, tap it twice), and it opens in an editor next to the notebook.

When the Colab session ends, for example after a time without use, everything in it is deleted: Brinkpy, your files, the results, and the sign-in. Download the results you want to keep before you leave. In a new session, run `pip install brinkpy` again, and sign in again on your first run. Upload your own problem files to the `problems/` folder with the upload button of the **Files** panel.

## Choosing a Problem File

On a computer, `analyze`, `design`, and `simulate` open a file dialog for choosing the problem file. A cloud environment has no screen for the dialog, so Brinkpy lists the problem files instead:

```text
   1. problems/AssemblyHallEvacuation.py
   2. problems/AuBeck1.py
   3. problems/AuBeck2.py
   4. problems/BeamPlasticMoment.py (most recently changed)
   ...
❓ Type the number of the problem file, or press Enter for 4:
```

Type the number and press Enter. Pressing Enter alone chooses the file you changed most recently. To skip the list, give the file with `--problem-file`:

```bash
brinkpy analyze --problem-file problems/BeamPlasticMoment.py
```

Write the path starting from your project folder, as `problems/...` or `./problems/...`. A path that starts with `/`, such as `/problems/...`, starts at the top of the computer's disk instead, where Brinkpy can't find the file.

## Plots and Result Files

The plots of a run are in the PDF file in the run's folder in `results/`. Open it from the file explorer in Codespaces, or download it in Colab.

The `plots` command opens the plots in Matplotlib windows, which a cloud environment can't show. There, `brinkpy plots` prints the path of the most recent run's PDF instead. Don't use `--open-results` (`-o`) in a cloud environment. It opens the files in the programs of the computer that runs Brinkpy, and the cloud computer has none.

## Running a Command Again

To run an earlier command again in the terminal, press the up arrow key on a keyboard until the command appears, then press Enter. Without arrow keys, type one of these instead:

| Type | What it does |
|---|---|
| `!!` | Runs the last command again. |
| `!brinkpy` | Runs the most recent command that starts with `brinkpy`. |
| `history` | Lists the earlier commands, with a number for each. |
| `!42` | Runs command number 42 of that list. |

In Codespaces, you can also open the **Command Palette** from the menu at the top left (**View**, then **Command Palette**) and run **Terminal: Run Recent Command**, which lists the earlier commands to choose from. In a Colab code cell, run the cell again instead.
