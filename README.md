# When every signed lexicographic order loses on the middle slice

**Robin Gounder** (Vaionex Corporation) and **Samuel Schmidt** (Vaionex Corporation and Cornell University)  
Research preprint · 30 December 2026 · [v1.1.0](https://github.com/Kohze/kleitman-west-signed-orders/releases/tag/v1.1.0) · [Correspondence](mailto:robin@vaionex.com)

[PDF](https://github.com/Kohze/kleitman-west-signed-orders/releases/download/v1.1.0/When-Every-Signed-Lexicographic-Order-Loses-on-the-Middle-Slice.pdf) · [LaTeX](https://github.com/Kohze/kleitman-west-signed-orders/blob/v1.1.0/When-Every-Signed-Lexicographic-Order-Loses-on-the-Middle-Slice.tex) · [BibTeX](https://github.com/Kohze/kleitman-west-signed-orders/blob/v1.1.0/When-Every-Signed-Lexicographic-Order-Loses-on-the-Middle-Slice.bib) · [Download source files](https://github.com/Kohze/kleitman-west-signed-orders/releases/download/v1.1.0/When-Every-Signed-Lexicographic-Order-Loses-on-the-Middle-Slice-source.zip)

For large b we determine the maximum number of induced edges in J(2b,b) within b²/500 vertices of the full face with two prescribed ones. We identify the interval in which every signed order loses and describe its maximizers. An integer search classifies all failures up to dimension thirteen. The smallest example has 227 vertices in J(12,4), with 2,712 edges against 2,711 for the best signed order.

The unrestricted quadratic window uses earlier nesting and quadratic-range results. The explicit strict comparison for b at least eight and the finite searches are independent of these two preprints.

## Complete integer replay

The optional [certificate supplement](https://github.com/Kohze/kleitman-west-signed-orders/releases/download/v1.1.0/Through-13-Certificates.zip) (122 MB) covers all 4,400 representative sizes through dimension thirteen. The standalone verifier reconstructs 8,857 table entries using complementation, replays the upper bounds with 29,900,901 integer transfers and verifies the four equality searches. Extract it separately. From the extracted directory run `python -I -S -B checks/verify_dimension13.py`. This needs only Python 3.11 and can take many minutes. The SHA-256 digest is `09aa5ad7a8c7c3ead01a6e64f5f341a1a8cc2cc6494c0d08c652927edb11db1b`.

## Changes in v1.1.0

Links the complete certificate archive in the paper and adds an independent verifier for the table through dimension thirteen. [Previous edition](https://github.com/Kohze/kleitman-west-signed-orders/releases/tag/v1.0.0).

## Formal checks

The checks cover polynomial identities, an integer transfer bound, the row comparison and the signed value 2,711. The unrestricted value 2,712 is certified by a separate integer search.

[SignedSlice.lean](https://github.com/Kohze/kleitman-west-signed-orders/blob/v1.1.0/lean/SignedSlice.lean) (25)

The [Lean log](https://github.com/Kohze/kleitman-west-signed-orders/blob/v1.1.0/evidence/lean.txt) records 25 axiom reports, module source hashes and the kernel replay. The formalized declarations cover selected steps.

## Reproduce the checks

First check the unmodified source archive from its top-level directory with `python -B verify.py`. This verifies the manifest and the recorded reports. Use a fresh copy for the remaining commands because some regenerate files. Use Python 3.11 with assertions enabled and the versions in [requirements.txt](https://github.com/Kohze/kleitman-west-signed-orders/blob/v1.1.0/requirements.txt).

```text
python -I -S -B checks/check_trees.py
python -B checks/small_trees.py
python -B checks/between_audit.py
python -B checks/exact_suite.py verify
python -B checks/signed_audit.py
python -B checks/later_rows.py
```

The first two commands use only the Python standard library. The equality trees verify the four exceptional representatives, including all ties and the reverse-shift connectivity tests. The smaller trees certify that every instance through dimension eleven admits an optimal signed segment. The table contains 8,857 entries for all sizes at ranks 1 through floor(n/2) for 2 ≤ n ≤ 13. Complementing each word exchanges ranks. The additional samples in dimensions 14, 16 and 18 do not cover all sizes.

The verify option checks all stored witnesses by exchanges. Run `python -B checks/exact_suite.py solve` for the full upper search, including nonexceptional cases in dimensions 12 and 13. This takes substantially longer and overwrites the evidence. Flow routines propose nonnegative transfers. Each pruning inequality is recalculated in integers. To regenerate the compressed proof streams use `python -B checks/write_trees.py` and `python -B checks/small_trees.py --generate`. The supplied proof streams are ready for replay.

To repeat the kernel replay, use Lean 4.34.1 with a [built Mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) including dependencies in .lake/packages. The optional argument `--prefix` accepts the Lean installation directory containing bin.

```text
python -B checks/replay.py --mathlib PATH_TO_BUILT_MATHLIB
```

## Additional checks in v1.1.0

Run from the [audit directory](https://github.com/Kohze/kleitman-west-signed-orders/tree/v1.1.0/audit) of a fresh source copy using Python 3.11 with assertions enabled. The output files are supplied. Some commands regenerate them.

Download the [supplement](https://github.com/Kohze/kleitman-west-signed-orders/releases/download/v1.1.0/Through-13-Certificates.zip) into this directory and leave it compressed. The checker verifies its digest.

```text
python -B rejection.py
python -B check_profiles.py Through-13-Certificates.zip
```

## Build the paper

The figure PDF is supplied in evidence. To regenerate it use `python -B checks/two_layers.py`. Run the following command three times with a TeX installation including newtx and microtype.

```text
pdflatex -interaction=nonstopmode -halt-on-error When-Every-Signed-Lexicographic-Order-Loses-on-the-Middle-Slice.tex
```

## Generative AI disclosure

OpenAI Codex contributed substantially to the mathematical development, checking, literature search, writing, formalization and numerical tests. This preprint awaits independent mathematical and author review.
