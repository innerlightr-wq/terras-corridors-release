# Licensing and attribution

| Part | Licence |
| --- | --- |
| Manuscript `manuscript/note.tex`, `manuscript/note.pdf`, the mathematical exposition, and the documentation in `docs/` and the README files | [CC BY 4.0](LICENSE) |
| Verification software in `verification/`, the Python programs and the Makefiles | [MIT](verification/LICENSE) |

Copyright (c) 2026 Elias De Jesús.

The two licences apply to disjoint parts. The manuscript and prose are offered under
CC BY 4.0; the programs that certify its finite statements are offered under the MIT
licence. The verification archive distributed with the deposit carries a copy of the MIT
licence as `LICENSE-MIT.txt`.

## Third-party material

The repository vendors no third-party code. Every program imports only the Python standard
library (`argparse`, `ast`, `dataclasses`, `difflib`, `fractions`, `functools`,
`itertools`, `math`, `os`, `pathlib`, `subprocess`, `sys`), so there is no bundled
dependency whose licence could conflict with the MIT grant.

The manuscript quotes external results and attributes each one:

* Rhin's inequality is quoted from Waldschmidt's lecture notes and from Rozier and
  Terracol, with all three works cited. A mathematical inequality is not a copyrightable
  expression, and the quotation is short and attributed.
* Hypothesis (P) is stated as Appendix C of rStation paper 181 and is cited there.
* Hypothesis (E) is stated as Theorem 1.2 of Sadeghi, Ma and Pasumarthi, cited; a short
  attributed sentence from their companion paper is quoted in `docs/DEPENDENCIES.md`.
* The Farey ceiling lemma is credited to Eliahou, and no priority is claimed for it.

No third-party figure, table, dataset or code is reproduced. All tables are original.
CC BY 4.0 for the text and MIT for the code are compatible with every input used, and
neither imposes a condition the other violates.
