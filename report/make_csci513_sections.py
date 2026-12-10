"""Generate the CSCI 513 template's section files from final_report.tex.

final_report_csci513.tex inputs the files in csci513_sections/. Their text is the text of
final_report.tex. The only differences are listed in EDITS below: the template's section titles,
its run-in paragraph labels and the abstract wrapper. Edit final_report.tex, then run

    python report/make_csci513_sections.py          # rewrite csci513_sections/
    python report/make_csci513_sections.py --check  # report differences, write nothing

so that both report versions keep identical wording.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "csci513_sections"
HEADER = "% Generated from report/final_report.tex for the CSCI 513 template version.\n"

# Each segment runs from its start marker up to (not including) the next segment's start marker.
SEGMENTS = [
    ("introduction.tex", r"\section{Introduction}"),
    ("background_related_work.tex", r"\section{Background and Related Work}"),
    ("solution_overview.tex", r"\section{Solution Overview}"),
    ("methods_algorithms.tex", r"\section{Methods}"),
    ("formal_reasoning.tex", r"\subsection{Formal reasoning and novelty}"),
    ("implementation.tex", r"\section{Implementation}"),
    ("experimental_results.tex", r"\section{Experimental Results}"),
    ("conclusion.tex", r"\section{Conclusion}"),
    (None, r"\bibliographystyle"),
    ("appendix.tex", "\\clearpage\n\\appendix"),
    (None, r"\end{document}"),
]

# (file, text in final_report.tex, text in the template version); each must match exactly once.
EDITS = [
    ("introduction.tex", "Signal timing determines when each queue",
     r"\paragraph{Motivation.} Signal timing determines when each queue"),
    ("background_related_work.tex", r"\section{Background and Related Work}",
     r"\section{Background / Preliminaries and Related Work}"),
    ("background_related_work.tex", "The LWR model treats",
     r"\paragraph{Technical background.} The LWR model treats"),
    ("background_related_work.tex", r"\paragraph{Signal control.}", r"\paragraph{Prior approaches: signal control.}"),
    ("background_related_work.tex", r"\paragraph{Learning and interpretation.}",
     r"\paragraph{Prior approaches: learning and interpretation.}"),
    ("solution_overview.tex", "The traffic state evolves continuously",
     r"\paragraph{System architecture.} The traffic state evolves continuously"),
    ("methods_algorithms.tex", r"\section{Methods}", r"\section{Methods / Algorithms}"),
    ("formal_reasoning.tex", "The modeling and computational methods used here are well established.",
     r"\paragraph{Novelty.} The modeling and computational methods used here are well established."),
    ("implementation.tex", "The simulator, signal automaton and monitors are Python modules",
     r"\paragraph{Software framework.} The simulator, signal automaton and monitors are Python modules"),
    ("implementation.tex", "Independent verification mattered",
     r"\paragraph{Integration details.} Independent verification mattered"),
    ("conclusion.tex", "At an isolated intersection,", r"\paragraph{Summary.} At an isolated intersection,"),
]


def build(full):
    files = {}
    a0 = full.index("\\begin{abstract}\n") + len("\\begin{abstract}\n")
    abstract = full[a0:full.index("\n\\end{abstract}")].strip()
    files["abstract.tex"] = HEADER + r"\textit{Abstract.} " + abstract + "\n"
    starts = [(name, full.index(marker)) for name, marker in SEGMENTS]
    assert [s for _, s in starts] == sorted(s for _, s in starts), "segment markers out of order"
    for (name, s), (_, e) in zip(starts, starts[1:]):
        if name:
            files[name] = full[s:e].strip("\n") + "\n"
    for name, old, new in EDITS:
        n = files[name].count(old)
        if n != 1:
            raise SystemExit(f"{name}: expected one match for {old[:60]!r}, found {n}")
        files[name] = files[name].replace(old, new)
    files["methods_algorithms.tex"] += "\n" + r"\input{csci513_sections/formal_reasoning}" + "\n"
    for name in files:
        if name != "abstract.tex":
            files[name] = HEADER + files[name]
    return files


def main():
    files = build((HERE / "final_report.tex").read_text())
    check = "--check" in sys.argv[1:]
    stale = [n for n, t in files.items() if not (OUT / n).exists() or (OUT / n).read_text() != t]
    if check:
        print("up to date" if not stale else "differs: " + ", ".join(stale))
        sys.exit(1 if stale else 0)
    for name, text in files.items():
        (OUT / name).write_text(text)
    print("wrote", len(files), "files; changed:", ", ".join(stale) or "none")


if __name__ == "__main__":
    main()
