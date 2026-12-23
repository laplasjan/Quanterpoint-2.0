# Editing the paper

**Quanterpoint_2_0.pdf** is the rendered author-review copy. It contains eleven cited sources, five figures and five tables. The article has no author byline pending agreement. The cover date records the draft, not peer-reviewed publication.

## LaTeX track

Use manuscript.tex, references.bib and the five vector PDFs in figures/ as one project. The source uses conventional numbered citations and an unsorted-by-author bibliography. Compile from this directory in a complete TeX environment.

~~~sh
pdflatex manuscript.tex
bibtex manuscript
pdflatex manuscript.tex
pdflatex manuscript.tex
~~~

The supplied source was checked for matching citation keys, delimiters and graphic assets. A complete TeX resource bundle was unavailable in the build environment. The LaTeX layout was not compiled. Adapt the document class and byline for your chosen venue. Numerical table entries and references to equation numbers are literal. Review them if you change the experiment or insert equations.

## Verified PDF track

This independent build uses analysis.txt for text and display mathematics, bibliography.json for references and the PNG figures. It does not update the LaTeX source. Choose one working source when revising and keep both consistent if distributing both. From the repository root, using the existing figures, run

~~~sh
python -m pip install -r requirements-paper.txt
python paper/equations.py
python paper/layout.py
~~~

The new PDF is written to output/Quanterpoint_2_0.pdf. The delivered file used Georgia and Segoe UI installed on Windows, Matplotlib 3.10.8 and ReportLab 4.4.10. On machines without those fonts, the layout script falls back to DejaVu, which changes line breaks. Inspect the result. The supplied copy was visually reviewed and a repeat build returned the same text on all twelve pages.

To regenerate figure assets from the recorded results, run `python figures.py results` at the project root on a working copy. A previous run of `python reproduce.py` also permits `python figures.py reproduction`. Graphics and data are relative to the project root. Rerendering can change checksums.

## Source notation for analysis.txt

One paragraph per line. A line containing three hyphens starts a new page in the PDF build. A single or double hash introduces a heading. An equals sign introduces display math, an at sign introduces a figure filename and caption, and a colon precedes a table caption with pipe-separated rows. Bracketed integers refer to the order in bibliography.json. The digitised reference template and the BibTeX file are separate formats of the same records.
