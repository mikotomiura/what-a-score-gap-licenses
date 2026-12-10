# Notes on the reference list

Reference numbers such as `[73]` are **permanent identifiers** drawn from the author's central,
append-only bibliography. They are not renumbered between manuscripts, which is why the numbers in
`main.md` are not consecutive. The entries of the References section of `main.md` are written from
the rows of that bibliography; `analysis/scripts/check_refs.py` checks that every cited number has an
entry and a row here, and, given the central file with `--ssot`, that each entry carries the
identifier, the title and the first author of its row. This file records what each reference does
in the argument.

Statements about a specific feature of a paper were checked against the text of the paper (arXiv
PDF or published version), except where the table says *abstract only*. A number quoted from a
paper in §2 is listed, with the sentence it comes from, in the `[allow]` tokens of
`manuscript/numbers.toml`.

## What each reference carries

| `[n]` | Role in this manuscript | Section |
|---|---|---|
| [28] | An equivalence question for language models at a margin declared in advance, with a preregistered audit of published equivalence claims | §2.4 |
| [35] | NLP experiments are often underpowered | §2.3 |
| [36] | Equivalence testing against bounds fixed in advance (two one-sided tests) | §2.4 |
| [37] | Pre-registration for experiments with AI agents; the rules for interpreting results are specified in advance | §2.4 |
| [45] | Meaning-preserving format changes move accuracy, and the effect correlates only weakly between models | §2.2 |
| [46] | Prior bias towards option identifiers; its estimation and removal (PriDe). Also an instance of the balancing property of averaging over permutations | §1, §2.2 |
| [48] | Choosing a significance test for an NLP comparison | §2.3 |
| [49] | The ADEMP structure for reporting simulation studies | Appendix F.4 |
| [61] | Equivalence testing tutorial: bounds fixed in advance | §2.4 |
| [65] | Paired differences, clustered standard errors, power analysis; do not lower the temperature. The decision uses the paired differences and fixes R for power; clustered standard errors enter only the comparison of §4.5 | §2.3, §3.8, §4.4, §4.5 |
| [67] | Lessons on reproducible evaluation of language models | §2.7 |
| [71] | Bounded-mean estimation by betting: the fixed-time interval of the decision, and condition (Q1) that the manuscript does not claim | §1, §2.4, §3.6, Appendix D |
| [72] | An evaluation of improvement from experience (records in the context) | §2.1 |
| [73] | Recall under multiple in-context updates; the latest value is always last, so position and recency are confounded. **Not replicated or tested here** | §2.1 |
| [74] | Bandit decisions from textual outcome feedback | §2.1 |
| [75] | Memory over incremental multi-turn interactions | §2.1 |
| [76] | Majority label bias and recency bias; contextual calibration. Predicts that the aligned order raises scores | §1, §2.2 |
| [77] | Example order moves accuracy; good orders do not transfer between models | §2.2 |
| [78] | U-shaped dependence on position; the 7B Llama-2 models are biased only towards the end | §1, §2.2 |
| [79] | Option reordering produces gaps of approximately 13% to 75%; majority vote over reorderings | §1, §2.2 |
| [80] | Evaluator rankings change with presentation order; scoring in both positions and averaging. $T$ has this form | §2.2, §5.3 |
| [81] | Placing the answer by the inverse of the position bias (SCOPE) | §2.2 |
| [82] | Leaderboard ranks move by up to eight places under small changes | §2.2 |
| [83] | Interference in recall of updated values in the other direction (earlier values degrade recall of later ones) | §2.1 |
| [84] | Score variance across pre-training seeds (not decoding seeds) | §2.3 |
| [85] | CLT intervals are too narrow with fewer than a few hundred items; the concern about the number of items that this design does not answer | §2.3, §2.4 |
| [86] | Leaderboard pairs that stay unresolved under multiplicity, cluster correction and anytime-valid testing (post hoc analysis) | §2.3 |
| [87] | Hoeffding's inequality for bounded sums (*abstract only*; no free version) | §2.4, Appendix F.1 |
| [88] | Empirical Bernstein bounds | §2.4 |
| [89] | Sequential estimation of one model's accuracy with confidence sequences | §2.4 |
| [90] | Anytime-valid pairwise advantages and leaderboards from empirical Bernstein e-processes | §2.4 |
| [91] | Pre-registration in NLP | §2.4 |
| [92] | Contrast sets (*abstract only*) | §2.5, Appendix F.1 |
| [93] | Counterfactually revised data (*abstract only*) | §2.5 |
| [94] | Behavioural testing, CheckList (*abstract only*) | §2.5 |
| [95] | Hypothesis-only baselines (*abstract only*) | §2.5 |
| [96] | Annotation artefacts: labels predictable from the hypothesis alone (*abstract only*) | §2.5 |
| [97] | HANS: examples on which heuristics fail (*abstract only*) | §2.5, Appendix F.1 |
| [98] | Mirrored pairs, an order-only control and a frozen protocol on open-weight families; the closest precedent for the order control | §2.5 |
| [99] | Two-phase pre-registered label validation of minimal-pair benchmarks (*abstract only*) | §2.5, Appendix F.1 |
| [100] | A public repository with minimal pairs, a pre-registered hypothesis-only baseline and a frozen decision rule; not peer reviewed. Read at commit ca9ed80f | §2.5, Appendix F.1 |
| [101] | The four levels of measurement, cited only as the source of the framework of [104] (*not read*) | §2.6, Appendix F.1 |
| [102] | Construct versus operationalization; construct reliability and validity | §2.6 |
| [103] | Review of construct validity in 445 articles on LLM benchmarks | §2.6 |
| [104] | The four levels applied to generative-AI evaluation | §1, §2.6, Appendix F.1 |
| [105] | Fact order as a factor in synthetic temporal reasoning; shuffled order lowest | §2.7 |
| [106] | TRAM | §2.7 |
| [107] | TimeBench | §2.7 |
| [108] | TempReason | §2.7 |
| [109] | Recency crossed with presentation order in models that include Qwen3 1.7B–14B, gemma-2-9b and Llama-3-8B; the closest precedent for Experiment 2, and the bound on its novelty | §1, §2.2, §2.5, §5.2, Appendix F.10 |
| [110] | Chronological ordering of known facts | §2.7 |
| [111] | Brittleness of single-prompt evaluation; multi-prompt evaluation | §2.7 |
| [112] | HELM: controlling the adaptation of an LM to a scenario | §2.7 |
| [113] | BetterBench: how scores should and should not be interpreted or used; floors and ceilings | §2.7 |
| [114] | A Bayesian hierarchical comparison of two classifiers with a region of practical equivalence, whose conclusions are compared with the signed-rank test on the same cases; a precedent for §4.5 | §2.3 |
| [115] | Omnibus tests are not appropriate for comparing classifiers over diverse data sets; confidence curves | §2.3 |
| [116] | Simultaneous lower confidence bounds after selection, with a maxT-type correction, compared by coverage with Wald, Wilson and Clopper–Pearson bounds; a precedent for §4.5 | §2.3 |
| [117] | Resolving power: the ability of a metric to distinguish classifiers of similar quality | §2.3 |
| [118] | Meaning-preserving rewriting of the numbers in math word problems degrades general-purpose models more than math-oriented ones | §2.2 |
| [119] | The argument-based approach to validation: claims based on scores laid out as inferences and assumptions, with more ambitious claims needing more support (*abstract only*) | §2.6, Appendix F.1 |
| [120] | The reference point for the statistical comparison of classifiers over multiple data sets | §2.3 |
| [121] | The nomological account of construct validity: a construct defined by its relations to other constructs, tested by convergent and discriminant analysis; set against the inferential account of Messick and Kane | §2.6 |
| [122] | Repeated resampling of one data set makes the estimates dependent, so a variance estimate that ignores the dependence is too small; a corrected variance estimate | §7 |
