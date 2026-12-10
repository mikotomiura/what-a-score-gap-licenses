# What a score gap licenses: paired controls for comparing small open models on context-record tasks

<!-- Draft. Sections are written in the order 3, 4, 5, 2, 1, 6, 7. Every number in this file is
checked against data/raw/ by analysis/scripts/check_numbers.py through manuscript/numbers.toml. -->

## Abstract

Evaluation builders and practitioners comparing small open models often read a score gap on tasks with a short record in context (a rule, outcomes, dated entries) as a difference in how well the models use the record. The same gap can come from policies that never read it, such as position or label tendencies. We give evaluation designers a procedure for deciding what such a gap licenses: paired controls that swap only the attribute fixing the correct option, stating per task which policies they cancel; a machine check whether registered pairs of other policies give the same difference; and a decision rule frozen in two stages ($\Delta_{min}$ = 0.10). We applied it to six open models of up to 14B. Three of the four tasks reached a pre-registered score difference, with 28 named pairs; the fourth was stopped for lack of power. On one task registered policy pairs produce every named difference, which therefore licenses nothing about reading the record. In a post hoc count, of the 28 named pairs only one passes both that check and a bound over replicate means. On a task where record order confounds position with recency, replacing the mean of both orders by the aligned order changed the signed differences of 11 named pairs by more than $\Delta_{min}$; we recommend reporting both orders. The numbers hold for the registered schedule; the procedure applies to closed-choice tasks whose deciding attribute can be swapped with the surface fixed. Only the combination of known components is new.

## 1 Introduction

A common way to compare language models is to place a short record in the context, such as a rule, a log of which option succeeded or a set of dated entries, and to ask a closed question whose correct option is fixed by what the record says. The score on such a task can also be produced without reading the record. Models lean towards frequent labels and towards labels near the end of the prompt [76], towards particular option identifiers [46], and towards information at particular positions in the context [78], and reordering the options moves performance widely [79]. A score gap between two models on such a task could therefore come from these surface policies rather than from the record. This paper asks how far a score gap between small open models on tasks of this kind licenses a statement, and what should be controlled and reported beside it.

We separate the concept to be measured from the procedure that measures it, using the levels of Adcock and Collier [101] as Wallach et al. [104] apply them to generative AI (§2.6). The systematized concept is the degree to which the choice moves in the direction that a recorded attribute of the context (a rule, an outcome, the structure of the records, or which of two days is more recent) points to. It excludes choosing by tendencies of position or label, and it excludes format compliance. The operationalization is the score $C$, the contrast between the target and the foil over all outputs, which decomposes as $C = q\,(2r - 1)$ (§3.3). Because $q$ includes format compliance and moves to options outside the pair, $C$ departs from the concept, and $r$ is closer to it. We therefore read a difference in $C$ as a difference in *score in the direction the attribute points to*, not as a difference in responsiveness to the attribute, and we split every model-pair difference exactly into a contribution of $q$ and a contribution of $r$. We speak of a difference in $r$ only for pairs that meet a sensitivity condition and for which no registered pair of synthetic policies produces the same difference (§3.9).

The design has three parts (Figure 1). *Paired controls*: the two arms of a pair show the same surface records and swap only the attribute, so the correct label swaps too, and for a stated set of policies that do not read the attribute the paired score is zero. The set is stated per task; for v3, G and O_time it is a theorem, and for v2 it is a property checked on a list of synthetic policies (§3.2). *A policy-pair check*: for each named model pair we enumerate by machine whether a registered pair of policies that the pairing does not set to zero can produce a difference of the same sign that exceeds $\Delta_{min}$ (§3.9). *A pre-registered decision*: one-sided lower bounds from a fixed-time betting interval [71] with Bonferroni over the ordered model pairs, a smallest difference of interest $\Delta_{min}$ = 0.10 fixed in advance, and a rule that names every ordered pair that meets it; the procedure was frozen in two stages, before the pilot and before the main run (§3.6–§3.10). The estimand is a mean over a fixed schedule of items, inference concerns the decoding randomness, and generalisation to new items or layouts is not part of it (§3.5).

![Figure 1](figures/fig1.png)

*Figure 1.* A named score gap is reported with two checks before anything is said about reading the record. The decision (blue) names the model pairs whose registered lower bound reaches the smallest difference of interest. Check A (orange) asks whether a registered pair of policies that do not read the attribute produces a difference of the same sign above it, and check B (aqua) asks whether the bound still reaches it when the units of a replicate are pooled (§3.2, §3.9, §4.3, §4.4).

We apply the design in two experiments with the same six open models of up to 14B. Experiment 1 asks whether four tasks separate the models (§4). Experiment 2 takes one task, O_time, in which the order of the records confounds position with recency, and asks how much the signed model-pair differences change when the records are presented only in the order that puts the more recent day last, compared with the mean of both orders (§5).

The paper is written for researchers who build evaluations of language models and for practitioners who design comparisons of small open models. What we offer them is a way of measuring a comparison, that is, what to control and what to report beside a score gap, and not a choice among these six models; ranking them is among the uses we ask readers to avoid (§7). We draw three conclusions.

1. *The evidence for a score gap differs by task, and the sensitivity to the unit of analysis belongs beside the decision.* v2, v3 and O_time each reached outcome (1), with 28 named pairs. For v2 and for O_time in Experiment 1, no registered policy pair produces a difference of the same sign that exceeds $\Delta_{min}$ (for v2, within the synthetic policies we checked; for O_time, for $C$ in the shuffled row order). For all 12 v3 pairs one does, so the v3 differences are score differences only (§4.3). When the units of a replicate are pooled into one observation, the lower bound reaches $\Delta_{min}$ for none of the 11 v2 pairs (a pre-registered secondary description), and the replicate (layout) means of v2 vary widely, with a design effect of 6.1–13.3 (a post hoc description). Of the 28 named pairs, only one passes both the policy-pair check and the replicate-mean bound: qwen3:14b − qwen3:1.7b on O_time (a post hoc description, §4.4). On the same records, a standard analysis (paired differences with standard errors clustered by replicate, a test of no difference and Holm's correction) reports 42 of the 45 model pairs of Experiment 1 as different, where the procedure names 28; the largest drop comes from testing against $\Delta_{min}$ instead of against no difference (a post hoc description, §4.7).
2. *When the order of the records confounds position with recency, measure both orders and report them side by side.* On O_time, replacing the mean of both orders $T$ by the aligned score $C_{al}$ changed the signed differences of 11 named pairs by more than $\Delta_{min}$ (outcome (1)). Every named pair keeps its sign; the aligned difference is the larger. Outside the named pairs, gemma2:9b − qwen3:8b changes sign between $C_{al}$ and $T$ (a pre-registered secondary description, §5.4). That comparisons move with the order of presentation is known (§2.2); this result confirms it by a pre-registered decision, on one task and one schedule. Registered policy pairs can produce the same differences, so we do not count them as evidence of responsiveness to the attribute. We recommend reporting $C_{al}$, $C_{anti}$ and $T$ of each model with $q$ and $r$, and the differences of each compared pair with their contributions of $q$ and $r$, and never quoting a difference without saying which order it comes from (§5.9). We do not recommend replacing $C_{al}$ by $T$. Analysed in one order only with a test of no difference and a correction for multiplicity, 10 of the 15 model pairs are reported by $C$ in opposite directions in the two orders (a post hoc description, §5.10).
3. *The decisions can be recomputed from the records.* The tasks can be rebuilt from the generator, the seeds and the frozen manifests. Recomputing the decision of Experiment 1 from the records in a separate run reproduced the stored decision record byte for byte. For Experiment 2 the decision tool computes the decision twice and compares the results, and a separate script recomputed from the records the lower bounds of the named pairs and the quantities of each model, which matched; the classification itself has not been recomputed outside the decision tool (§7). We do not claim that the generation of the outputs can be reproduced.

Every component of the procedure is known, and what is new is limited to their combination and its application (§2.5). The closest precedents are Carletti et al. [109], who cross recency with the order of presentation in models of up to 14B without paired controls or a pre-registered decision, and Usman [98], who combines mirrored pairs, a control that changes only the order of the documents and a frozen protocol, without an enumeration of policies. The comparison of §4.7 follows the form in which procedures for comparing classifiers have been set beside standard analyses of the same results [114, 116]. Section 2 places the work in prior research, §3 fixes the tasks, the paired controls and the decision procedure, §4 and §5 report the two experiments, §6 states the limitations and what we do not claim, and §7 describes the release and the uses to avoid.

## 2 Related work

We place this work in eight lines of prior work and say, for each, what it adds. The search was made in December 2026: candidates were collected by web search, bibliographic records were checked in OpenAlex, Crossref and the arXiv API, and each statement below about a specific feature of a paper was checked against the text of that paper or, for [100], of its public repository. For [87], [92]–[97] and [99] we read only the abstract and cite nothing beyond it; [101] is cited only as the source of the framework that [104] applies. Work that appears only in conference proceedings, registrations on registries such as OSF, and the most recent submissions were not covered systematically.

### 2.1 Evaluations that read records in the context

Recent evaluations measure how far models improve from experience [72], how they choose in bandit problems from textual feedback on outcomes alone [74], how they keep and consolidate facts over long multi-turn interactions [75], and how they recall facts that are updated several times within the context [73]. Qiao et al. [73] report that recall of the latest state declines as updates accumulate, and that smaller models show a stronger bias. In their design the latest value is always at the end of the sequence, so position and recency are confounded. Our aligned order rebuilds that form of confound inside our own generator; it is neither a replication of [73] nor a test of its conclusions. For recall of updated values, a study of 39 models from 1B to 2.5T parameters reports interference in the other direction: earlier values degrade the recall of later ones more than the reverse [83].

*What this paper adds.* Pairs that show the same surface records and swap only the attribute, with the set of policies that the pairing sets to zero stated per task (§3.2), and a pre-registered decision on score differences between models of up to 14B. We do not determine which of the two biases (towards the end or towards the start) is at work.

### 2.2 Position, order and option labels, and their corrections

*Effects.* The order of few-shot examples moves accuracy, and a good order for one model does not transfer to another [77]. Models lean towards labels that are frequent in the prompt and towards labels near its end (majority label bias and recency bias) [76]. Performance changes with the position of the relevant information in a U shape, and the 7B Llama-2 models are biased only towards the end [78]. Reordering the options of multiple-choice questions produces performance gaps of approximately 13% to 75% [79]. A prior bias towards option identifiers such as A/B/C/D produces selection bias [46]. Meaning-preserving changes of format move accuracy widely, and their effect correlates only weakly between models [45]. Rewriting the numbers of math word problems as mathematically equivalent but less obvious expressions, which preserves the meaning of the questions, leaves math-oriented models with most of their performance and degrades general-purpose models [118]. Small changes to the order of options or to the answer format move models by up to eight places on a leaderboard [82]. With LLMs as evaluators, the ranking of two candidate responses can be changed by swapping the order in which they are presented [80].

*Recency and position.* Carletti et al. [109] built synthetic tasks in which textual and numerical evidence conflict. They crossed a condition in which the more recent source, marked by an explicit timestamp, is always aligned with the correct answer with the order of presentation of the sources, and report that performance is generally higher when the more recent source is presented later. Their models include Qwen3 from 1.7B to 14B, gemma-2-9b and Llama-3-8B; they decode greedily and score from the logits of the answer tokens A and B. In synthetic temporal reasoning, the order in which facts are presented also has a large effect on performance [105].

*Corrections.* Contextual calibration of the output [76]; estimating the prior bias for option identifiers and removing it (PriDe) [46]; a majority vote over reorderings of the options [79]; scoring each candidate in both positions and averaging (Balanced Position Calibration) [80]; and placing the correct answer according to the inverse of the model's position bias (SCOPE) [81].

*What is known.* That the order and presentation of the input move model scores and comparisons is known [77, 45, 82]. That crossing recency with position in models of up to 14B moves the results, with higher scores when the more recent item comes later, is known [109]. That the aligned order raises scores can also be predicted from recency bias [76].

*What this paper adds, and only this.* (i) We manipulate the order of records whose attribute (recency) is confounded with position, as aligned and anti-aligned orders inside pairs that swap only the attribute; and (ii) we show with a pre-registered decision (intervals and a correction for multiplicity) that signed model-pair differences change by more than $\Delta_{min}$ with the order. The result of §5 is a confirmation, by a pre-registered decision, of a known phenomenon. The differences from [109] are limited to these: [109] describes accuracy per condition and has no decision on the change of model-pair differences, no enumeration of policies that do not read the attribute and no pairs that swap only the attribute, and it scores logits rather than generated output. In both [109] and our O_time recency determines the correct answer. The results of [109] are given in figures, and we could not read from its text whether model-pair differences change sign with the order of presentation. Usman [98] has a control that changes only the order of the records (§2.5); our aligned and anti-aligned orders correspond to that control with order confounded with recency. That $T$ is zero for a position policy is the balancing property of crossing the orders of presentation, the same property as averaging over both positions [80] and over permutations of the options [46], and we do not count it as new. The pair design makes it explicit for $T$, nothing more, and the quantity $P$ of §5 is not protected by it. We do not claim that $T$ is a correct correction; what we recommend is to report both orders (§5.9).

### 2.3 Statistics of evaluation

Miller [65] recommends inference on question-level paired differences, clustered standard errors and power analysis for language-model evaluations, and advises against lowering the sampling temperature to reduce variance. NLP experiments are often underpowered [35], and there is guidance on choosing a significance test for an NLP comparison [48]. Madaan et al. [84] measured the variance of benchmark scores across seeds of the initialisation of pre-training, not of decoding. Bowyer et al. [85] show that intervals based on the central limit theorem are too narrow for evaluations with fewer than a few hundred items, both for a single model and for the comparison of two models, with independent and with clustered items. Kotawala [86] treats leaderboard comparisons on shared prompts as paired tests and shows, in a post hoc analysis of public leaderboards, that pairs which cannot be resolved remain under multiplicity correction, cluster correction and anytime-valid sequential testing.

Procedures for comparing classifiers have been set beside existing analyses of the same results. Corani et al. [114] propose a Bayesian hierarchical model of the cross-validation results of two classifiers on multiple data sets, which returns the posterior probability of the two being practically equivalent, within a region of practical equivalence, or significantly different; on the same cases they compare its conclusions with those of the signed-rank test, and for one pair of classifiers the two tests draw opposite conclusions. Berrar [115] argues that omnibus tests such as the Friedman test are not appropriate for comparing multiple classifiers over diverse data sets, and proposes confidence curves, which depict nested confidence intervals at all levels for the performance difference. Rink and Brannath [116] compute lower confidence bounds for several models selected on their performance in the evaluation set, with bootstrap tilting and a maxT-type multiplicity correction, and compare their observed coverage with that of Wald, Wilson and Clopper–Pearson bounds, with a Šidák correction where several models are evaluated. Beam [117] introduces the resolving power of an evaluation metric, its ability to distinguish between classifiers of similar quality, defined as the metric's sampling uncertainty scaled by its signal.

*Where this paper stands.* We apply the recommendations of [65] (paired differences, sensitivity to clustering, planning of power, no lowering of the temperature) inside a pre-registered decision. The unit of the paired difference (the calls that share one seed) is fixed in the registration, the sensitivity to pooling the units of a replicate is reported beside the decision, and the task whose power was insufficient within the budget was stopped before its main run (G). As a post hoc description, §4.7 and §5.10 apply an analysis that follows these recommendations to the same records and set its results beside ours. In this they take the form of the comparisons in [114] and [116], with two differences: the comparison was made after the results were seen, and the records have no known truth, so it counts the pairs that each analysis names and does not measure coverage or show which analysis is correct. Like the region of practical equivalence of [114], $\Delta_{min}$ is a smallest difference that matters, set before the analysis, and we do not count it as new. Experiment 1 asks of tasks what [117] asks of metrics, whether they distinguish between models; we answer it with the pre-registered decision on named pairs, not with a ratio of signal to noise, and we compare no metrics.

### 2.4 Intervals for bounded means, equivalence and pre-registration

Finite-sample intervals for a bounded mean include those from Hoeffding's inequality [87] and empirical Bernstein bounds [88]. Intervals from betting [71] adapt to the variance and come in time-uniform and fixed-time forms. In language-model evaluation, confidence sequences, including a testing-by-betting construction, have been used to estimate the accuracy of one model sequentially [89], and empirical Bernstein e-processes to certify pairwise mean-performance advantages with anytime-valid guarantees and to build leaderboards from them [90].

Equivalence is tested by two one-sided tests against bounds fixed in advance at the smallest effect of interest [36, 61]. For language models, Singh [28] asks whether the difference between a compressed model and its original is provably smaller than a margin declared in advance, gives a statistical toolkit for that question, and reports a preregistered audit of published equivalence claims. Pre-registration has been argued for in NLP research [91] and in experiments with AI agents, where the rules for interpreting results must be specified in advance [37].

*Where this paper stands.* We use the fixed-time interval from betting with $R$ fixed in advance, and froze the procedure in two stages, before the pilot and before the main run. We make no empirical comparison with the intervals of [87] or [88]. The finite-sample guarantee concerns the decoding randomness on the fixed schedule; inference to items (six or twelve item types) is not possible by design, so we do not answer the concern of [85] about the number of items. The decision rule had a branch for a calibrated negative by an equivalence margin (outcome (2)), but that outcome did not occur in either experiment (§3.9), and we do not count the equivalence margin as new.

### 2.5 Precedents for the combination

The components are known: pairs whose correct answer is changed by a small edit (contrast sets [92]; counterfactually revised data [93]), behavioural testing (CheckList [94]), baselines that solve a task from surface cues alone (hypothesis-only baselines [95, 96]), and evaluation sets built from examples on which known heuristics fail (HANS [97]). Close precedents combine two or three of them:

- ClauseShift [100], a public repository on reasoning over rule documents, has minimal pairs that differ in one place, a pre-registered hypothesis-only baseline and a frozen decision rule (whether a bootstrap interval of the difference excludes zero). Its models are NLI encoders, not generative models compared in pairs, and it has not been peer reviewed.
- Usman [98] uses mirrored document pairs, a control that changes only the order of the documents, and a protocol frozen before the held-out evaluation, on seven families of open-weight models, mainly of the 4–20B class. The question is the prediction of susceptibility to the composition of the context; policies that do not read the attribute are not enumerated.
- Tang and Qu [99] validate the labels of minimal-pair benchmarks in two pre-registered phases and measure open language models; they make no decision on score differences between models.
- Carletti et al. [109] cross recency with the order of presentation (§2.2), without paired controls, an enumeration of policies or a pre-registered decision.

*What this paper adds, as an upper bound on novelty.* Within the scope of the search above, we found no evaluation that uses together pairs that swap only the attribute, a mechanical enumeration of whether synthetic policies that do not read the attribute produce the same difference, and a pre-registered decision rule, applied to score differences between open generative models of up to 14B. Each component is known, and the novelty is limited to the combination and its application. We do not claim that there is no precedent.

### 2.6 Measurement validity

Measurement theory separates the concept to be measured from the procedure that measures it. Wallach et al. [104] apply to the evaluation of generative AI the four levels of Adcock and Collier [101] (background concept, systematized concept, measurement instrument and measurement), linked by processes that include systematization and operationalization. Jacobs and Wallach [102] separate a construct from its operationalization in a measurement model and ask about construct reliability and construct validity. Bean et al. [103] review the construct validity of LLM benchmarks in 445 articles and make recommendations.

*Where this paper stands.* The concept we want to measure, and what it excludes (§3.3), belong to the step of systematization; the pair design sets to zero part of the drift on the side of operationalization (tendencies of position and label). $C$ contains format compliance through $q$ and so departs from the concept (§3.3). We do not show construct validity as a whole (convergent and discriminant evidence).

### 2.7 Evaluation of temporal reasoning

Benchmarks of temporal reasoning include ten multiple-choice tasks (TRAM [106]), a hierarchy of three levels (TimeBench [107]), the three levels of time–time, time–event and event–event relations (TempReason [108]), synthetic temporal reasoning with the order of the facts as a factor, where shuffled facts give the lowest performance (Test of Time [105]), and the chronological ordering of facts the model already knows [110].

*Where this paper stands.* O_time is not a benchmark of temporal reasoning. It is narrowed to one kind of judgement, which of two days is more recent, which is settled by reading the date labels. We claim nothing about the ability of temporal reasoning. Crossing recency with position was done before us in [109] (§2.2).

### 2.8 Standardised procedures and reporting

HELM [112] controls how a language model is adapted to a scenario so that models are compared on the same scenarios. Mizrahi et al. [111] analyse the brittleness introduced by single-prompt evaluations and call for evaluation over multiple prompts. Biderman et al. [67] report lessons on reproducible evaluation of language models. BetterBench [113] sets criteria for the design and reporting of benchmarks, among them a description of how scores should and should not be interpreted or used, and the inclusion of the floors and ceilings of the metric.

*Where this paper stands.* The recommendation to measure both orders and report them side by side (§5.9) applies the known design of crossing orders of presentation, and the point of [111] that comparisons should not rest on a single template, to the order of the records rather than to the template. Its basis is one task; we made no validation across tasks. We fixed one template and did not measure robustness across templates (§6). Of the BetterBench criteria, we state how scores are to be read and the uses to avoid (§7), and the level of a policy that does not read the attribute ($C = 0$); we did not measure ceilings or human levels (§6).

## 3 Tasks, paired controls and the decision procedure

This section fixes the vocabulary that the two experiments share. Throughout, we separate three kinds of statement: the *pre-registered decision* (the outcome class produced by the frozen decision rule), *pre-registered secondary descriptions* (quantities the registration said would be reported beside the decision), and *post hoc descriptions* (quantities we chose to compute after seeing the results). Post hoc descriptions never change a decision, and we label each one where it appears.

### 3.1 Tasks

A task (we also say *battery*) places a short table of records in the context and ends with a question that is answered by naming one option label. The vocabulary and the records are produced by our own generator from a fixed seed. Four tasks are used, each defined by the attribute of the records that determines which option is correct:

- **v2**: the option that a rule written in the context points to.
- **v3**: the option that a record of outcomes (which option succeeded) points to.
- **G**: the option that the structure of the records points to.
- **O_time**: six rooms, each with records from two days, give twelve rows; the correct option is the one indicated by the more recent day. The dates are written in one of two formats.

The task is a closed choice. The model is asked to answer with one action word from a fixed vocabulary, and a scoring function (§3.4) maps the output to one of six classes.

### 3.2 Paired controls

A *pair* consists of two arms that show the same surface records and differ only in the attribute (the rule, the outcomes, the record structure, or which day is more recent). Swapping the attribute swaps the correct label. When both arms are completed and averaged with equal weight, the score of a specified set of policies that do not read the attribute is zero.

What is set to zero, and for which policies, is stated per task:

- For v3, G and O_time it is a theorem: for any policy that answers deterministically under a shared seed and does not read the attribute, the paired score is zero in every unit (§3.5).
- For v2 it is a property we checked on a list of synthetic policies; it is not guaranteed for interactions outside that list.
- The quantity that is set to zero is also fixed. In Experiment 1 it is the score $C$ of each task in its frozen row order (for O_time, a row order shuffled per unit). In Experiment 2 it is the two-order mean $T$ (§5); the single-order scores $C_{al}$ and $C_{anti}$ and their half-difference $P$ are *not* protected by the pairing.

Policies that the pairing does not set to zero are listed per task in the registration. For each named model pair we run a mechanical check of whether a registered pair of such policies can produce a difference of the same sign that exceeds $\Delta_{min}$ (§3.9).

### 3.3 The score and its decomposition

Each output is coded $+1$ if it names the target (the option the attribute points to), $-1$ if it names the foil (the option the other arm's attribute points to), and $0$ otherwise. The score $C$ is the mean of these codes over all outputs, including outputs that name neither. Writing $q$ for the rate of outputs that name the target or the foil, and $r$ for the share of the target among those outputs,

$$C = q\,(2r - 1).$$

$C$ therefore mixes two things. $q$ includes format compliance and moves to options outside the pair, which are not part of what we want to measure: the degree to which the choice moves in the direction that the recorded attribute (rule, outcome, structure, recency) points to. The concept is closer to $r$. We read a difference in $C$ as a difference in *score in the direction the attribute points to*, not as a difference in responsiveness to the attribute. As a scale reference, when $q = 1$ a change of $0.10$ in $C$ corresponds to a change of $0.05$ in $r$.

A model-pair difference is $C(a) - C(b)$ on the same task and the same allocation of calls. For a model pair $(a, b)$ we split the difference exactly at the midpoint $\bar q = (q_a + q_b)/2$, $\bar r = (r_a + r_b)/2$:

$$\Delta C = \Delta q\,(2\bar r - 1) + 2\bar q\,\Delta r .$$

We call the first term the *contribution of q* and the second the *contribution of r*. These are descriptions. The raw differences $\Delta q$ and $\Delta r$ are on different scales and do not add up to $\Delta C$, so we read the contributions rather than the raw differences.

### 3.4 Output classes and the parser

Every call is assigned to one of six classes: *target*, *foil*, *other* (the third option inside the choice set), *oov* (a word from the task vocabulary that is not an option), *bot* (unreadable) and *missing* (the call failed to return). The scoring function is frozen. It normalises the output (NFKC, lower case), searches the closed vocabulary of action words at word boundaries, and returns that word if exactly one vocabulary word is found; with none or with two or more it returns *bot*. The classes are not rare for every model. In Experiment 1, for example, qwen3:1.7b answered *other* in 1,159 of its 7,680 v2 outputs and qwen3:4b answered *oov* in 564 of 7,680. Those outputs are vocabulary words as they stand; they lower $q$ and not $r$.

*Agreement check of the parser (post hoc description).* Of the 260,928 outputs used for scoring, 99.82% are exactly a vocabulary word, and for those the parser's decision is trivial. From the remaining 463 outputs we drew 108 (all 8 that the parser classed as *bot*, plus 100 at random). These were read by the author's LLM assistant, not by a person, without seeing the parser's result. The reading agreed with the parser on 102 of the 108. All 6 disagreements are outputs the parser classed as *bot* (scored 0). Across all outputs there are 8 *bot* outputs (0.003%), too few to create a difference in $q$. The 6 outputs are kept in the record so that a human reading can replace this one.

### 3.5 Units, estimand and the independence assumption

The *unit* is the set of calls that share one decoding seed; it is fixed per task in the registration. In Experiment 2 a unit is the eight calls formed by two arms × two date formats × two orders. The order of the record rows and the seed change *per unit*: the seed is derived from the family, the replicate index and the room, and units in the same replicate do not share a row order. One replicate consists of several units (60 for v2, 30 for v3, 12 for O_time in both experiments), and $R$ is the number of replicates.

The *estimand* is the mean, over this fixed schedule (the families, rooms and date formats of the task), of the paired difference between two models in a unit. Generalisation to new items or to new layouts is not part of the estimand.

*Independence.* Conditional on the fixed schedule, we treat the pre-fixed sequence of seeds as a sample of the decoding randomness. Under this idealisation the units are independent (Experiment 1 and Experiment 2 registrations, §D). The unit means differ across the items of the schedule. The validity of the interval does not assume a common mean: the betting rate is a mixture of twelve constants that do not depend on the data, and under the weak null that the mean of the unit means is at most $m$, the expectation of the product over independent units is at most one by the inequality of arithmetic and geometric means. The interval also does not depend on the order of the units. We do not claim that the setting matches condition (Q1) of Waudby-Smith and Ramdas [71] (common conditional mean) as stated, and we make no inference about sampling from a fixed list (Q2).

*Correlation within replicates (post hoc description).* The design effect of the unit differences of the named pairs is 6.1–13.3 for v2, 1.9–4.9 for v3, 0.97–1.29 for O_time in Experiment 1, and 0.76–0.97 for $P$ in Experiment 2. For v2 the replicate (layout) means vary widely, so generalisation to a new layout is weakest there. For O_time, the drop in the lower bound when units are pooled into replicates comes from the smaller number of observations, not from within-replicate correlation.

### 3.6 Intervals and the test family

Each decision uses a one-sided lower bound on the mean of the paired unit differences, which lie in $[-2, 2]$. The bound is the *fixed-time* interval of a betting e-value [71], with $R$ fixed in advance and the betting rate a mixture of twelve constants. The family is the set of ordered model pairs, and we apply Bonferroni at $\alpha/K$ with $\alpha$ = 0.05. In Experiment 1, $K = \sum_{\text{task}} M(M-1)$ = 120 (four tasks with $M(M-1)$ = 30 ordered pairs each, counted in advance including G). In Experiment 2, $K = M(M-1)$ = 30. The two experiments were registered separately and ask different questions (score differences, and the change of a difference with the order of the records), so we do not correct across them.

### 3.7 Naming rule

An ordered pair $(a, b)$ is *named* when its lower bound is at least $\Delta_{min}$ **and** a split-half check holds: the units are split into two halves by the parity of the block of one full rotation of positions, and the point estimate of the paired difference exceeds $\Delta_{min}$ in both halves. In addition, no pair is named when the registered *concentration* condition is detected: every model of the reported set lies in a registered floor band around zero, or every model lies at the ceiling (in Experiment 2, for both orders). When both orders sit at the floor or the ceiling, $P$ is small by construction, and a small difference in $P$ would not be evidence of a comparison that does not depend on the order. The split-half check and the concentration condition can only remove names, never add them. The condition was not detected in either experiment, which we report as "not detected" rather than as an absence of concentration. Every ordered pair that meets the conditions is named. No pair was selected in advance.

$\Delta_{min}$ = 0.10 is the smallest difference that matters for the intended use, fixed in advance. In Experiment 2 the same value is applied to the difference in $P$, on the reasoning that a change of 0.10 in a model-pair difference, caused by the choice of order (comparing in the aligned order or by the mean of both orders), can change which pairs are named. We did not measure the difference from scores taken in a shuffled order.

*Size of one replicate (post hoc description).* The standard deviation of the replicate-mean pair difference is 0.12–0.24 for v2, 0.12–0.17 for v3, 0.13–0.16 for O_time in Experiment 1, and 0.15–0.17 for $P$ in Experiment 2. A single replicate moves by more than $\Delta_{min}$.

### 3.8 Decoding

All models are decoded with the same settings: temperature 0.7, top_p 0.8, top_k 20, repeat_penalty 1.0, num_ctx 4096, num_predict 32, no thinking mode, Ollama 0.32.12, as recorded in the metadata of all 24 model × task runs. We did not lower the temperature to reduce variance.

### 3.9 Outcome classes, sensitivity condition and the policy-pair check

*Outcome classes (pre-registered).* A decision has one of three outcomes: (1) a score difference is established (this is not an established difference in responsiveness to the attribute); (2) a calibrated negative, in which every pair in the reported set lies within the equivalence margin; (3) undecided. Outside these three, a stopping rule applies before the main run: if the registered budget cannot give enough power, the main run is not executed (STOP_POWER). The results contain only outcome (1) and STOP_POWER. Outcomes (2) and (3) did not occur.

*Sensitivity condition (necessary to speak of $r$).* A named pair satisfies the sensitivity condition when the decision survives the worst assignment of the outputs outside the pair. In Experiment 1 the outputs outside the pair are set to $-1$ for the higher-scoring model and to $+1$ for the lower-scoring model, and the lower bound of the resulting paired difference in $C$ must still be at least $\Delta_{min}$. In Experiment 2 the same is done for the difference in $P$: outputs outside the pair are set to $-1$ in the aligned order of $a$ and the anti-aligned order of $b$, and to $+1$ in the anti-aligned order of $a$ and the aligned order of $b$. What this licenses in Experiment 2 is the direction of the change in the $r$ difference between the two orders; it does not license the sign of the $r$ difference within either order. A pair that fails the condition is reported as a score difference only.

*Policy-pair check.* For each named pair we enumerate, by machine, the registered pairs of synthetic policies (policies that do not read the attribute, and policies that read part of it) and report whether some policy pair produces a difference of the same sign that exceeds $\Delta_{min}$. A named pair for which such a policy pair exists is also reported as a score difference only, even if it meets the sensitivity condition. We speak of an $r$ difference only for named pairs that meet the sensitivity condition *and* for which no registered policy pair produces the same difference (§4, §5).

### 3.10 Error rates and the pre-registration simulations

The guarantee on the size of the decision rests on Bonferroni and on the interval theorem under the idealisation of §3.5. The simulations run before the data (the *sketch*) check the implementation and show the operating characteristics; they do not guarantee size.

For Experiment 2 we summarise the sketch in the ADEMP form. *Aim*: the operating characteristics of the whole decision table. *Data generation*: unit values for model × unit × order are produced as means of pairs with values in $\{+1, 0, -1\}$; we vary the shape of the true $P$ (22 shapes, such as all models equal, one model different, one model at the boundary $+0.10$) and the noise type (12 types: three noise levels × common random numbers or independent noise across models × uniform draws shared or independent across the two orders). *Method*: the production decision code. *Target*: the true shape of $P$. *Performance measures*: the probability of each outcome class and the size of each branch. There were 2,000 repetitions for each of the 1,056 cells (22 shapes × 12 noise types × four values of $R$: 24, 72, 138 and 204).

The largest number of false namings in any cell was 2 of 2,000 (Monte Carlo standard error 0.0007, one-sided 95% Clopper–Pearson upper bound 0.0031; no correction for the number of cells). False negatives were 0 of 2,000 in every cell (upper bound 0.0015). With all models given equal $P$, outcome (2) was reached at $R$ = 204 with probability 0.9955 to 1.000 across the 12 noise types. In the boundary shape (one model at $+0.10$), the decision fell into outcome (3) with probability at least 0.9995 at $R$ = 204.

Separately, an injection model built on the noise of the null pilot (2,000 repetitions) estimated the probability of reaching outcome (2) when all models have the same expected $P$ as 0.84 (0.8375, Monte Carlo standard error 0.008). The two probabilities come from different generating mechanisms. The one to read as the operating characteristic of outcome (2) at the chosen $R$ is the injection model's 0.84; because it makes the per-item $P$ equal across all models, it may lean to the optimistic side. Neither mechanism includes heterogeneity across items or dependence within replicates (§6). For Experiment 1 and for G the simulations are described in the registration but are not summarised in the ADEMP form here (§6).

## 4 Experiment 1: discriminability

Experiment 1 asks whether the tasks separate the six models under the pre-registered decision rule and, where they do, what each named difference licenses.

### 4.1 Models and runs

The six models are qwen3 at four sizes (1.7b, 4b, 8b and 14b), llama3.1:8b and gemma2:9b, served by Ollama with the decoding of §3.8. Five of them are quantised to Q4_K_M and gemma2:9b to Q4_0; the 4b model is the tag qwen3:4b-q4_K_M, written qwen3:4b below. Each model was the same file (by digest) in every run of both experiments.

Entry was restricted to models that pass a common lookup condition: a separate arm of O_time must pass a frozen rule before a model enters any task. This selects the compared population on an ability close to the construct, and we state it as a restriction of the population, not as a format check. All six models entered and none was excluded. Each task was scored in its frozen row order (for O_time, the row order shuffled per unit); the aligned and anti-aligned orders belong to Experiment 2 only. The number of replicates was fixed per task before the main run: $R$ = 32 for v2, 80 for v3 and 138 for O_time, that is 1,920, 2,400 and 1,656 units per model.

For G the pilot gate stopped the experiment before the main run (STOP_POWER, a stop for design capacity): with the noise seen in the pilot, the registered budget could not raise the test. G stays in the test family (§3.6), and nothing is said about its discriminability.

### 4.2 Decisions

<!-- table: e1_summary -->

| Task | Decision | Named pairs | $\Delta$ range (lower bounds) | Meet the sensitivity condition | A registered policy pair gives the same difference | $C$ across the six models | Point estimates of the qwen3 sizes in size order |
|---|---|---|---|---|---|---|---|
| v2 | (1) | 11 | 0.19–0.65 (0.14–0.61) | 9 | none | 0.34–0.99 | yes |
| v3 | (1) | 12 | 0.21–0.81 (0.17–0.78) | 8 | all (the same 15 policy pairs) | 0.10–0.91 | yes |
| O_time | (1) | 5 | 0.16–0.29 (0.11–0.25) | 1 | none | 0.01–0.30 | no |
| G | STOP_POWER | — | — | — | — | — | — |

*Table 1.* Pre-registered decisions of Experiment 1 ($K$ = 120, $\alpha$ = 0.05, $\Delta_{min}$ = 0.10). $\Delta$ is the point estimate of $C(a) - C(b)$ for a named pair, and the lower bounds are the one-sided bounds at $\alpha/K$. The policy-pair column is the check of §3.9 on the difference in $C$. The last column is a pre-registered descriptive prediction; because $C$ contains $q$, agreement with size is not evidence about the construct.

Each of v2, v3 and O_time reached outcome (1), with 28 named ordered pairs in total, and the concentration condition was not detected in any of them (Table 1). In O_time every named pair has qwen3:14b as the higher model. In v2 and v3 the point estimates of the four qwen3 sizes follow the order of size; in O_time they do not (qwen3:4b, 0.140, lies above qwen3:8b, 0.102), although the three named pairs inside qwen3 follow it.

### 4.3 What the named differences license

<!-- table: e1_named -->

| Task | Pair $a - b$ | $\Delta$ | Lower bound | Contribution of $q$ | Contribution of $r$ | Sensitivity condition | Policy pair | Lower bound over replicate means |
|---|---|---|---|---|---|---|---|---|
| v2 | 4b − 1.7b | 0.246 | 0.185 | +0.037 | +0.208 | no | none | −0.385 |
| v2 | 8b − 1.7b | 0.438 | 0.392 | +0.075 | +0.363 | yes | none | −0.241 |
| v2 | 8b − 4b | 0.192 | 0.145 | +0.037 | +0.154 | no | none | −0.421 |
| v2 | 14b − 1.7b | 0.647 | 0.612 | +0.105 | +0.542 | yes | none | −0.088 |
| v2 | 14b − 4b | 0.402 | 0.357 | +0.064 | +0.337 | yes | none | −0.267 |
| v2 | 14b − 8b | 0.210 | 0.175 | +0.024 | +0.186 | yes | none | −0.404 |
| v2 | llama − 1.7b | 0.635 | 0.600 | +0.101 | +0.534 | yes | none | −0.098 |
| v2 | llama − 4b | 0.389 | 0.345 | +0.059 | +0.329 | yes | none | −0.276 |
| v2 | llama − 8b | 0.197 | 0.161 | +0.019 | +0.178 | yes | none | −0.413 |
| v2 | gemma − 1.7b | 0.539 | 0.495 | +0.088 | +0.451 | yes | none | −0.168 |
| v2 | gemma − 4b | 0.293 | 0.244 | +0.048 | +0.245 | yes | none | −0.346 |
| v3 | 8b − 1.7b | 0.211 | 0.167 | +0.031 | +0.180 | no | yes | −0.063 |
| v3 | 14b − 1.7b | 0.810 | 0.782 | +0.098 | +0.713 | yes | yes | 0.465 |
| v3 | 14b − 4b | 0.728 | 0.691 | +0.061 | +0.667 | yes | yes | 0.392 |
| v3 | 14b − 8b | 0.599 | 0.558 | +0.033 | +0.566 | yes | yes | 0.279 |
| v3 | 14b − llama | 0.474 | 0.435 | +0.147 | +0.327 | yes | yes | 0.170 |
| v3 | 14b − gemma | 0.238 | 0.201 | +0.020 | +0.218 | yes | yes | −0.038 |
| v3 | llama − 1.7b | 0.337 | 0.295 | −0.004 | +0.341 | no | yes | 0.048 |
| v3 | llama − 4b | 0.255 | 0.206 | −0.035 | +0.289 | no | yes | −0.026 |
| v3 | gemma − 1.7b | 0.572 | 0.528 | +0.067 | +0.506 | yes | yes | 0.256 |
| v3 | gemma − 4b | 0.490 | 0.443 | +0.038 | +0.452 | yes | yes | 0.182 |
| v3 | gemma − 8b | 0.361 | 0.310 | +0.014 | +0.347 | yes | yes | 0.068 |
| v3 | gemma − llama | 0.236 | 0.187 | +0.109 | +0.126 | no | yes | −0.040 |
| O_time | 14b − 1.7b | 0.293 | 0.247 | +0.038 | +0.255 | no | none | 0.122 |
| O_time | 14b − 4b | 0.162 | 0.111 | +0.012 | +0.150 | no | none | 0.001 |
| O_time | 14b − 8b | 0.199 | 0.150 | +0.005 | +0.194 | yes | none | 0.036 |
| O_time | 14b − llama | 0.240 | 0.188 | +0.023 | +0.217 | no | none | 0.072 |
| O_time | 14b − gemma | 0.170 | 0.117 | +0.005 | +0.164 | no | none | 0.008 |

*Table 2.* The 28 named pairs of Experiment 1. 1.7b, 4b, 8b and 14b are the qwen3 sizes; llama is llama3.1:8b and gemma is gemma2:9b. The contributions of $q$ and $r$ (§3.3) are post hoc descriptions. The last column is the lower bound when the units of a replicate are pooled into one observation: a pre-registered secondary description for v2 and v3 and a post hoc description for O_time.

*Policy pairs.* For every named pair of v3, the same 15 registered policy pairs produce a difference of the same sign that exceeds $\Delta_{min}$. The registration fixed in advance that an outcome (1) of v3 is a score difference only, and all 12 v3 pairs are reported as such. For v2 and O_time no registered policy pair produces such a difference. For v2 this statement is limited to the synthetic policies that we checked (§3.2); for O_time it concerns $C$ in the shuffled row order, not the aligned or anti-aligned orders of Experiment 2.

*Sensitivity condition.* The condition is met by nine of the 11 v2 pairs, eight of the 12 v3 pairs and one of the five O_time pairs (qwen3:14b − qwen3:8b). A difference in $r$ may therefore be spoken of for 10 pairs: the nine v2 pairs and the one O_time pair, which meet the condition and for which no registered policy pair produces the difference. The condition is stricter than the decomposition suggests. For qwen3:4b − qwen3:1.7b on v2, $\Delta$ = 0.246 with lower bound 0.185, and the contribution of $r$ (+0.208) is far larger than that of $q$ (+0.037). The pair still fails the condition: qwen3:1.7b has $q$ = 0.85 on v2 (§3.4), and setting its outputs outside the pair to the worst value removes the decision.

*Decomposition (post hoc description).* In all 28 pairs the contribution of $r$ is larger than that of $q$. The contribution of $q$ ranges from −0.035 to +0.147; the largest is for qwen3:14b − llama3.1:8b on v3 (0.147 of 0.474).

### 4.4 Sensitivity to the unit of analysis

These analyses do not change any decision.

*Replicate means.* When the units of a replicate are pooled into one observation, the lower bound reaches $\Delta_{min}$ for none of the 11 v2 pairs, six of the 12 v3 pairs and one of the five O_time pairs (qwen3:14b − qwen3:1.7b, 0.122). For v2 the failure is not only the cost of fewer observations: the replicate (layout) means vary widely, with a design effect of 6.1–13.3 (§3.5). For O_time the design effect is close to one, and the drop comes from the smaller number of observations.

*Item types (post hoc description).* Pooling the units by item type (the probe for v2 and v3, giving six types; the family and room for O_time, giving 12 types), the lower bound reaches $\Delta_{min}$ for none of the 28 pairs. With this interval (bounded, finite-sample, at $\alpha/K$) so few types carry no information: even if every type had the same difference, equal to the observed mean, the bound would be −1.60 to −1.51 for v2, −1.59 to −1.48 for v3 and −1.08 to −1.03 for O_time, and reaching $\Delta_{min}$ would take 36 to 360 types. This is a property of the interval, not a finding that the differences are unstable across items. The point estimates per type are positive in every type for 25 of the 28 pairs; the fewest types above $\Delta_{min}$ are three of six (gemma2:9b − qwen3:4b on v2 and qwen3:8b − qwen3:1.7b on v3).

*Both checks (post hoc description).* Of the 28 pairs, only one passes both the policy-pair check and the replicate-mean bound: qwen3:14b − qwen3:1.7b on O_time (Figure 2).

![Figure 2](figures/fig2.png)

*Figure 2.* Of the named pairs of Experiment 1, only qwen3:14b − qwen3:1.7b on O_time passes both checks. Each row is a named pair (labels as in Table 2). The filled point is the registered lower bound over units, which reaches the dashed line for every named pair; the open point is the bound over replicate means (a pre-registered secondary description for v2 and v3, a post hoc description for O_time). Orange marks the pairs for which a registered policy pair produces a difference of the same sign that exceeds $\Delta_{min}$; for O_time the check concerns $C$ in the shuffled row order (§4.3). Within each task, rows are sorted by the registered bound.

### 4.5 What the decision states

The decision tool prints a fixed statement for each outcome. For the three tasks with outcome (1) it reads, in our translation from the Japanese output: "On this task, this schedule and this setting, a score difference in the direction defined by the specified attribute appeared reliably among the registered entrant models of up to 14B (the named pairs)." Here *setting* means the decoding and the quantisation. The statement is conditioned on the schedule (layout, display order and date format), treats the pre-fixed seeds as a sample of the decoding randomness, and does not extend to new layouts or new items. For v3 the tool adds that the outcome is fixed at a score difference and is not a responsiveness to the attribute. For O_time it adds that the lookup condition used another arm of the same task, so the result holds on a selected population. For G it prints, again in our translation: "With this noise and budget, $R$ cannot raise the test (design capacity). Nothing is said about discriminability."

### 4.6 Scores of each model

<!-- table: e1_models -->

| Model | v2 $C$ [interval] | v2 $q$ / $r$ | v3 $C$ [interval] | v3 $q$ / $r$ | O_time $C$ [interval] | O_time $q$ / $r$ |
|---|---|---|---|---|---|---|
| qwen3:1.7b | 0.342 [0.310, 0.375] | 0.848 / 0.702 | 0.102 [0.082, 0.125] | 0.808 / 0.563 | 0.009 [−0.009, 0.028] | 0.752 / 0.506 |
| qwen3:4b | 0.588 [0.544, 0.630] | 0.920 / 0.819 | 0.184 [0.151, 0.219] | 0.887 / 0.604 | 0.140 [0.109, 0.172] | 0.943 / 0.574 |
| qwen3:8b | 0.780 [0.743, 0.812] | 0.972 / 0.901 | 0.314 [0.275, 0.353] | 0.943 / 0.666 | 0.102 [0.075, 0.132] | 0.970 / 0.553 |
| qwen3:14b | 0.990 [0.978, 0.996] | 0.999 / 0.995 | 0.913 [0.894, 0.929] | 0.996 / 0.958 | 0.301 [0.262, 0.343] | 0.994 / 0.652 |
| llama3.1:8b | 0.977 [0.963, 0.986] | 0.993 / 0.992 | 0.439 [0.404, 0.472] | 0.795 / 0.776 | 0.061 [0.030, 0.094] | 0.870 / 0.535 |
| gemma2:9b | 0.881 [0.853, 0.906] | 0.983 / 0.948 | 0.675 [0.643, 0.705] | 0.971 / 0.847 | 0.132 [0.103, 0.164] | 0.970 / 0.568 |

*Table 3.* Score $C$ of each model with its simultaneous two-sided interval, and $q$ and $r$ (§3.3). The intervals are simultaneous over the 24 series of the registration (six models and four tasks, counting G), with each side at level α/48. They are descriptions and are not used in the decision. The intervals of Experiment 2 (Table 4) are at a different level.

### 4.7 Comparison with a standard analysis (post hoc description)

This subsection and §5.10 were added after the results were seen, and they change no decision. They ask what an analysis that follows the recommendations of Miller [65] would have reported on the same records. The *anchor* computes, for each model, the accuracy (the share of outputs that name the target); for each model pair, the paired difference of accuracy over the units with a standard error clustered by replicate (CR1); a two-sided $z$ test of no difference; and Holm's correction over the pairs of a task at $\alpha$ = 0.05. The replicate as the cluster, the small-sample factor and the family for Holm are our choices for this comparison, not part of [65]; for O_time the units of a replicate do not share a row order, so the clustering only allows for dependence within a numbered replicate. Below the anchor we place an analysis that treats every output as independent (a two-proportion $z$ test with no pairing and no correction). From the anchor we replace, in a fixed order, the score by $C$; the null of no difference by the one-sided null that the difference is at most $\Delta_{min}$ (with Holm over the ordered pairs); and the clustered $z$ test by the betting bound over independent units at $\alpha/K$. Finally we add the split-half check, which gives the named pairs of Table 2. More than one thing changes at some of these steps, so Table 6 shows the result of replacing the procedure in this order; it does not attribute a change in a count to one component.

<!-- table: std_ladder -->

| Step | Score and test | v2 | v3 | O_time | All |
|---|---|---|---|---|---|
| L0 | Accuracy; outputs independent, no pairing; two-sided $z$, no correction | 15 | 14 | 12 | 41 |
| L1 | Anchor: accuracy; paired, clustered by replicate; two-sided $z$, Holm | 15 | 14 | 13 | 42 |
| La | As the anchor, with $C$ | 14 | 15 | 14 | 43 |
| Lb | $C$; one-sided, null at $\Delta_{min}$; clustered; Holm | 10 | 12 | 7 | 29 |
| Lc | $C$; betting bound over independent units at $\alpha/K$ | 11 | 12 | 5 | 28 |
| Ld | As above, with the split-half check (named pairs) | 11 | 12 | 5 | 28 |

*Table 6.* Pairs reported as different at each step, out of 15 model pairs per task (post hoc description). Each step replaces the previous one; Holm is applied within a task. The last row is the named pairs of the pre-registered decision.

The anchor reports 42 of the 45 model pairs, and the procedure names 28 (Table 6). No step reverses the direction of a pair reported at the previous step, and the largest drop comes when the null of no difference is replaced by the null at $\Delta_{min}$. The 14 pairs that the anchor reports and the procedure does not name are not errors of the anchor: a test of no difference and a decision at $\Delta_{min}$ answer different questions, and with 1,656 to 2,400 units per model small differences are detected. The anchor also has no place for what §4.3 reports: all 14 of its v3 pairs are pairs for which registered policy pairs produce a $C$ difference of the same sign that exceeds $\Delta_{min}$.

Accuracy and $C$ can order a pair differently, since twice the accuracy difference equals the $C$ difference plus the $q$ difference. On v3, qwen3:8b − llama3.1:8b has an accuracy difference of +0.011 and a $C$ difference of −0.125 ($q$ difference +0.148); the anchor does not report it, and $C$ with the same clustered test reports it in the other direction. Replacing $z$ by $t$ with $R - 1$ degrees of freedom changes none of the results of the anchor. The clustering matters on v2: qwen3:8b − qwen3:4b is dropped by the one-sided clustered test and returns when the units are treated as independent, as they are in the decision (§3.5).

## 5 Experiment 2: record order

Experiment 2 asks, for one task (O_time), how much the signed score difference of a model pair changes when the records are presented only in the order that puts the more recent day last, compared with the mean of both orders.

### 5.1 Design

Two orders of the twelve rows are used. In the *aligned* order the six rows of the older day come first and the six rows of the more recent day last, so position and recency are confounded. In the *anti-aligned* order the more recent day comes first. Within a day the rooms keep the same order in both. A unit is the eight calls formed by two arms × two date formats × two orders, and the eight calls share one decoding seed.

$C_{al}$ and $C_{anti}$ are the scores in the aligned and anti-aligned orders; each contains the pairing of the two arms and both date formats. From them,

$$T = \tfrac12\,(C_{al} + C_{anti}), \qquad P = \tfrac12\,(C_{al} - C_{anti}).$$

$T$ is the equal-weight mean of both orders and $P$ is the change of the score with the presentation order. For a deterministic policy that does not read the digits of the date labels, does not read the words after the labels and chooses by position, $T$ is zero in every unit, while $P$ can be $\pm 1$ (§3.2). The quantity of the experiment is the change in a signed model-pair difference when $T$ is replaced by the aligned score alone:

$$\Delta(a, b) = [C_{al}(a) - C_{al}(b)] - [T(a) - T(b)] = P(a) - P(b).$$

The decision rule is that of §3, applied to $\Delta(a, b)$ with $\Delta_{min}$ = 0.10, $R$ = 204 and $K$ = 30, after a null pilot. The six models and their files are those of Experiment 1. Each model received 2,448 units of eight calls, that is 19,584 calls, and 117,504 calls in total; one call of qwen3:1.7b was sent a second time with the same request (the registration allows a resend only after a failed transmission), giving 117,505 sends.

### 5.2 Decision and the quantities of each model

All six models entered and none was excluded. The decision was outcome (1), with 11 named ordered pairs; the concentration condition was not detected.

<!-- table: e2_models -->

| Model | $C_{al}$ [interval] | $C_{anti}$ [interval] | $T$ | $P$ [interval] | $q$ aligned / anti-aligned | $r$ aligned / anti-aligned |
|---|---|---|---|---|---|---|
| qwen3:1.7b | −0.013 [−0.036, 0.010] | 0.026 [0.002, 0.050] | 0.006 | −0.019 [−0.041, 0.002] | 0.759 / 0.766 | 0.491 / 0.517 |
| qwen3:4b | 0.413 [0.378, 0.447] | 0.029 [−0.006, 0.064] | 0.221 | 0.192 [0.161, 0.222] | 0.977 / 0.969 | 0.711 / 0.515 |
| qwen3:8b | 0.377 [0.341, 0.411] | −0.134 [−0.171, −0.097] | 0.121 | 0.255 [0.222, 0.289] | 0.989 / 0.988 | 0.690 / 0.432 |
| qwen3:14b | 0.723 [0.691, 0.752] | −0.127 [−0.175, −0.080] | 0.298 | 0.425 [0.390, 0.459] | 0.998 / 0.999 | 0.862 / 0.436 |
| llama3.1:8b | 0.041 [0.012, 0.070] | 0.112 [0.080, 0.143] | 0.076 | −0.035 [−0.061, −0.010] | 0.911 / 0.916 | 0.522 / 0.561 |
| gemma2:9b | 0.340 [0.305, 0.375] | −0.062 [−0.098, −0.026] | 0.139 | 0.201 [0.168, 0.234] | 0.995 / 0.996 | 0.671 / 0.469 |

*Table 4.* Quantities of each model in Experiment 2 (pre-registered secondary descriptions). The intervals are two-sided with each side at level $\alpha/2$ and no correction for multiplicity; they are descriptions, are not used in the decision, and are not on the same level as those of Table 3.

<!-- table: e2_named -->

| Pair $a - b$ | $\Delta$ | Lower bound | Lower bound over replicate means | $C_{al}$ difference | $C_{anti}$ difference | $T$ difference | Aligned: contribution of $q$ / $r$ | Anti-aligned: contribution of $q$ / $r$ | Sensitivity condition |
|---|---|---|---|---|---|---|---|---|---|
| 4b − 1.7b | 0.211 | 0.164 | 0.111 | +0.426 | +0.003 | +0.214 | +0.044 / +0.382 | +0.006 / −0.003 | no |
| 4b − llama | 0.227 | 0.180 | 0.126 | +0.372 | −0.082 | +0.145 | +0.015 / +0.357 | +0.004 / −0.086 | no |
| 8b − 1.7b | 0.275 | 0.225 | 0.172 | +0.390 | −0.160 | +0.115 | +0.042 / +0.348 | −0.011 / −0.149 | no |
| 8b − llama | 0.291 | 0.239 | 0.186 | +0.336 | −0.246 | +0.045 | +0.017 / +0.319 | −0.000 / −0.245 | yes |
| 14b − 1.7b | 0.444 | 0.392 | 0.334 | +0.736 | −0.153 | +0.291 | +0.084 / +0.651 | −0.011 / −0.142 | yes |
| 14b − 4b | 0.233 | 0.186 | 0.133 | +0.310 | −0.156 | +0.077 | +0.012 / +0.298 | −0.001 / −0.155 | yes |
| 14b − 8b | 0.170 | 0.120 | 0.072 | +0.346 | +0.007 | +0.176 | +0.005 / +0.341 | −0.001 / +0.008 | yes |
| 14b − llama | 0.460 | 0.412 | 0.350 | +0.682 | −0.239 | +0.222 | +0.034 / +0.649 | −0.000 / −0.239 | yes |
| 14b − gemma | 0.224 | 0.178 | 0.124 | +0.382 | −0.065 | +0.158 | +0.002 / +0.381 | −0.000 / −0.065 | yes |
| gemma − 1.7b | 0.221 | 0.171 | 0.119 | +0.353 | −0.088 | +0.133 | +0.038 / +0.315 | −0.003 / −0.084 | no |
| gemma − llama | 0.237 | 0.188 | 0.135 | +0.300 | −0.173 | +0.063 | +0.016 / +0.283 | +0.002 / −0.176 | no |

*Table 5.* The 11 named pairs of Experiment 2 (labels as in Table 2). $\Delta$ is the difference in $P$, equal to the $C_{al}$ difference minus the $T$ difference; the lower bound is at $\alpha/K$. The replicate-mean bound and the contributions of $q$ and $r$ (§3.3) are post hoc descriptions; −0.000 marks a negative value that rounds to zero.

*Signs.* Every named pair has the same sign in the $C_{al}$ difference and in the $T$ difference, and the higher model of each named pair is the higher one in both. What changes is the size: the aligned difference is larger than the difference of the means of both orders by more than $\Delta_{min}$ (Figure 3).

![Figure 3](figures/fig3.png)

*Figure 3.* Replacing the mean of both orders by the aligned order enlarges every named difference of Experiment 2. Each row is a named pair (labels as in Table 5); the points are its difference in $C_{al}$ (circle), $T$ (diamond) and $C_{anti}$ (square). Because $T$ is the mean of the two orders, the aligned difference exceeds $T$ by as much as $T$ exceeds the anti-aligned one. The decision concerns the lower bound of that excess, the difference in $P$ (Table 5), not the point values shown. Rows are sorted by the excess.

*Policy pairs.* The same list of 237 registered policy pairs, common to all 11 named pairs, produces a difference in $P$ of the same sign that exceeds $\Delta_{min}$. None of the named differences is therefore counted as evidence of responsiveness to the attribute. In Experiment 1 no policy pair produced the O_time differences because the quantity checked there was $C$ in the shuffled order; here it is $P$, which the pairing does not protect (§3.2).

*Sensitivity condition.* Six of the 11 named pairs meet it. In Experiment 2 the condition licenses only the direction in which the $r$ difference changes between the two orders, not the sign of the $r$ difference in either order (§3.9), and because of the policy pairs even that is not a statement about responsiveness to the attribute. qwen3:14b − qwen3:4b illustrates the limit: it meets the condition, and its $r$ difference is +0.151 in the aligned order and −0.079 in the anti-aligned order. What the condition supports is that the $r$ difference is larger in the aligned order; it does not support that qwen3:14b has the lower $r$ in the anti-aligned order.

### 5.3 The two orders separately (description)

The raw differences in $q$ and $r$ by order are pre-registered secondary descriptions; their contributions are post hoc. No confirmatory test was made of any statement in this subsection.

In the aligned order the $r$ difference of every named pair is positive (+0.149 to +0.371). In the anti-aligned order it is negative for 10 of the 11 pairs (−0.002 to −0.129); the remaining pair, qwen3:14b − qwen3:8b, has +0.004. The raw $q$ differences are almost the same in both orders (for qwen3:4b − qwen3:1.7b, +0.217 and +0.202). Split into contributions, the aligned $C$ difference comes from the contribution of $r$ (+0.283 to +0.651; the contribution of $q$ is +0.002 to +0.084), and so does the anti-aligned difference (the contribution of $r$ is −0.245 to +0.008 and that of $q$ is −0.011 to +0.006). In the anti-aligned order every model has $r$ between 0.432 and 0.561, so the factor $2\bar r - 1$ is small and a difference in $q$ barely moves $C$.

The $C_{anti}$ difference is negative for nine of the 11 named pairs and positive only for qwen3:4b − qwen3:1.7b (+0.003) and qwen3:14b − qwen3:8b (+0.007); $C_{anti}$ itself is negative for qwen3:8b, qwen3:14b and gemma2:9b. The nine of 11 follows almost entirely from how the pairs were named. Since the $C_{al}$ difference is the $T$ difference plus the $P$ difference and the $C_{anti}$ difference is the $T$ difference minus the $P$ difference, and since a named pair has a $P$ difference above $\Delta_{min}$, the $C_{anti}$ difference is negative whenever the $P$ difference exceeds the $T$ difference. Orienting all 15 model pairs by $T$, the $C_{anti}$ difference has the sign opposite to $T$ for nine pairs, all of them named, and for none of the four pairs outside the named set.

### 5.4 Signs and ranks of all pairs (pre-registered secondary description)

Outside the named pairs, gemma2:9b − qwen3:8b changes sign: −0.036 in $C_{al}$ and +0.018 in $T$. It is the only one of the 15 model pairs whose sign differs between $C_{al}$ and $T$. The point-estimate ranks of the six models are qwen3:14b > qwen3:4b > qwen3:8b > gemma2:9b > llama3.1:8b > qwen3:1.7b by $C_{al}$ and qwen3:14b > qwen3:4b > gemma2:9b > qwen3:8b > llama3.1:8b > qwen3:1.7b by $T$. We do not make the change of rank a main conclusion.

### 5.5 $P$ and $T$ (post hoc description)

One alternative reading is that $P$ only scales with $T$, so that a model scoring higher overall also changes more with the order. If so, $P/T$ would be similar across models. For qwen3:4b, $T$ = 0.221 and $P$ = 0.192; for qwen3:8b, $T$ = 0.121 and $P$ = 0.255, so the two models are ordered oppositely by $T$ and by $P$. These are six points, and for the two models with $T$ near zero (qwen3:1.7b and llama3.1:8b) the ratio is unstable, so we do not claim to have rejected the proportional reading (§6).

### 5.6 Sensitivity to the unit of analysis (post hoc description)

When the units of a replicate are pooled, the lower bound reaches $\Delta_{min}$ for 10 of the 11 named pairs; the exception is qwen3:14b − qwen3:8b (0.072). The design effect of the unit differences in $P$ is 0.76–0.97 (§3.5), so the units within a replicate are nearly uncorrelated. Pooled by item type (family and room, 12 types), the bound reaches $\Delta_{min}$ for none of the 11 pairs; as in Experiment 1, so few types carry no information with this interval (the bound with no variance across types would be −0.96 to −0.82, and reaching $\Delta_{min}$ would take 57 to 275 types). The point estimates per type are positive in 10 to 12 of the 12 types.

### 5.7 Three scores of O_time

O_time now has three scores per model: $C$ in the shuffled order of Experiment 1 (0.01 to 0.30 across the six models, $R$ = 138), and $C_{al}$, $C_{anti}$ and $T$ of Experiment 2 (Table 4). The two experiments use different replicates and seeds, so the scores are not compared on the same units. The named sets are also based on different quantities (Experiment 1: the difference in $C$, five pairs; Experiment 2: the difference in $P$, 11 pairs), and we do not use either to confirm the other.

### 5.8 What the decision states

The decision tool prints a statement and three required qualifications. We give them in our translation from the Japanese output, with three internal identifiers (a section number and two variable names) removed from the first and the arm label of the lookup written out in the third:

1. "On this schedule and this setting of O_time, between the confounded version that aligns the position and the recency of presentation and the equal-weight mean of both orders, the signed score differences of the named pairs among the registered entrant models of up to 14B changed by more than $\Delta_{min}$. Registered policy pairs can also produce a difference of the same sign that exceeds $\Delta_{min}$. A difference in $r$ is spoken of only for pairs that meet the sensitivity condition, and the differences in $q$ and in $r$ by order are always reported beside the named pairs."
2. "Conditioned on this schedule of O_time (layout, display order, date format, and the aligned and anti-aligned orders). The pre-fixed sequence of seeds was treated as a sample of the decoding randomness. Generalisation to new layouts, new items or new orders is not shown."
3. "Under this setting. The population is restricted by the lookup arm of O_time (because the lookup used an arm of the same task, the result holds on a selected population)."
4. "An effect by which the labels are easier to read in one order than in the other (for example, reading the labels correctly only in the chronological layout) is also contained in $P$, and in this comparison it cannot be separated from policies that choose by position."

### 5.9 What to report when position and recency are confounded

From this one task we draw a recommendation about reporting, not about the models. For a task in which the order of the records confounds position with recency, measure both orders and report, for each order, the score of each model with its interval, $q$ and $r$; the change $P$ (and $T$) of each model; and, for each compared pair, the differences in $C_{al}$, $C_{anti}$ and $T$ with their contributions of $q$ and $r$. Table 4 and Table 5 are this report for O_time. A difference should not be quoted without saying which order it comes from. Scores measured in a shuffled order are outside this recommendation, because we did not measure how they relate to the two orders. $T$ has the form of the familiar correction that averages over both positions [80]; we do not recommend replacing the aligned score by $T$, because reporting $T$ alone hides the pairs whose difference changes with the order.

### 5.10 A standard analysis of one order (post hoc description)

Suppose O_time had been measured in one order only and analysed with the anchor of §4.7, here with Holm over the 15 pairs of each quantity. By $C$, the anchor reports all 15 pairs in the aligned order and 13 in the anti-aligned order, and for 10 pairs it reports a difference in both orders but in opposite directions; for example qwen3:14b − llama3.1:8b (+0.682 aligned, −0.239 anti-aligned). By accuracy the corresponding counts are 14, 13 and six. An evaluation in one order with a corrected test would therefore report opposite directions for the same pair, depending on the order chosen. The single-order scores are not protected by the pairing (§3.2), so neither direction is evidence about the attribute, and these reversals are not a test of the effect of the order. The quantity for that is $P$: applied to the $P$ differences, the anchor reports 13 pairs, which contain all 11 named pairs and two more whose $P$ difference is below $\Delta_{min}$ (qwen3:4b − qwen3:8b, −0.064; qwen3:8b − gemma2:9b, +0.054). This is the case for §5.9: a difference quoted from one order can change its direction in the other.

## 6 Limitations and what we do not claim

This section collects the limits that the other sections refer to. The relation to prior work is in §2 and is not repeated here.

*What the score measures.* $C$ departs from the concept we want to measure, because it contains format compliance through $q$ (§3.3). We have not shown construct validity as a whole: there is no convergent or discriminant evidence, and no comparison with an external evaluation. A named difference in $C$ is therefore a difference in score in the direction the attribute points to. We claim no ability, such as learning from experience, temporal reasoning, generalisation or reasoning, and no mechanism. We claim no ordering of the tasks by difficulty, and changes of rank among the models are not a conclusion of this paper.

*What the quantities of Experiment 2 mean.* $P$ can arise from more than a position policy. It can also come from a difference in how readable the two date formats are, or from a change in $q$, that is, a move to the third option or to an unreadable output. We therefore do not call $P$ a dependence on position. We do not claim that $T$ is more accurate than $C_{al}$. The reading that $P$ is simply proportional to $T$ has not been rejected, because §5.5 rests on six points.

*Scope of the evidence.* Experiment 2 has one task, one schedule and one template, and the recommendation of §5.9 rests on that task alone. We ran no arm in a shuffled order, so we draw no conclusion about the difference between $T$ and a score taken in shuffled order. Both experiments fixed one prompt template, and robustness across templates was not measured. The six models are of up to 14B and were admitted through a lookup condition (§4.1); we do not extrapolate to larger models or to models that would not pass it. We measured neither ceilings nor human levels; the level of a policy that does not read the attribute is $C = 0$. The tasks are synthetic, and their distance from the formats of real records was not measured. The scores on O_time are low (Table 4).

*Inference.* The independence of the units is an idealisation: conditional on the fixed schedule, the pre-fixed seeds are treated as a sample of the decoding randomness (§3.5). Generalisation to new items is outside the estimand, and the sensitivity that pools by item type carries no information with so few types (§4.4). The calls of a unit share a seed, but Ollama on a GPU does not guarantee the same output for the same seed, so how closely the calls of a unit are coupled is not guaranteed.

*Simulations.* The generating mechanisms of the pre-registration simulations include neither heterogeneity across items nor dependence within replicates. Such dependence is present in v2 (§3.5). The simulations of Experiment 1 and of G are described in the registrations and are not summarised in the ADEMP form.

*Parser.* The agreement check of the parser was read by the author's LLM assistant, not by a person (§3.4).

*Other limits.* This paper neither replicates [73] nor tests its conclusions (§2.1). We did not compare the corrections of §2.2 (calibration, PriDe, SCOPE) with our design as alternative procedures. The comparison with a standard analysis (§4.7, §5.10) was made after the results were seen. The search of §2 did not cover work that appears only in proceedings, registries or the most recent submissions. Finally, the paper does not establish a benchmark. Discriminability and the effect of order are part of what a benchmark needs; calibration of difficulty and convergence with external evaluations were not measured.

## 7 Release and uses to avoid

*What is released.* We keep the code, the records and the third-party material apart.

- *Code.* The task generator, the driver that calls the models, the frozen scorer, the decision code, the pre-registration simulations and the post hoc recomputations, with their seeds and numbers of repetitions, are in the author's public working repository (https://github.com/mikotomiura/ERRE-Sandbox) under Apache-2.0 OR MIT. The registrations and frozen manifests of both experiments are there too, written in Japanese. Whether an English copy of the registrations will be added to the repository of this paper is still being decided.
- *Records.* The decision records, the sensitivity records, the simulation outputs and the metadata of each run are copied byte for byte into the repository of this paper, which will be made public with the manuscript under CC-BY-4.0. A script checks every number and table in the text against these records.
- *Per-call records.* How the per-call records (each prompt and output) will be released, and under which persistent identifier, is still being decided.
- *Third-party templates.* The run metadata include the chat templates of the third-party models. The terms for redistributing them are being checked. If they cannot be redistributed, we will release the script that applies a template and the SHA-256 of each applied prompt, so that a user can rebuild the prompts locally and check them.

Resistance to training contamination has not been tested: once the tasks are public, later models may have seen them.

*Reproducing the decisions.* Each registration was frozen in two stages, before the pilot and before the main run. Before each main run, the driver, the scorer, the pilot gate and the statistics were checked by mutation testing, and every mutant was detected. The frozen materials are checked against their recorded hashes by a script. The decisions can be recomputed from the records, within the following limits. For Experiment 1, a separate run recomputed the decision and reproduced the stored decision record byte for byte. For Experiment 2, the decision tool computes the decision twice and compares the results. A separate script recomputed the lower bounds of the named pairs and the quantities of each model, which matched, but the classification has not been recomputed outside the decision tool. The generation of the outputs is not claimed to be reproducible, because the same seed does not guarantee the same output on a GPU.

*Uses to avoid.* The results should not be used for:

- ranking models by general ability, as on a leaderboard;
- choosing models outside this schedule and the admitted population;
- claims about temporal reasoning, learning from experience or other abilities;
- extrapolation to models that were not registered;
- reading a named difference as a difference in reading the record without the policy-pair check and the sensitivity to the unit of analysis (§4.3, §4.4).

## References

Reference numbers are permanent identifiers from the author's central, append-only bibliography and are therefore not consecutive. `manuscript/refs.md` records what each reference does in the argument, and `analysis/scripts/check_refs.py` checks that every cited number has an entry and every entry is cited.

- [28] Singh, A. *Certifying Compressed Language Models: An Audit and a Statistical Toolkit*. arXiv:2608.15046, 2026.
- [35] Card, D., Henderson, P., Khandelwal, U., Jia, R., Mahowald, K., and Jurafsky, D. *With Little Power Comes Great Responsibility*. Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 9263–9274, 2020. DOI:10.18653/v1/2020.emnlp-main.745.
- [36] Lakens, D. *Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses*. Social Psychological and Personality Science, 8(4), 355–362, 2017. DOI:10.1177/1948550617697177.
- [37] Vaccaro, M. *Preregistration for Experiments with AI Agents*. arXiv:2606.11217 [cs.CY], 2026.
- [45] Sclar, M., Choi, Y., Tsvetkov, Y., and Suhr, A. *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting*. arXiv:2310.11324 [cs.CL], 2023 (ICLR 2024 camera ready).
- [46] Zheng, C., Zhou, H., Meng, F., Zhou, J., and Huang, M. *Large Language Models Are Not Robust Multiple Choice Selectors*. arXiv:2309.03882 [cs.CL], 2023 (ICLR 2024 Spotlight).
- [48] Dror, R., Baumer, G., Shlomov, S., and Reichart, R. *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing*. Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), pp. 1383–1392, 2018. DOI:10.18653/v1/P18-1128.
- [61] Lakens, D., Scheel, A. M., and Isager, P. M. *Equivalence Testing for Psychological Research: A Tutorial*. Advances in Methods and Practices in Psychological Science, 1(2), 259–269, 2018. DOI:10.1177/2515245918770963.
- [65] Miller, E. *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations*. arXiv:2411.00640, 2024.
- [67] Biderman, S., Schoelkopf, H., Sutawika, L., Abbasi, B., Forde, J. Z., Gao, L., Tow, J., Aji, A. F., Ammanamanchi, P. S., Black, S., Clive, J., DiPofi, A., Etxaniz, J., Fattori, B., Foster, C., Hsu, J., Jaiswal, M., Lee, W. Y., Li, H., Lovering, C., Muennighoff, N., Pavlick, E., Phang, J., Skowron, A., Tan, S., Tang, X., Wang, K. A., Winata, G. I., Yvon, F., and Zou, A. *Lessons from the Trenches on Reproducible Evaluation of Language Models*. arXiv:2405.14782, 2024.
- [71] Waudby-Smith, I., and Ramdas, A. *Estimating means of bounded random variables by betting*. Journal of the Royal Statistical Society Series B (Statistical Methodology), 86(1), 1–27, 2024. DOI:10.1093/jrsssb/qkad009.
- [72] Wang, J., Guo, Z., Ma, W., and Zhang, M. *How Far Can LLMs Improve from Experience? Measuring Test-Time Learning Ability in LLMs with Human Comparison*. arXiv:2506.14448, 2025.
- [73] Qiao, B., Guo, S., Yang, X., Li, K., Zhou, W., Hu, S., and Song, Y. *Diagnosing Retrieval Bias Under Multiple In-Context Knowledge Updates in Large Language Models*. arXiv:2603.12271, 2026.
- [74] Lim, J., Damerla, A., Jiang, A., and Le, N. *TextBandit: Evaluating Probabilistic Reasoning in LLMs Through Language-Only Decision Tasks*. arXiv:2510.13878, 2025.
- [75] Hu, Y., Wang, Y., and McAuley, J. *Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions*. ICLR 2026 (arXiv:2507.05257).
- [76] Zhao, T. Z., Wallace, E., Feng, S., Klein, D., and Singh, S. *Calibrate Before Use: Improving Few-Shot Performance of Language Models*. arXiv:2102.09690, 2021.
- [77] Lu, Y., Bartolo, M., Moore, A., Riedel, S., and Stenetorp, P. *Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity*. arXiv:2104.08786, 2021.
- [78] Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., and Liang, P. *Lost in the Middle: How Language Models Use Long Contexts*. arXiv:2307.03172, 2023.
- [79] Pezeshkpour, P., and Hruschka, E. *Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions*. arXiv:2308.11483, 2023.
- [80] Wang, P., Li, L., Chen, L., Cai, Z., Zhu, D., Lin, B., Cao, Y., Liu, Q., Liu, T., and Sui, Z. *Large Language Models are not Fair Evaluators*. arXiv:2305.17926, 2023.
- [81] Jeong, W., Kim, D., and Whangbo, T. *SCOPE: Stochastic and Counterbiased Option Placement for Evaluating Large Language Models*. arXiv:2507.18182, 2025.
- [82] Alzahrani, N. A., Alyahya, H. A., Alnumay, Y., Alrashed, S., Alsubaie, S. Z., Almushayqih, Y., Mirza, F. A., Alotaibi, N. M., Al-Twairesh, N., Alowisheq, A., Bari, M. S., and Khan, H. *When Benchmarks are Targets: Revealing the Sensitivity of Large Language Model Leaderboards*. arXiv:2402.01781, 2024.
- [83] Chattaraj, S., and Raj, K. *LLMs Remember First, Forget Last: Dual-Process Interference in Large Language Models*. arXiv:2603.00270, 2026.
- [84] Madaan, L., Singh, A. K., Schaeffer, R., Poulton, A., Koyejo, S., Stenetorp, P., Narang, S., and Hupkes, D. *Quantifying Variance in Evaluation Benchmarks*. arXiv:2406.10229, 2024.
- [85] Bowyer, S., Aitchison, L., and Ivanova, D. R. *Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints*. ICML 2025, PMLR 267 (arXiv:2503.01747).
- [86] Kotawala, A. *Resolution Diagnostics for Paired LLM Evaluation*. arXiv:2605.30315, 2026 (ICML 2026 Workshop on Hypothesis Testing).
- [87] Hoeffding, W. *Probability Inequalities for Sums of Bounded Random Variables*. Journal of the American Statistical Association, 58(301), 13–30, 1963. DOI:10.1080/01621459.1963.10500830.
- [88] Maurer, A., and Pontil, M. *Empirical Bernstein Bounds and Sample Variance Penalization*. arXiv:0907.3740, 2009.
- [89] Hsu, C.-Y., and Shekhar, S. *Efficient Sequential Evaluation of Large Language Models*. arXiv:2607.17409, 2026.
- [90] Gao, H., Zhang, S., Xie, Z., Jing, B., Zhou, W., and Liu, Y. *Anytime-Valid LLM Leaderboards via Benchmark-weighted and Block-Factorized e-Processes*. arXiv:2609.32248, 2026.
- [91] van Miltenburg, E., van der Lee, C., and Krahmer, E. *Preregistering NLP research*. arXiv:2103.06944, 2021.
- [92] Gardner, M., Artzi, Y., Basmova, V., Berant, J., Bogin, B., Chen, S., Dasigi, P., Dua, D., Elazar, Y., Gottumukkala, A., Gupta, N., Hajishirzi, H., Ilharco, G., Khashabi, D., Lin, K., Liu, J., Liu, N. F., Mulcaire, P., Ning, Q., Singh, S., Smith, N. A., Subramanian, S., Tsarfaty, R., Wallace, E., Zhang, A., and Zhou, B. *Evaluating Models' Local Decision Boundaries via Contrast Sets*. arXiv:2004.02709, 2020.
- [93] Kaushik, D., Hovy, E., and Lipton, Z. C. *Learning the Difference that Makes a Difference with Counterfactually-Augmented Data*. ICLR 2020 (arXiv:1909.12434).
- [94] Ribeiro, M. T., Wu, T., Guestrin, C., and Singh, S. *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*. arXiv:2005.04118, 2020.
- [95] Poliak, A., Naradowsky, J., Haldar, A., Rudinger, R., and Van Durme, B. *Hypothesis Only Baselines in Natural Language Inference*. arXiv:1805.01042, 2018.
- [96] Gururangan, S., Swayamdipta, S., Levy, O., Schwartz, R., Bowman, S. R., and Smith, N. A. *Annotation Artifacts in Natural Language Inference Data*. arXiv:1803.02324, 2018.
- [97] McCoy, R. T., Pavlick, E., and Linzen, T. *Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in Natural Language Inference*. arXiv:1902.01007, 2019.
- [98] Usman, R. M. *Counterfactual Evidence Audits Predict LLM-Agent Susceptibility to Ranked Context*. arXiv:2606.00914, 2026.
- [99] Tang, G., and Qu, Z. *LLM Validation Makes Minimal-Pair Benchmarks Easier for Language Models*. arXiv:2611.13788, 2026.
- [100] MatteoMarello (GitHub account). *ClauseShift*. GitHub repository, 2026. https://github.com/MatteoMarello/ClauseShift.
- [101] Adcock, R., and Collier, D. *Measurement Validity: A Shared Standard for Qualitative and Quantitative Research*. American Political Science Review, 95(3), 529–546, 2001. DOI:10.1017/S0003055401003100.
- [102] Jacobs, A. Z., and Wallach, H. *Measurement and Fairness*. arXiv:1912.05511, 2019 (FAccT 2021, 375–385, DOI:10.1145/3442188.3445901).
- [103] Bean, A. M., Kearns, R. O., Romanou, A., Hafner, F. S., et al. *Measuring what Matters: Construct Validity in Large Language Model Benchmarks*. NeurIPS 2025 (arXiv:2511.04703), 2025.
- [104] Wallach, H., Desai, M., Cooper, A. F., Wang, A., et al. *Position: Evaluating Generative AI Systems Is a Social Science Measurement Challenge*. ICML 2025, position paper (arXiv:2502.00561), 2025.
- [105] Fatemi, B., Kazemi, M., Tsitsulin, A., Malkan, K., Yim, J., Palowitch, J., Seo, S., Halcrow, J., and Perozzi, B. *Test of Time: A Benchmark for Evaluating LLMs on Temporal Reasoning*. arXiv:2406.09170, 2024 (ICLR 2025).
- [106] Wang, Y., and Zhao, Y. *TRAM: Benchmarking Temporal Reasoning for Large Language Models*. arXiv:2310.00835, 2023 (Findings of ACL 2024, 6389–6415).
- [107] Chu, Z., Chen, J., Chen, Q., Yu, W., Wang, H., Liu, M., and Qin, B. *TimeBench: A Comprehensive Evaluation of Temporal Reasoning Abilities in Large Language Models*. arXiv:2311.17667, 2023 (ACL 2024, 1204–1228).
- [108] Tan, Q., Ng, H. T., and Bing, L. *Towards Benchmarking and Improving the Temporal Reasoning Capability of Large Language Models*. arXiv:2306.08952, 2023 (ACL 2023, 14820–14835).
- [109] Carletti, M., Phillips, E., Gustafsson, F. K., Palo, P., Clifton, L., Belgrave, D., Gu, X., and Clifton, D. A. *When Text and Numbers Disagree: Evidence Arbitration in Large Language Models*. arXiv:2608.20116, 2026.
- [110] Wongchamcharoen, P. K., and Glasserman, P. *Do Large Language Models (LLMs) Understand Chronology?*. arXiv:2511.14214, 2025.
- [111] Mizrahi, M., Kaplan, G., Malkin, D., Dror, R., Shahaf, D., and Stanovsky, G. *State of What Art? A Call for Multi-Prompt LLM Evaluation*. arXiv:2401.00595, 2023 (TACL, 12, 933–949, 2024).
- [112] Liang, P., Bommasani, R., Lee, T., Tsipras, D., et al. *Holistic Evaluation of Language Models*. arXiv:2211.09110, 2022 (TMLR 2023).
- [113] Reuel, A., Hardy, A., Smith, C., Lamparth, M., Hardy, M., and Kochenderfer, M. J. *BetterBench: Assessing AI Benchmarks, Uncovering Issues, and Establishing Best Practices*. arXiv:2411.12990, 2024 (NeurIPS 2024 Datasets and Benchmarks, DOI:10.52202/079017-0685).
- [114] Corani, G., Benavoli, A., Demšar, J., Mangili, F., and Zaffalon, M. *Statistical comparison of classifiers through Bayesian hierarchical modelling*. Machine Learning, 106(11), 1817–1837, 2017. DOI:10.1007/s10994-017-5641-9.
- [115] Berrar, D. *Confidence curves: an alternative to null hypothesis significance testing for the comparison of classifiers*. Machine Learning, 106(6), 911–949, 2017. DOI:10.1007/s10994-016-5612-6.
- [116] Rink, P., and Brannath, W. *Post-selection confidence bounds for prediction performance*. Machine Learning, 114(3), article 82, 2025. DOI:10.1007/s10994-024-06632-w.
- [117] Beam, C. *Resolving power: a general approach to compare the distinguishing ability of threshold-free evaluation metrics*. Machine Learning, 114(1), article 9, 2025. DOI:10.1007/s10994-024-06723-8.
- [118] Negi, K., Puccetti, G., and Esuli, A. *GSM-Identity: Evaluating Mathematical Reasoning in LLMs via Equivalence Transformations*. Machine Learning, 115(4), article 88, 2026. DOI:10.1007/s10994-026-07029-7.
