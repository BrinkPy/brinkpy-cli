# Documentation Style: Citations, Comparisons, Formulas, and Numbers

This file is for the people who write the Brinkpy documentation. It is not published on the website (see `exclude_docs` in `mkdocs.yml`). The rules marked "(tested)" are checked on every page under `docs/` by `tests/test_docs_citations.py`, `tests/test_docs_code_blocks.py` (Python blocks) and `tests/test_docs_number_format.py` (numbers).

## Full References

A full reference follows the form of the [Recommended Texts](problem-authoring/recommended-texts.md) page:

- Paper: `Author, A. B., and Author, C. (Year). Title of the paper. *Full Journal Name*, volume(issue), first–last. [→](https://doi.org/...)`
- Paper in proceedings: `Author, A. B. (Year). Title of the paper. In *Proceedings Name*, first–last. [→](link)`
- Book: `Author, A. B. (Year). *Title of the Book* (2nd ed.). Publisher. [→](link)`

The rules:

- The title of a paper is plain text in sentence case, with a capital letter after a colon. Only the journal or proceedings name is in italics (tested).
- The title of a book or of software is in italics.
- No quotation marks around titles (tested).
- Journal names are written in full, not abbreviated.
- Page ranges use an en dash (–), not a hyphen (tested).
- Two authors are joined with "and", and three or more end with "et al." after the first three.
- Papers link to their DOI. A book gets a link only when it has a verified DOI or an official free copy. Otherwise it has no link, and the page gives its full details in a plain sentence.
- Every page gives the full reference of each work it cites, on that page. A short citation linked straight to the source, as in a table, is enough.
- Every literature reference in the docs is also listed in Recommended Texts, under "Additional References Used in Documentation" (tested: the author list and year must appear there exactly as on the page).

### Links

- Most pages link with `[→](link)` at the end of the reference (tested).
- Pages whose purpose is to give a citation to copy show the DOI as visible text instead: `<https://doi.org/...>`. These pages are the Citing Brinkpy section of `index.md`, `software-references/cli.md`, and `software-references/api.md`. The test lists them in `COPY_PAGES`. A new page of this kind must be added there.

## Citations in the Text

- Author and year in parentheses, with a comma: `(Au and Beck, 1999)`, `(Ji et al., 2023)` (tested).
- In a sentence, the year in parentheses: `Au and Beck (1999) show that...`.
- Equations are capitalized when numbered: `Equation 4` (tested).
- The "**Source:**" line of a walkthrough is the full reference followed by a locator, for example `Example 6.10, p. 368.`

## Comparison Boxes on Walkthrough Pages

A walkthrough that has a published or exact reference compares Brinkpy's results with it in a note box titled "Comparison with the book", "Comparison with the paper", "Comparison with Sørensen's notes" (a source called notes is named, so the title isn't read as the notes Brinkpy reports), or "Comparison with the exact solution".

- Place the box right after the results tables it compares, before "Interpretation Snapshot" (or before the interpretation notes of a page without that section). The reader has then seen Brinkpy's numbers, and the interpretation can build on results already checked.
- On a page with several runs, place it after the results of the run it compares.
- Refer to the results as "above", never "below".
- Use only published values, or values computed independently, and explain every difference. A made-up example has no box.

## Formulas

Formulas appear in two forms, each written for how a reader uses it.

- A formula block, which has a copy button, is valid Python, so that it can be pasted into a limit state function. Write every product with `*`, including numeric coefficients (`2 * T3`), powers with `**` (`alpha**-0.26`, `(T1 / 5)**4`), functions and constants as in the problem files (`np.exp`, `np.log10`, `np.pi`), variable names as in the problem file, and labels as Python comments (`# sway mechanism`). Mark the block ` ```python `. Every Python block must be valid Python, and no line may use a name the block assigns further down (tested), so that a block copied with its button runs. A formula block is only for a formula the user would put in a problem file: a background formula whose names aren't in the problem file, such as a physical model the problem's variables are derived from, goes in the prose.
- A formula in the prose, in inline code, is written as a textbook would write it, within what inline code allows: products with `×`, including numeric coefficients (`Ms × S`, `2 × T3`), powers as superscripts (`d²`), and `π`. Never `*` or `**` in the prose. Variable names are the problem file's, so that the prose and the code refer to the same things.
- Inline code that is Python for the reader to write, or a code construct from the problem file, stays Python: "In the limit state function, compute `t = Lambda * t0`", `K = X[:M]`, `np.sum(..., axis=0)`. A description of what a formula is, including what a limit state function returns ("the resistance `R = Y × Z`"), is prose.

## Numbers

Numbers follow the Excel report's rule for scientific notation, so that a reader finds the same kind of number in the docs as in the result file (tested).

- A value below 0.01 in magnitude, other than 0, is written in scientific notation. Everything else is a plain decimal, with thousands separators from 1,000 on (`13,697`). A large value that Brinkpy reports in scientific notation, such as a modulus of `2.884e7`, stays in it.
- Brinkpy's values have 4 significant figures, as in the tables. A published value keeps the digits its source prints: "Dai et al. (2015) report 2.21 × 10⁻³".
- In the prose, scientific notation is written as a textbook would: `2.111 × 10⁻³`, with `×` and a superscript exponent. A result named by its field puts the field in inline code and the number outside it: `pf` = 2.111 × 10⁻³. Two numbers compared in a sentence or a box use the same form.
- In tables, it is written `2.111e−3`, with the Unicode minus (`−`), also for a negative value (`−3.104e−3`), no leading zero or plus sign in the exponent (`2.884e7`, not `2.884e+07`), and no `× 10`.
- Every negative number, in tables and in the prose, has the Unicode minus (`−1.339`), not the hyphen of the keyboard (`-1.339`), so that the sign is as wide as a plus sign. Inline code keeps the hyphen, because it is Python, and so do notes quoted word for word.
- Some numbers stay as written: code and problem dictionaries, profile settings and their ranges (`design_xtol` of 0.001, `1e-8 to 1e-2`), notes that Brinkpy reports, quoted word for word (`Completed 1 cycle with 1.00e+05 samples`), correlation matrices, which use fixed decimals, and round sample counts (10⁶ samples).
