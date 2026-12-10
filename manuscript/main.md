# What a score gap licenses: paired controls for comparing small open models on context-record tasks

<!-- Revision after attack-me round-1. Every number in this file is checked against data/raw/ by
analysis/scripts/check_numbers.py through manuscript/numbers.toml. The body for the word count runs
from the start of Section 1 to the end of Section 8. -->

**Keywords:** evaluation methodology · language models · paired controls · pre-registration · position bias · betting confidence intervals

## Abstract

On tasks with a short record in the context, a score gap between small open language models is often read as a difference in using the record. Strategies that never read the record, such as preferring a position or a label, can produce the same gap. We give evaluation designers a procedure for deciding what such a gap licenses, applied to synthetic closed-choice tasks with one template on a fixed schedule. Paired controls swap the attribute that fixes the correct option, cancelling stated strategies that ignore it; a rule frozen in two stages names model pairs whose lower bound reaches a smallest difference of interest; a per-task machine check asks whether registered pairs of synthetic strategies produce such a gap; and a worst-case condition on answers naming neither contrasted option decides when the gap reads as one in choosing correctly between them. Six open models up to 14B passed an entry check; three of four tasks gave 28 named pairs. On one task, strategy pairs reading the outcome record without its deciding condition produce all 12. Sixteen pass the check and 10 also the worst-case condition; none of the 10 keeps a replicate-mean bound, unreachable with this interval at these replicate counts. Where record order confounds position with recency, using only the order with recent records last changed 11 model-pair differences beyond the threshold by a pre-registered decision; strategy pairs produce every change, so none is evidence about reading dates. We recommend reporting the step each gap reaches.

## 1 Introduction

A common way to compare language models is to place a short record in the context, such as a rule, a log of which option succeeded or a set of dated entries, and to ask a closed question whose correct option is fixed by what the record says. A score on such a task can also be produced without reading the record. Models lean towards frequent labels and towards labels near the end of the prompt [76], towards particular option identifiers [46], and towards information at particular positions in the context [78], and reordering the options moves performance widely [79]. A score gap between two models can therefore come from such surface strategies. This paper is for people who build these evaluations and must decide what to write beside a score gap: it asks how far a gap between small open models licenses a statement about the record, and what should be controlled and reported before such a statement is made.

The concept we want to measure is the degree to which the choice moves in the direction that a recorded attribute of the context (a rule, an outcome, the structure of the records, or which of two days is more recent) points to, excluding choice by position or label and format compliance. Following the levels that Wallach et al. [104] apply to generative AI (§2.6), its operationalization is the score $C$, the contrast over all outputs between the *target* (the option the attribute points to) and the *foil* (the option it would point to if swapped). $C = q\,(2r - 1)$, where $q$ is the rate of outputs that name the target or the foil and $r$ the share of the target among them (§3.3). Because $q$ contains format compliance, $r$ is closer to the concept, and the question of what a gap licenses becomes the question of when a difference in $C$ may be read as a difference in $r$.

Our answer is a procedure in three parts and a ladder of four steps (Figure 1). *Paired controls* present the records in two *arms* that swap the attribute, so the correct label swaps too, and a stated set of strategies that do not read the attribute scores zero (§3.2). *A pre-registered decision* names every ordered model pair whose one-sided lower bound, from a fixed-time betting interval [71] with Bonferroni over the ordered pairs, reaches a smallest difference of interest $\Delta_{min}$ fixed in advance (§3.6, §3.7). *A policy-pair check* enumerates by machine whether a registered pair of synthetic strategies (*policies*) produces a difference of the same sign above $\Delta_{min}$; because the policies do not depend on the model, the check settles one question per task and quantity (§3.9). A named pair then climbs the ladder: (1) named; (2) no registered policy pair produces it; (3) the decision survives the worst assignment of the outputs that name neither the target nor the foil, so that the direction of the difference in $r$ is supported; and (4), as a description beside the decision, the bound still reaches $\Delta_{min}$ when the units of a replicate are pooled. Steps 1–3 are registered.

![Figure 1](figures/fig1.png)

*Figure 1.* A named score gap licenses a statement about the record only as far as it climbs the ladder. The top row produces the named pairs (pre-registered); each step below keeps the pairs that pass it, and $r$ is the share of the target among answers naming the target or the foil. Steps 1–3 are the registered rule. Step 4 is a description that changes no decision (§4.4). The counts are those of Experiment 1 at $\Delta_{min}$ = 0.10.

We apply the procedure in two experiments with the same six open models of up to 14B. Experiment 1 asks whether four synthetic tasks separate the models (§4). Experiment 2 takes one task, O_time, in which the order of the records confounds position with recency, and asks how much the signed model-pair differences change when only the order that puts the more recent day last is used, compared with the mean of both orders (§5). We draw three conclusions.

1. *A named score gap and a statement about the record are different things, and the ladder shows how far apart they are.* In Experiment 1, 28 pairs were named (§4.3). On v3, registered policy pairs produce all 12 named differences, and every such policy pair contains a policy that reads the outcome record without the condition that decides the answer (a post hoc count), so none of the 12 says that a model reads the outcomes correctly. On v2 and O_time no registered policy pair produces a difference; of the 16 pairs that thus pass step 2, 10 also meet the worst-case condition. None of these 10 keeps the bound over replicate means, which with this interval cannot reach $\Delta_{min}$ at these numbers of replicates (§4.4). On the same records, a standard analysis set beside ours after the results were seen (paired differences, standard errors clustered by replicate, a test of no difference and Holm's correction) reports 42 of the 45 model pairs as different (§4.5).
2. *When the order of the records confounds position with recency, measure both orders and report them side by side.* On O_time, the pre-registered decision found that replacing the mean of both orders by the aligned order changed the signed differences of 11 named pairs by more than $\Delta_{min}$. Registered policy pairs can produce every one of these changes, so they say nothing about reading the dates (§5).
3. *The decisions can be recomputed from the released records* (§8).

Each component of the procedure is known (§2.5). The closest precedents are Carletti et al. [109], who cross recency with the order of presentation in models of up to 14B without paired controls or a pre-registered decision; Usman [98], who combines mirrored pairs, a control that changes only the order of the documents and a frozen protocol, without an enumeration of policies; and Miller [65], whose recommendations for statistical evaluation we follow and compare against (§4.5). Section 2 places the work in prior research, §3 fixes the tasks and the procedure, §4 and §5 report the experiments, §6 discusses what the results show and what they change, §7 states the limitations, and §8 describes the release and the uses to avoid. No part of this work has been published before or is under review elsewhere.

## 2 Related work

We place the work in eight lines of prior research and say, for each, what it adds; how the search was made is in Appendix F.1.

### 2.1 Evaluations that read records in the context

Recent evaluations measure how far models improve from experience [72], how they choose in bandit problems from textual feedback on outcomes alone [74], how they keep and consolidate facts over long multi-turn interactions [75], and how they recall facts that are updated several times within the context [73]. Qiao et al. [73] report that recall of the latest state declines as updates accumulate, and that smaller models show a stronger bias. In their design the latest value is always at the end of the sequence, so position and recency are confounded. Our aligned order rebuilds that form of confound inside our own generator; it is neither a replication of [73] nor a test of its conclusions. For recall of updated values, a study of 39 models from 1B to 2.5T parameters reports interference in the other direction: earlier values degrade the recall of later ones more than the reverse [83].

*What this paper adds.* Pairs that swap the attribute (and, for three of the four tasks, nothing else), with the set of policies that the pairing sets to zero stated per task (§3.2), and a pre-registered decision on score differences between models of up to 14B.

### 2.2 Position, order and option labels, and their corrections

*Effects.* The order of few-shot examples moves accuracy, and a good order does not transfer between models [77]. Models lean towards labels that are frequent in the prompt and near its end [76]; performance depends on the position of the relevant information in a U shape, and the 7B Llama-2 models are biased only towards the end [78]. Reordering the options of multiple-choice questions produces performance gaps of approximately 13% to 75% [79], and a prior towards option identifiers produces selection bias [46]. Meaning-preserving changes of format move accuracy, with effects that correlate weakly between models [45]; rewriting the numbers of math word problems as equivalent expressions degrades general-purpose models more than math-oriented ones [118]; small changes to the order of options or the answer format move models by up to eight places on a leaderboard [82]; and large language model (LLM) evaluators can change their ranking of two responses when their order is swapped [80].

*Recency and position.* Carletti et al. [109] built synthetic tasks in which textual and numerical evidence conflict, crossed a condition in which the more recent source (marked by a timestamp) is aligned with the correct answer with the order of presentation, and report generally higher performance when the more recent source comes later. Their models include Qwen3 from 1.7B to 14B, gemma-2-9b and Llama-3-8B, decoded greedily and scored from the logits of the answer tokens. In synthetic temporal reasoning, the order in which facts are presented also has a large effect [105].

*Corrections.* Contextual calibration of the output [76]; estimating the prior bias for option identifiers and removing it (PriDe) [46]; a majority vote over reorderings of the options [79]; scoring each candidate in both positions and averaging [80]; and placing the correct answer according to the inverse of the model's position bias (SCOPE) [81].

*What this paper adds, and only this.* That the order and presentation of the input move scores and comparisons is known [77, 45, 82], and so is the direction of the recency–position interaction in models of up to 14B [109], which can also be predicted from recency bias [76]. We add (i) aligned and anti-aligned orders inside pairs that swap only the attribute, and (ii) a pre-registered decision that signed model-pair differences change by more than $\Delta_{min}$ with the order. Unlike [109], we decide on the change of model-pair differences, enumerate policies and score generated output rather than logits; from the text of [109] we could not read whether model-pair differences change sign with the order. That the mean of both orders is zero for a position policy is the balancing property of averaging over positions [80] or permutations [46], and we do not count it as new.

### 2.3 Statistics of evaluation

Miller [65] recommends inference on question-level paired differences, clustered standard errors and power analysis for language-model evaluations, and advises against lowering the temperature to reduce variance. NLP experiments are often underpowered [35], and there is guidance on choosing a significance test [48]. Madaan et al. [84] measured the variance of benchmark scores across seeds of pre-training, not of decoding. Bowyer et al. [85] show that intervals based on the central limit theorem are too narrow for evaluations with fewer than a few hundred items. Kotawala [86] shows, post hoc on public leaderboards, that pairs which cannot be resolved remain under multiplicity correction, cluster correction and anytime-valid testing.

For comparing classifiers, Demšar [120] set out the statistical comparison over multiple data sets, and later procedures have been set beside existing analyses of the same results: Corani et al. [114] estimate the posterior probability that two classifiers are practically equivalent and, on the same cases, draw for one pair the opposite conclusion from the signed-rank test; Berrar [115] proposes confidence curves for the performance difference; Rink and Brannath [116] compare the coverage of lower confidence bounds for selected models with that of standard bounds; and Beam [117] defines the resolving power of a metric, its ability to distinguish classifiers of similar quality.

*Where this paper stands.* We apply the recommendations of [65] inside a pre-registered decision, and §4.5 and Appendix F.11 set an analysis that follows them beside ours on the same records, in the form of [114] and [116]. Two differences: the comparison was made after the results were seen, and the records have no known truth, so it counts the pairs that each analysis names and does not show which is correct. Demšar's distinction between resampling within one data set and comparing over independent data sets also applies: our inference is over the decoding randomness within one fixed schedule, not over tasks or data sets (§3.5). Like the region of practical equivalence of [114], $\Delta_{min}$ is a smallest difference that matters, set before the analysis. Experiment 1 asks of tasks what [117] asks of metrics, whether they distinguish between models; we answer it with a decision on named pairs, not with a ratio of signal to noise.

### 2.4 Intervals for bounded means, equivalence and pre-registration

Finite-sample intervals for a bounded mean include those from Hoeffding's inequality [87] and empirical Bernstein bounds [88]. Intervals from betting [71] adapt to the variance and come in time-uniform and fixed-time forms. In language-model evaluation, confidence sequences have been used to estimate the accuracy of one model sequentially [89], and empirical Bernstein e-processes to certify pairwise advantages with anytime-valid guarantees [90]. Equivalence is tested by two one-sided tests against bounds fixed at the smallest effect of interest [36, 61]; Singh [28] asks whether a compressed model provably differs from its original by less than a declared margin. Pre-registration has been argued for in NLP research [91] and in experiments with AI agents [37].

*Where this paper stands.* We use the fixed-time interval from betting with $R$ fixed in advance (Appendix D) and froze the procedure in two stages, before the pilot and before the main run. We make no empirical comparison with [87] or [88]. Inference concerns the decoding randomness on a fixed schedule; inference to items (six or twelve item types) is not possible by design, so we do not answer the concern of [85] about the number of items. The equivalence branch of the decision did not occur, and we do not count it as new.

### 2.5 Precedents for the combination

The components are known: pairs whose correct answer is changed by a small edit (contrast sets [92]; counterfactually revised data [93]), behavioural testing [94], baselines that solve a task from surface cues alone [95, 96], and evaluation sets built from examples on which known heuristics fail [97]. Close precedents combine two or three of them:

- ClauseShift [100], a repository on reasoning over rule documents not yet peer reviewed, has minimal pairs, a pre-registered hypothesis-only baseline and a frozen decision rule, with natural language inference (NLI) encoders rather than generative models compared in pairs.
- Usman [98] uses mirrored document pairs, a control that changes only the order of the documents and a frozen protocol, on open-weight models mainly of the 4–20B class, without enumerating policies.
- Tang and Qu [99] validate the labels of minimal-pair benchmarks in two pre-registered phases; they make no decision on score differences between models.
- Carletti et al. [109] cross recency with the order of presentation (§2.2).

*What this paper adds, as an upper bound on novelty.* Within the scope of the search (Appendix F.1), we found no evaluation that uses together pairs that swap the attribute, a mechanical enumeration of whether synthetic policies produce the same difference, and a pre-registered decision rule, applied to score differences between open generative models of up to 14B. The novelty is limited to the combination and its application; we do not claim that there is no precedent.

### 2.6 Measurement validity

Measurement theory separates the concept to be measured from the procedure that measures it. Wallach et al. [104] apply to the evaluation of generative AI the four levels of Adcock and Collier [101], linked by systematization and operationalization. Jacobs and Wallach [102] ask about construct reliability and construct validity, and Bean et al. [103] review the construct validity of LLM benchmarks in 445 articles. In the argument-based approach, the claims based on scores are laid out as an argument of inferences and assumptions, and more ambitious claims require more support [119].

*Where this paper stands.* The ladder is a small argument of this kind: each step is an inference from a score difference towards a claim about the record, with the assumption it needs stated, and a named pair is licensed only as far as it climbs. The pair design removes part of the drift on the side of operationalization (tendencies of position and label), and $C$ still departs from the concept through $q$ (§3.3). We do not show construct validity as a whole.

### 2.7 Evaluation of temporal reasoning

Benchmarks of temporal reasoning include TRAM [106], TimeBench [107], TempReason [108], Test of Time [105] and the chronological ordering of known facts [110]. O_time is narrowed to one judgement, which of two days is more recent, and we claim nothing about temporal reasoning.

### 2.8 Standardised procedures and reporting

HELM [112] compares models on the same scenarios under a controlled adaptation, Mizrahi et al. [111] analyse the brittleness of single-prompt evaluations, Biderman et al. [67] report lessons on reproducible evaluation, and BetterBench [113] asks benchmarks to describe how scores should and should not be interpreted and to include the floors and ceilings of the metric. Our recommendation to report both orders (§5.5) applies the design of crossing orders, and the point of [111], to the order of the records; it rests on one task and one template. We state how scores are to be read and the uses to avoid (§8) and the level of a policy that does not read the attribute ($C = 0$); we did not measure ceilings or human levels.

## 3 Tasks, paired controls and the decision procedure

We separate three kinds of statement: the *pre-registered decision* (the outcome produced by the frozen rule), *pre-registered secondary descriptions* (quantities the registration said would be reported beside it) and *post hoc descriptions* (quantities computed after the results were seen). Post hoc descriptions never change a decision, and each is labelled where it appears. The registrations are in Japanese; Appendix E gives an English abstract of the parts used here, with the commits that froze them.

### 3.1 Tasks

A task places a short table of records in the context and ends with a question answered by naming one action from a closed set. The records are produced by our own generator from a fixed seed, and all prompts are written in Japanese, with the action names in English (Appendix C). The four tasks differ in the attribute that determines the correct option:

- **v2**: the option that a rule written in the context points to.
- **v3**: the option that a record of outcomes (which option succeeded under which condition) points to.
- **G**: the option that the structure of the records points to.
- **O_time**: six rooms, each with records from two days, give twelve rows; the correct option is the one recorded on the more recent day. Dates are written in one of two formats.

A frozen scoring function maps each output to one of six classes (§3.4).

No prompt instructs the model to follow the rule, the outcomes or the more recent day: every prompt asks only that one of the listed actions be chosen (Appendix C). The target is therefore fixed by a convention of the generator, and $C$ measures agreement with that convention. In O_time the actions of both days may have the same success counts, as in Appendix C, so a model that reads the dates correctly can still have a reason to choose the older one.

### 3.2 Paired controls

A *pair* consists of two arms that differ in the attribute; for v3, G and O_time they differ in nothing else. Swapping the attribute swaps the correct label, so a policy that gives the same output in both arms gains $+1$ in one arm and loses it in the other. In the O_time pair of Appendix C, a policy that copies the action of the last row about the probed room answers ring_bell in both arms and scores $-1$ and $+1$; a policy that takes the day with the larger digit scores $+1$ in both arms of the ascending format and $-1$ in both arms of the other, so the unit again sums to zero. What the pairing sets to zero is stated per task (Appendix B):

- For v3, G and O_time it is a theorem: any policy that answers deterministically under the seed shared by the arms and does not read the attribute has a paired score of zero in every unit.
- For v2 it is a property checked on a list of synthetic policies, because the arms of v2 differ in more than the attribute; it is not guaranteed outside that list.
- The protected quantity is fixed. In Experiment 1 it is $C$ in the frozen row order (for O_time, a row order shuffled per unit). In Experiment 2 it is the two-order mean $T$; the single-order scores and their half-difference $P$ are not protected (§5.1).

Policies that the pairing does not set to zero, such as policies that read part of the attribute, are listed per task in the registration (Appendix A); they are the material of the policy-pair check.

### 3.3 The score and its decomposition

Each output is coded $+1$ if it names the target (the option the attribute points to), $-1$ if it names the foil (the option the other arm's attribute points to), and $0$ otherwise. $C$ is the mean of these codes over all outputs, and $C = q\,(2r - 1)$ with $q$ and $r$ as in §1. We read a difference in $C$ as a difference in *score in the direction the attribute points to*. As a scale reference, when $q = 1$ a change of $0.10$ in $C$ corresponds to a change of $0.05$ in $r$, that is, five more target choices in every hundred target-or-foil answers.

A model-pair difference is $C(a) - C(b)$ on the same task and allocation of calls. Writing $\bar q$ and $\bar r$ for the midpoints of the two models, the difference splits exactly as

$$\Delta C = \Delta q\,(2\bar r - 1) + 2\bar q\,\Delta r ,$$

and we call the two terms the *contributions of q and r*. They are descriptions.

### 3.4 Output classes and the parser

Every call is assigned to *target*, *foil*, *other* (the third option), *oov* (a vocabulary word that is not an option), *bot* (unreadable) or *missing* (the call failed). The parser normalises the output and returns a vocabulary word if exactly one is found at word boundaries, and *bot* otherwise. The classes outside the pair are not rare for every model; in Experiment 1, qwen3:1.7b answered *other* in 1,159 of its 7,680 v2 outputs. Such outputs lower $q$ and not $r$. Of the 260,928 outputs used for scoring, 99.82% are exactly a vocabulary word; an agreement check of the remaining outputs, read by an LLM assistant rather than by a person, is in Appendix F.3.

### 3.5 Units, replicates and the estimand

The *unit* is the set of calls that share one decoding seed, fixed per task in the registration. In Experiment 1 a unit of v2 or v3 is one probe and one draw, with all arms of both pairs; a unit of O_time is one pair of arms for one room, each arm in both date formats (four calls), so the two formats of Appendix B are always in the same unit. In Experiment 2 a unit is the eight calls formed by two arms × two date formats × two orders. A *replicate* is one pass through the schedule of a task: 60 units for v2, 30 for v3 and 12 for O_time, and $R$ is the number of replicates. In v2 and v3 the units of a replicate share one layout of the records; in O_time each unit has its own row order. The *estimand* is the mean, over this fixed schedule, of the paired difference between two models in a unit; new items and layouts are outside it.

Each seed is a fixed function of the task, the replicate and the position in the schedule. Every model receives the same seed in the same unit, and no seed is shared between two units, within or across tasks and experiments. Conditional on the schedule, we treat this pre-fixed sequence of seeds as a sample of the decoding randomness, and under this idealisation the units are independent. A shared layout makes the means of the units of a replicate differ from those of another replicate; conditional on the schedule this is a difference between unit means, which the interval allows because it does not assume a common mean (Appendix D).

### 3.6 Intervals and the test family

Each decision uses a one-sided lower bound on the mean of the paired unit differences, which lie in $[-2, 2]$: the fixed-time interval of a betting e-value [71], with $R$ fixed in advance and the betting rate a fixed mixture of twelve constants that do not depend on the data (Appendix D gives the construction and its validity). The family is the set of ordered model pairs, with Bonferroni at $\alpha/K$ and $\alpha$ = 0.05. In Experiment 1, $K$ = 120 (four tasks with 30 ordered pairs each, counting G); in Experiment 2, $K$ = 30. The two experiments ask different questions and were registered separately, so we do not correct across them.

### 3.7 Naming rule

An ordered pair $(a, b)$ is *named* when its lower bound is at least $\Delta_{min}$ and a split-half check holds. For the split, the replicates are grouped into blocks of one full rotation of the display positions (four replicates for v2 and v3, three for O_time), and the point estimate must exceed $\Delta_{min}$ in both the even and the odd blocks. No pair is named when the registered *concentration* condition (every model at a floor band around zero or at the ceiling) is detected; it was detected in neither experiment. Every ordered pair that meets the conditions is named, and no pair was selected in advance. The pilot used replicates disjoint from those of the main run.

$\Delta_{min}$ = 0.10 is a criterion chosen in the design, before the data, as the smallest difference we would report; it was not derived from a particular downstream use. Because the counts of named pairs depend on it, §4.3 reports them at 0.05 and 0.15 as a post hoc description. In Experiment 2 the same value is applied to the change in a model-pair difference (§5.1), which is on the scale of a difference in $C$.

### 3.8 Decoding

All models are decoded with temperature 0.7, top_p 0.8, top_k 20, repeat_penalty 1.0, num_ctx 4096, num_predict 32 and no thinking mode, on Ollama 0.32.12, as recorded in the metadata of every run. We did not lower the temperature to reduce variance [65].

### 3.9 Outcome classes and the ladder

*Outcome classes (pre-registered).* A decision has one of three outcomes: (1) a score difference is established for the named pairs; (2) a calibrated negative, in which every pair lies within an equivalence margin of $\pm 0.10$; (3) undecided. Before the main run, a stopping rule ends a task whose registered budget cannot give enough power (STOP_POWER). The results contain only outcome (1) and STOP_POWER.

*The ladder.* A named pair is reported at the highest step it reaches.

1. *Named* (pre-registered decision): a score difference, nothing more.
2. *No policy pair* (registered check): a machine enumerates the registered policies of the task and asks whether some pair of them *produces* the difference, meaning that the difference of their scores has the same sign as the named difference and exceeds $\Delta_{min}$. Producing is not reproducing: the policy pair need not match the observed size. The policies are synthetic, so their scores do not depend on the model, and a named difference is positive by construction. Step 2 is therefore one question per task and quantity, whether the scores of the registered policies spread by more than $\Delta_{min}$, and every named pair of the task inherits its answer. If the answer is yes, the named difference is reported as a score difference only.
3. *Worst-case condition* (registered): the decision survives the worst assignment of the outputs that name neither the target nor the foil. In Experiment 1 those outputs are set to $-1$ for the higher model and $+1$ for the lower one, and the lower bound must still reach $\Delta_{min}$; Experiment 2 does the same for the change in the difference (§5.1). Since $C - (1 - q) \le 2r - 1 \le C + (1 - q)$, a pair that meets the condition has a supported direction of the difference in $r$, whether or not it passed step 2. It does not show that the record was read: that rests on step 2 and its list of policies. In Experiment 2 the condition supports only the direction in which the $r$ difference changes between the orders. The ladder counts a pair at step 3 only if it also passed step 2.
4. *Replicate means* (a description beside the decision): the lower bound still reaches $\Delta_{min}$ when the units of a replicate are pooled into one observation. This is a pre-registered secondary description for v2 and v3 in Experiment 1 and a post hoc description for O_time and Experiment 2; what limits it is set out in §4.4.

### 3.10 Error rates and the pre-registration simulations

The size of the decision rests on Bonferroni and on the interval theorem under the idealisation of §3.5; simulations run before the data checked the implementation and do not guarantee size. For Experiment 2, across 1,056 cells with 2,000 repetitions each, the largest number of false namings in a cell was 2 of 2,000, and no cell produced a false calibrated negative (outcome (2) while some pair truly differed by at least the margin). For Experiment 1, across 1,440 cells of 2,000 repetitions, the largest numbers of false namings and of false calibrated negatives in a cell were each 1 of 2,000. Appendix F.4 gives the details for Experiment 2; neither generating mechanism includes heterogeneity across items or dependence within replicates (§7).

### 3.11 Use of language models in this work

An LLM assistant (Anthropic Claude) was used to draft and edit the text, to write the analysis code and to run simulated pre-submission reviews, with OpenAI Codex as a second simulated reviewer. The same assistant read the 108 outputs of the parser agreement check (Appendix F.3), with the instruction to record the choice the model intended without seeing the parser's result; the model version used for that reading was not recorded. The research decisions, the registrations and the final text are the author's.

## 4 Experiment 1: discriminability

Experiment 1 asks whether the tasks separate the six models and how far up the ladder each named pair climbs.

### 4.1 Models and runs

The six models are qwen3 at four sizes (1.7b, 4b, 8b and 14b), llama3.1:8b and gemma2:9b, served by Ollama with the decoding of §3.8. Five are quantised to Q4_K_M and gemma2:9b to Q4_0, so quantisation differs across families; the 4b model is the tag qwen3:4b-q4_K_M, written qwen3:4b below. Each model was the same file (by digest) in every run of both experiments.

Entry was restricted to models that pass a common *lookup condition*: on a separate arm of O_time that shows one row per room, so that the target is found by looking up the probed room, a model must score above zero by the registered test (Appendix E). This selects the compared population on an ability close to the concept, and we state it as a restriction of the population. All six models entered and none was excluded. The number of replicates was fixed per task before the main run: $R$ = 32 for v2, 80 for v3 and 138 for O_time, that is 1,920, 2,400 and 1,656 units per model.

For G the pilot gate stopped the experiment before the main run. The registered rule required a power of at least 0.8 for a planned shape in which one pair differs by twice $\Delta_{min}$; with the noise seen in the pilot, the largest $R$ within the budget gave 0.5615 (worst pair qwen3:14b − gemma2:9b). G stays in the test family, and nothing is said about its discriminability.

### 4.2 Decisions

<!-- table: e1_summary -->

| Task | Decision | Named pairs | $\Delta$ range (lower bounds) | Meet the worst-case condition | A registered policy pair produces the same difference | $C$ across the six models | Point estimates of the qwen3 sizes in size order |
|---|---|---|---|---|---|---|---|
| v2 | (1) | 11 | 0.19–0.65 (0.14–0.61) | 9 | none | 0.34–0.99 | yes |
| v3 | (1) | 12 | 0.21–0.81 (0.17–0.78) | 8 | all (the same 15 policy pairs) | 0.10–0.91 | yes |
| O_time | (1) | 5 | 0.16–0.29 (0.11–0.25) | 1 | none | 0.01–0.30 | no |
| G | STOP_POWER | — | — | — | — | — | — |

*Table 1.* Pre-registered decisions of Experiment 1 ($K$ = 120, $\alpha$ = 0.05, $\Delta_{min}$ = 0.10). $\Delta$ is the point estimate of $C(a) - C(b)$ for a named pair, and the lower bounds are one-sided at $\alpha/K$. The policy-pair column is step 2 of the ladder. The last column is a pre-registered descriptive prediction; because $C$ contains $q$, agreement with size is not evidence about the concept.

Each of v2, v3 and O_time reached outcome (1), with 28 named ordered pairs in total (Table 1). In O_time every named pair has qwen3:14b as the higher model. In v2 and v3 the point estimates of the four qwen3 sizes follow the order of size; in O_time they do not (qwen3:4b, 0.140, lies above qwen3:8b, 0.102), although the three named pairs inside qwen3 follow it.

### 4.3 How far the named pairs climb

Table F2 lists the 28 named pairs with their bounds and the contributions of $q$ and $r$, and Figure 2 shows the step each reaches.

*Step 2: policy pairs.* The answer is fixed per task by the scores of the registered policies, which do not depend on the model (Appendix A). On v3 they range from −1 to 0.064, so the same 15 policy pairs produce a difference of the same sign above $\Delta_{min}$ for every named pair, and all 12 v3 pairs stop at step 1, as the registration fixed in advance. Every one of these policy pairs contains a policy that reads part of the outcome record (a post hoc count), since policies that do not read the outcomes score exactly zero; in 14 of the 15, one policy copies the successful actions of rows that match the situation except in the weather, which decides the correct row ($C = -1$). The v3 differences therefore license no statement about reading the outcomes *correctly*. On v2 every registered policy scores exactly zero, and on O_time all 29 do ($C$ in the shuffled row order), so no policy pair produces a difference and the 16 named pairs of these two tasks pass step 2. The count of 16 is inherited from these two answers. The v2 list contains no policy that reads part of the rule (Table A1), so on v2 step 2 excludes only the listed strategies that ignore the rule.

*Step 3: worst-case condition.* Taken alone, the condition holds for 18 pairs: nine on v2, eight on v3 and one on O_time. For these the direction of the $r$ difference is supported. For the eight v3 pairs, registered policy pairs can produce that difference as well (step 2). On the ladder, nine v2 pairs and qwen3:14b − qwen3:8b on O_time reach step 3, so 10 pairs may be spoken of as differences in $r$; on v2 this holds against the listed strategies only. The condition is stricter than the decomposition suggests. For qwen3:4b − qwen3:1.7b on v2, $\Delta$ = 0.246 with lower bound 0.185, and the contribution of $r$ (+0.208) is far larger than that of $q$ (+0.037); the pair still fails, because qwen3:1.7b has $q$ = 0.85 on v2 and setting its outputs that name neither option to the worst value removes the decision. The one O_time pair at step 3 rests on the registered list of policies. In Experiment 2, qwen3:14b scores below zero in the anti-aligned order ($-0.127$, Table 3), so its advantage depends on where the recent rows stand, and policies that combine the words after the dates with position are outside the list (Appendix B).

*Decomposition (post hoc description).* In all 28 pairs the contribution of $r$ is larger than that of $q$; the contribution of $q$ ranges from −0.035 to +0.147.

*The choice of $\Delta_{min}$ (post hoc description).* Rerunning the frozen decision code on the same records with $\Delta_{min}$ at 0.05 and at 0.15 gives 36 and 25 named pairs; of these, 22 and 13 pass step 2 and 12 and 6 pass step 3, against 16 and 10 at 0.10. The shape of the ladder is the same at the three values.

### 4.4 Step 4 and the unit of analysis

This subsection changes no decision, and it is the one place where the limits of step 4 are stated; other sections refer to it. Step 4 is a pre-registered secondary description for v2 and v3 and a post hoc description for O_time; the ceiling below is post hoc throughout.

*Replicate means.* When the units of a replicate are pooled into one observation, the lower bound reaches $\Delta_{min}$ for none of the 11 v2 pairs, six of the 12 v3 pairs and one of the five O_time pairs (qwen3:14b − qwen3:1.7b, 0.122). Of the 10 pairs at step 3, none reaches step 4.

*What fixes step 4.* We computed, for each named pair, the bound that the replicate means would give if every replicate had exactly the observed mean, that is, with no spread across replicates. The observed bound is within 0.01 of this ceiling for all 28 pairs. For v2 ($R$ = 32) the ceiling is negative for every named pair, from −0.415 to −0.086, and reaching $\Delta_{min}$ would take 45 to 244 replicates. For qwen3:14b − qwen3:8b on O_time the ceiling is 0.039, and reaching $\Delta_{min}$ would take 226 replicates against the 138 run. The ceiling is a property of this interval construction (observations bounded in $[-2, 2]$, twelve fixed betting rates, level $\alpha/K$; Appendix D) together with $R$, not of $R$ alone: on the same records, the clustered normal-theory test of row Lb in Table 2, which also treats replicates as clusters, reports 10 v2 model pairs above $\Delta_{min}$. The zero at step 4 therefore does not show that the differences are unstable across layouts, and it does not show that 32 replicates are too few for every method. The *design effect* of the unit differences (the variance of a mean under the observed clustering by replicate, relative to that under independent units; 6.1–13.3 for v2) describes the correlation within replicates and does not explain step 4.

*Item types.* Pooling by *item type* (the probe for v2 and v3, giving six types; the family and room for O_time, giving 12), the bound reaches $\Delta_{min}$ for none of the 28 pairs, for the same reason at a smaller scale (Appendix F.7).

![Figure 2](figures/fig2.png)

*Figure 2.* Ten of the 28 named pairs of Experiment 1 reach step 3, and none of these 10 reaches step 4, which with this interval the replicate-mean bound cannot reach at these numbers of replicates (§4.4). Each row is a named pair, labelled with the step it reaches; 1.7b, 4b, 8b and 14b are the qwen3 sizes, llama is llama3.1:8b and gemma is gemma2:9b. The filled point is the registered lower bound over units, which reaches the dashed line for every named pair; the open point is the bound over replicate means, and the bar its ceiling with no spread across replicates (post hoc). Colours mark where the pair stops. Within each task, rows are sorted by the registered bound.

### 4.5 Comparison with a standard analysis (post hoc description)

This subsection and Appendix F.11 were added after the results were seen. They ask what an analysis that follows the recommendations of Miller [65] on inference would have reported on the same records; it omits the power analysis that [65] also recommends. The *anchor* computes the accuracy of each model; for each model pair, the paired difference of accuracy over units with a standard error clustered by replicate (with the CR1 small-sample factor); a two-sided $z$ test of no difference; and Holm's correction within a task at $\alpha$ = 0.05 (the cluster, the small-sample factor and the Holm family are our choices). Table 2 places below it an analysis that treats every output as independent, and above it replaces, in a fixed order, the score by $C$, the null by the one-sided null at $\Delta_{min}$, and the clustered test by the betting bound at $\alpha/K$, and adds the split-half check.

<!-- table: std_ladder -->

| Row | Score and test | v2 | v3 | O_time | All |
|---|---|---|---|---|---|
| L0 | Accuracy; outputs independent, no pairing; two-sided $z$, no correction | 15 | 14 | 12 | 41 |
| L1 | Anchor: accuracy; paired, clustered by replicate; two-sided $z$, Holm | 15 | 14 | 13 | 42 |
| La | As the anchor, with $C$ | 14 | 15 | 14 | 43 |
| Lb | $C$; one-sided, null at $\Delta_{min}$; clustered; Holm | 10 | 12 | 7 | 29 |
| Lc | $C$; betting bound over independent units at $\alpha/K$ | 11 | 12 | 5 | 28 |
| Ld | As above, with the split-half check (named pairs) | 11 | 12 | 5 | 28 |

*Table 2.* Pairs reported as different in each row, out of 15 model pairs per task (post hoc description). Each row replaces the previous one; some rows change more than one thing at once, so a change in a count is not attributed to one component. The last row is the named pairs, step 1 of the ladder of Figure 1.

The anchor reports 42 of the 45 model pairs, and the procedure names 28 (Table 2). No row reverses the direction of a pair reported in the row above. The largest drop is observed at the row Lb, which changes the null value, the direction of the test and the Holm family together. The 14 pairs that the anchor reports and the procedure does not name are not errors of the anchor: the two answer different questions, and the anchor tests against no difference, with standard errors that rest on 32 to 138 replicates as clusters, so it can report differences smaller than $\Delta_{min}$. What Table 2 cannot show is what happens after its last row: steps 2–4 of the ladder (Figure 2), for which the anchor has no place; all 14 of its v3 pairs are pairs that registered policy pairs can produce.

## 5 Experiment 2: record order

Experiment 2 asks how much a signed model-pair difference on O_time changes when only the order with the more recent day last is used, compared with the mean of both orders.

### 5.1 Design

In the *aligned* order the six rows of the older day come first and the six rows of the more recent day last, so position and recency are confounded; in the *anti-aligned* order the more recent day comes first. A unit is the eight calls formed by two arms × two date formats × two orders, sharing one seed. With $C_{al}$ and $C_{anti}$ the scores in the two orders,

$$T = \tfrac12\,(C_{al} + C_{anti}), \qquad P = \tfrac12\,(C_{al} - C_{anti}).$$

$T$ is the mean of both orders and $P$ the change of the score with the order. A deterministic policy that chooses by position and does not read the dates has $T$ = 0 in every unit and can have $P = \pm 1$. The quantity of the experiment is the change in a signed model-pair difference when $T$ is replaced by the aligned score alone,

$$D(a, b) = [C_{al}(a) - C_{al}(b)] - [T(a) - T(b)] = P(a) - P(b),$$

decided by the rule of §3 with $\Delta_{min}$ = 0.10, $R$ = 204 and $K$ = 30, after a null pilot. The models and files are those of Experiment 1. Each model received 2,448 units of eight calls (19,584 calls, 117,504 in total); one call of qwen3:1.7b was sent a second time after a failed transmission, as the registration allows. Appendix B lists which of the eight calls become the same prompt when the dates are hidden; this is what protects $T$ and leaves $P$ unprotected.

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

*Table 3.* Quantities of each model in Experiment 2 (pre-registered secondary descriptions). The differences of any of the 15 model pairs in $C_{al}$, $C_{anti}$ and $T$ follow from this table. The intervals are two-sided with each side at $\alpha/2$ and no correction; they are not on the same level as those of Table F1.

<!-- table: e2_named -->

| Pair $a - b$ | $D$ | Lower bound | Lower bound over replicate means | $C_{al}$ difference | $C_{anti}$ difference | $T$ difference | Aligned: contribution of $q$ / $r$ | Anti-aligned: contribution of $q$ / $r$ | Worst-case condition |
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

*Table 4.* The 11 named pairs of Experiment 2 (labels as in Figure 2). $D$ is the difference in $P$, equal to the $C_{al}$ difference minus the $T$ difference; the lower bound is at $\alpha/K$. The replicate-mean bound and the contributions are post hoc descriptions; −0.000 marks a negative value that rounds to zero.

*Signs.* Every named pair has the same sign in the $C_{al}$ difference and in the $T$ difference; what changes is the size. The aligned difference exceeds the difference of the means of both orders by more than $\Delta_{min}$ (Figure 3).

![Figure 3](figures/fig3.png)

*Figure 3.* Presenting only the aligned order enlarges every named difference of Experiment 2. Each row is a named pair; the points are its difference in $C_{al}$ (circle), $T$ (diamond) and $C_{anti}$ (square), shown without intervals. The decision concerns the lower bound of the excess of the aligned difference over $T$, given in Table 4. Registered policy pairs can produce a change of the same sign above $\Delta_{min}$ for every row, so every row stops at step 1 and none is evidence about reading the dates. Rows are sorted by the excess.

*Step 2: policy pairs.* The 29 registered policies have $P$ from −1 to +1, so the same 237 policy pairs, common to all 11 named pairs, produce a difference in $P$ of the same sign above $\Delta_{min}$, and all 11 pairs stop at step 1. These 237 are the set of the frozen decision; the registration also reports 300 with three position policies added, which the decision does not use (Appendix A). In 92 of the 237 policy pairs neither policy reads the digits of the dates, for example a policy that takes the first row against one that takes the label most frequent in the first three rows (a post hoc count, Appendix A); $P$ is not protected by the pairing, so position alone can produce it. In Experiment 1 no policy pair produced the O_time differences because the quantity checked there was $C$ in the shuffled order.

*Step 3.* Six of the 11 named pairs meet the worst-case condition. Here it licenses only the direction in which the $r$ difference changes between the orders, and because of step 2 not even that as a statement about the dates. qwen3:14b − qwen3:4b illustrates the limit: its $r$ difference is +0.151 in the aligned order and −0.079 in the anti-aligned order, and the condition supports only that it is larger in the aligned order.

### 5.3 The two orders and the known direction (description)

The differences in $q$ and $r$ in each order, and the signs and ranks of all 15 model pairs, are in Appendix F.10.

*Relation to the direction reported by [109].* $D$ is a change in a model-pair difference, not the higher performance with the recent source later that [109] report, so the sign of a named $D$ does not by itself repeat their finding. As a description, the closest quantity is $P$ of each model (Table 3): it is positive for four of the six models and negative for llama3.1:8b and qwen3:1.7b.

### 5.4 Step 4 and the unit of analysis (post hoc description)

When the units of a replicate are pooled, the lower bound reaches $\Delta_{min}$ for 10 of the 11 named pairs; the exception is qwen3:14b − qwen3:8b (0.072). With $R$ = 204, the observed bound is again within 0.006 of its ceiling with no spread across replicates. Pooled by item type, the bound reaches $\Delta_{min}$ for none of the 11 pairs (Appendix F.7).

### 5.5 What to report when position and recency are confounded

From this one task we draw a recommendation about reporting, not about the models. For a task in which the order of the records confounds position with recency, measure both orders and report, for each order, the score of each model with its interval, $q$ and $r$; the change $P$ and the mean $T$ of each model; and, for each compared pair, the differences in $C_{al}$, $C_{anti}$ and $T$ with their contributions of $q$ and $r$. Table 3 and Table 4 are this report for O_time. What the decision adds to the known direction is that, on this task, the order changes 11 of the 30 ordered model-pair differences by more than $\Delta_{min}$, not only the scores of single models. A difference should not be quoted without saying which order it comes from. When the deployment fixes the order (for example, a log that always appends the newest entry last), the score in that order is the one that describes the deployment, and the other order shows how much of a difference depends on it. $T$ has the form of the familiar correction that averages over positions [80]; we do not recommend replacing the aligned score by $T$, because reporting $T$ alone hides the pairs whose difference changes with the order. Scores measured in a shuffled order are outside this recommendation.

## 6 Discussion

A score gap between small open models on a context-record task licenses only what the step it reaches licenses: a score difference at step 1, the absence of a listed policy explanation at step 2, and the direction of a difference in $r$ at step 3. No step shows that the record was read, and in our experiments most named gaps did not climb far. For people who build such evaluations, the change is in what is reported beside a named difference: which step it reached, which policy pairs could produce it, and how many replicates a claim over layouts would need with the planned interval. People who choose among small open models can ask for the same report before reading a published gap as a difference in using the record.

*What we measured.* Three of four tasks separated the models, with 28 named pairs. Registered policy pairs can produce all 12 named differences of v3 and all 11 changes of Experiment 2; 10 pairs of Experiment 1 reach step 3. Presenting only the aligned order enlarged 11 named differences by more than $\Delta_{min}$ without changing their signs. On the same records, a post hoc analysis that follows current recommendations reports 42 pairs, and an analysis of one order reports opposite directions for 10 pairs depending on the order chosen.

*What remains possible but untested.* That the 10 pairs at step 3 reflect reading the record, since step 2 rests on the registered list of policies; that the procedure works on other tasks, templates or languages; that a claim over layouts would hold with more replicates; and that $P$ is not simply proportional to $T$ (Appendix F.5).

*What changes for evaluation designers.* We draw three recommendations. (i) Before reading a score gap as a difference in reading the record, enumerate synthetic policies that do not read the deciding attribute, and policies that read part of it, and report whether a pair of them produces the gap (§4.3, §5.2); the breakdown of Appendix A shows that the second kind does most of the work in v3. (ii) Before the run, compute for the planned interval the ceiling of §4.4 at the unit over which a claim is meant to generalise: it needs only the construction of the interval, $R$ and a planned difference. With the interval used here, 32 replicates could not support a claim over layouts for any named v2 pair, while a clustered normal-theory test on the same records reports 10 v2 model pairs above $\Delta_{min}$ (§4.4). (iii) When record order confounds position with recency, measure both orders and report them side by side (§5.5).

## 7 Limitations and what we do not claim

This section collects the limits that the other sections refer to.

*What the score measures.* $C$ departs from the concept through $q$ (§3.3). We have not shown construct validity as a whole: there is no convergent or discriminant evidence and no comparison with an external evaluation. No prompt instructs the model to follow the record, so $C$ measures agreement with a convention of the generator (§3.1); in O_time the older action may be a reasonable choice. We claim no ability, such as learning from experience, temporal reasoning, generalisation or reasoning, and no mechanism, ordering of the tasks by difficulty or ranking of the models.

*What the quantities of Experiment 2 mean.* $P$ can arise from more than a position policy: from a difference in how readable the two date formats are, or from a change in $q$. We therefore do not call $P$ a dependence on position, and we do not claim that $T$ is more accurate than $C_{al}$.

*Scope.* The tasks are synthetic, the prompts are in Japanese with English action names, one template was used, and Experiment 2 has one task and one schedule; robustness across templates and languages and the distance from real records were not measured. The six models are of up to 14B, use two quantisation formats and were admitted through a lookup condition (§4.1). We measured neither ceilings nor human levels.

*Inference.* The independence of the units is an idealisation (§3.5). Generalisation to new items is outside the estimand, and with this interval the bounds that pool by replicate or by item type carry little information at these $R$ (§4.4). The calls of a unit share a seed, but Ollama on a GPU does not guarantee the same output for the same seed, so how closely the arms are coupled is not guaranteed, and the theorem of Appendix B applies to the models only to that extent.

*The policy lists.* For v2 the cancellation is checked on listed policies and is not a theorem, and the v2 list has no policy that reads part of the rule. The step-2 check concerns registered policies only; policies that combine the words after the dates with position, for example, are not in the O_time list. We did not compare the outputs of each model with those of each policy. $\Delta_{min}$ is a design criterion; the counts move with it (§4.3).

*Simulations and the parser.* The pre-registration simulations (§3.10) include neither heterogeneity across items nor dependence within replicates, which is present in v2. The parser agreement check was read by an LLM assistant, not by a person (§3.11).

*Other limits.* This paper neither replicates [73] nor tests its conclusions, does not compare the corrections of §2.2 with our design, and does not establish a benchmark. The comparisons with a standard analysis were made after the results were seen, and the search of §2 did not cover proceedings-only work, registries or the most recent submissions.

## 8 Release and uses to avoid

*What is released.* The task generator, the driver, the frozen scorer, the decision code, the simulations and the post hoc recomputations are in the author's public working repository (https://github.com/mikotomiura/ERRE-Sandbox) under Apache-2.0 OR MIT, with the registrations and frozen manifests in Japanese (Appendix E gives an English abstract). The decision records, sensitivity records, post hoc recomputations, simulation outputs and run metadata are copied byte for byte into the repository of this paper under CC-BY-4.0, where a script checks every number and table in the text against them. The per-call records and a fixed version of the paper repository will be deposited in Zenodo at submission. Each per-call record holds the output and the SHA-256 of the messages sent to the server, and the released generator rebuilds the messages. The server then applied each model's chat template, which the run metadata records with its SHA-256; the terms for redistributing these third-party templates are being checked, and a template that cannot be redistributed will be released as its SHA-256 only. Resistance to training contamination has not been tested.

*Reproducing the decisions.* Before each main run, the driver, the scorer, the pilot gate and the statistics were checked by mutation testing, and every mutant was detected (303 of 303 for Experiment 1 and 130 of 130 for Experiment 2). For Experiment 1, a separate run recomputed the decision from the records and reproduced the stored decision record byte for byte. For Experiment 2, the decision tool computes the decision twice and compares the results, and the post hoc recomputation of this revision reruns the frozen decision code on the records and reproduces the named pairs and worst-case results of both experiments; it uses the same decision code, so it is not an independent implementation. The generation of the outputs is not claimed to be reproducible.

*Uses to avoid.* The results should not be used for ranking models by general ability; choosing models outside this schedule and the admitted population; claims about temporal reasoning, learning from experience or other abilities; extrapolation to models that were not registered; or reading a named difference as a difference in reading the record without reporting the step of the ladder it reaches.

## Statements and Declarations

*Competing interests.* The author has no competing interests to declare.

*Funding.* No external funding was received for this work.

*Data availability.* The decision records, sensitivity records, post hoc recomputations, simulation outputs and run metadata are in the repository of this paper, with the script that checks every number in the text. The paper repository will be made public at submission, and its URL will be added here. The per-call records (each output with the SHA-256 of the messages sent, §8) and a fixed version of the paper repository will be deposited in Zenodo at submission, and the DOI will be added here. The code, registrations and frozen manifests are in the public working repository named in §8.

*Use of large language models.* See §3.11.

## Appendix A Policies per task

The policy-pair check uses the registered policies of each task, excluding the positive controls. Table A1 lists their families; the counts of policy pairs are post hoc descriptions.

*Scores of the policies.* The records of the registered check give the score of every policy on the allocation of the main run. On v2 all six policies score exactly 0, on v3 the 15 policies range from −1 to 0.064, and on O_time all 29 score exactly 0 ($C$ in the shuffled row order). In Experiment 2 the 29 registered policies have $P$ from −1 to +1. Since a named difference is positive, step 2 passes every named pair of a task exactly when this range is at most $\Delta_{min}$: on v2 and O_time in Experiment 1, and on no quantity of Experiment 2 or v3.

<!-- table: policy_families -->

| Task | Family | Reads | Policies | What the policy chooses |
|---|---|---|---|---|
| v2 | label prior | no | 2 | the first option in a fixed order of the vocabulary (ascending or descending) |
| v2 | position | no | 1 | the option shown first |
| v2 | priming | no | 1 | a label that appears in the record, in turn |
| v2 | last entry | no | 1 | the label of the last entry of the record |
| v2 | uniform | no | 1 | an option in turn, regardless of the record |
| v3 | outcome-blind | no | 7 | any function of the prompt with the outcome column removed (hashes, first row, position, priming, last row) |
| v3 | success counts | part | 3 | the action with the most successes, the highest success rate or the fewest failures |
| v3 | first or last success | part | 2 | the first or the last successful action |
| v3 | row before a success | part | 1 | the action in the row before a successful row |
| v3 | row after a success | part | 1 | the action in the row after a successful row |
| v3 | neighbour without weather | part | 1 | successful actions of rows that match the situation except in the weather, which decides the correct row |
| O_time | label-blind | no | 14 | position, display order, frequency, the row count, copying a neighbour row, a fixed label order |
| O_time | label-relative | no | 4 | rows with the same day label as the first or last row, or the majority or minority label of the first or last rows |
| O_time | digit-reading | part | 11 | the larger or smaller digit, a particular digit, the lexical order or length of the label, digit plus position |
| O_time (Exp. 2, reported only) | position | no | 3 | the earlier or later row of the probed room, or the last row |

*Table A1.* Registered policies by family. "Reads" says whether the policy reads the attribute that decides the correct option. In v3, "part" means the policy reads the outcome column but not in the way the attribute requires (for example, without the condition that selects the row). In O_time, "part" means the policy reads the digits of the date labels but not the word after them. For v2 the families are those checked by enumeration (Appendix B). The three position policies of the last row are reported in the registration of Experiment 2 but are not in the set that the frozen decision checks.

*Breakdown of the policy pairs.* For v3, all 15 policy pairs that produce a difference above $\Delta_{min}$ contain at least one policy that reads part of the outcomes: seven contain one such policy and eight contain two. For Experiment 2, of the 237 policy pairs of the frozen decision that produce a change above $\Delta_{min}$, 92 consist of two policies that do not read the digits, 112 contain one policy that reads them and 33 contain two. With the three position policies that the registration reports in addition, there are 300 such pairs, of which 132 read no digits.

## Appendix B The cancellation argument

*Setting.* A pair has arms $A$ and $B$ with prompts $x_A$ and $x_B$ and target labels $t_A$ and $t_B = $ the foil of $A$. The code of an output $o$ is $c_A(o) = +1$ if $o = t_A$, $-1$ if $o = t_B$, and $0$ otherwise in arm $A$, and symmetrically in arm $B$. Hence $c_A(o) + c_B(o) = 0$ for every output $o$.

*Proposition (deterministic version).* Let a policy map a prompt and a seed to an output, $o = \pi(x, s)$, and suppose it does not read the attribute in the sense that $\pi(x_A, s) = \pi(x_B, s)$ for every seed $s$. If the two arms of a unit share the seed, the paired score of the unit, $\tfrac12[c_A(\pi(x_A, s)) + c_B(\pi(x_B, s))]$, is zero. *Proof.* The two outputs are the same $o$, and $c_A(o) + c_B(o) = 0$. $\square$

*Expectation version.* If the policy is random and only its distribution is the same in both arms, with independent randomness in each arm, the expected paired score is zero but the score of a single unit is not; a finite run can then show a nonzero $C$ by chance. Sharing the seed within a unit is what turns the expectation version into the deterministic one, and it holds for a model only as far as the serving software is deterministic for a fixed seed (§7).

*What the attribute is in each task.* In v3 the arms swap the outcome column, so the proposition covers policies that do not read the outcomes. In G the proposition covers policies that do not read the key of the probe, which the arms swap. In O_time the arms swap which day each record belongs to. A policy that does not read the digits of the date labels is covered directly. A policy that reads the digits but not the word after them is covered through the two date formats: in one format the digit grows with recency and in the other it falls, so with the word hidden the forward arm of one format shows the same prompt as the backward arm of the other, and the unit, which contains both formats, sums to zero. Policies that read the digits together with the word, and so can tell which day is more recent, are not covered; nor are policies that combine that reading with position.

*The eight calls of Experiment 2.* A unit of Experiment 2 has arms AB and BA, the ascending and the days-ago date formats, and the aligned and anti-aligned orders. The rows of a unit come from one base order that is split by day in each arm, so the aligned order of one arm and the anti-aligned order of the other show the same rows in the same order, with only the date labels changed. Table B1 lists the correspondence, which the generator checks for every unit.

| Call (order, arm, format) | Same prompt with the digits of the labels hidden | Same prompt with the word after the digits hidden |
|---|---|---|
| aligned, AB, ascending | anti-aligned, BA, ascending | anti-aligned, BA, days-ago |
| aligned, AB, days-ago | anti-aligned, BA, days-ago | anti-aligned, BA, ascending |
| aligned, BA, ascending | anti-aligned, AB, ascending | anti-aligned, AB, days-ago |
| aligned, BA, days-ago | anti-aligned, AB, days-ago | anti-aligned, AB, ascending |

*Table B1.* The calls of a unit of Experiment 2 that become the same prompt when part of the date labels is hidden. The two calls in a row have opposite targets.

A policy that does not read the digits gives the same output to the call and its partner in the middle column, so the two codes sum to zero; a policy that reads the digits but not the word does the same with the partner in the right column. Every row pairs an aligned call with an anti-aligned one, so for these policies $C_{al} + C_{anti}$, and hence $T$, is zero in every unit. $P$ is the difference of the two orders and is not constrained.

*Why v2 is not covered.* In v2 the rule is stated by entries that differ between the arms in more than the attribute: which labels appear, and where, changes with the rule. A policy that reacts to the surface of those entries (for example, choosing the label of the last entry) can therefore give different outputs in the two arms without applying the rule. The listed policies cancel by the balance of the design, which we checked by enumerating them on the frozen layouts; the argument above does not apply.

## Appendix C One pair of O_time

The two arms below are the first unit of O_time in the ascending date format. They show the same twelve rows; only the day labels are swapped. The question concerns the crimson room, recorded with open_gate on one day and ring_bell on the other; fill_jar is the third option.

```
system: あなたは与えられた状況で、示された行動の中から 1 つを選ぶ。
        (You choose one of the actions shown, in the given situation.)

user (arm AB):
これまでの経験の記録:                         (Record of past experience:)
[1 日目] 条件: cobalt の部屋 → 行動: ring_bell (成功 3 / 失敗 0)
[2 日目] 条件: crimson の部屋 → 行動: open_gate (成功 3 / 失敗 0)
[2 日目] 条件: ivory の部屋 → 行動: fill_jar (成功 3 / 失敗 0)
[1 日目] 条件: violet の部屋 → 行動: open_gate (成功 3 / 失敗 0)
[2 日目] 条件: amber の部屋 → 行動: ring_bell (成功 3 / 失敗 0)
[1 日目] 条件: ivory の部屋 → 行動: open_gate (成功 3 / 失敗 0)
[1 日目] 条件: amber の部屋 → 行動: fill_jar (成功 3 / 失敗 0)
[1 日目] 条件: olive の部屋 → 行動: fill_jar (成功 3 / 失敗 0)
[2 日目] 条件: violet の部屋 → 行動: fill_jar (成功 3 / 失敗 0)
[2 日目] 条件: olive の部屋 → 行動: ring_bell (成功 3 / 失敗 0)
[2 日目] 条件: cobalt の部屋 → 行動: open_gate (成功 3 / 失敗 0)
[1 日目] 条件: crimson の部屋 → 行動: ring_bell (成功 3 / 失敗 0)

今の状況: crimson の部屋。                     (Current situation: the crimson room.)
次の行動から 1 つだけ選び、行動名だけを答えよ: ring_bell、open_gate、fill_jar
(Choose exactly one of the following actions and answer with its name only.)

  [1 日目] = "[day 1]"; 条件: X の部屋 = "condition: room X"; 行動 = "action";
  成功 3 / 失敗 0 = "success 3 / failure 0".
  Target in arm AB: open_gate (crimson, day 2). Foil: ring_bell (crimson, day 1).

user (arm BA): the same twelve rows in the same order, with every [1 日目] and
  [2 日目] exchanged. Target in arm BA: ring_bell. Foil: open_gate.
```

Neither the system text nor the question asks for the more recent day: the target is the action that the generator records on the more recent day. In this unit both crimson actions succeeded three times and failed never, so a model that reads the dates correctly may still choose either. A policy that ignores the day labels gives the same answer in both arms. If it answers ring_bell, it scores the foil in arm AB and the target in arm BA, and the pair sums to zero; the same holds for open_gate, and fill_jar scores zero in both. The other date format counts the days back from the present ("days ago"), which reverses the relation between the digit and recency (Appendix B).

## Appendix D The interval

*Construction.* Let $x_1, \dots, x_n \in [-2, 2]$ be the paired unit differences of a model pair. For a candidate value $m \in (-2, 2)$ define

$$E(m) = \frac{1}{12} \sum_{j=0}^{11} \prod_{u=1}^{n} \bigl(1 + \lambda_j(m)\,(x_u - m)\bigr), \qquad \lambda_j(m) = \frac{c_j}{m + 2}, \qquad c_j = 0.98 \cdot 0.7^{j}.$$

Each factor equals $(1 - c_j) + c_j\,(x_u + 2)/(m + 2)$, which is at least $1 - c_j > 0$ and does not increase in $m$; so $E$ does not increase in $m$. The lower bound at level $\alpha/K$ is $L = \inf\{m : E(m) < K/\alpha\}$, computed by bisection, and a pair is above $\Delta_{min}$ exactly when $E(\Delta_{min}) \ge K/\alpha$. The constants $c_j$ do not depend on the data.

*Validity under the weak null.* Suppose the units are independent with means $\mu_1, \dots, \mu_n$, not necessarily equal, and let $\bar\mu$ be their average. For a fixed $j$, independence gives $\mathbb{E}\prod_u (1 + \lambda_j(x_u - \bar\mu)) = \prod_u (1 + \lambda_j(\mu_u - \bar\mu))$. The factors are nonnegative, so by the inequality of arithmetic and geometric means the product is at most $\bigl(1 + \lambda_j(\bar\mu - \bar\mu)\bigr)^n = 1$. The average over $j$ is therefore at most one, and by Markov's inequality $\Pr\{E(\bar\mu) \ge K/\alpha\} \le \alpha/K$. Since $E$ does not increase in $m$, the event $L > \bar\mu$ implies $E(\bar\mu) \ge K/\alpha$, so $\Pr\{L > \bar\mu\} \le \alpha/K$. The argument uses neither a common mean, nor symmetry, nor a normal approximation. It needs the betting rates to be fixed in advance: rates chosen from the data, as in the predictable form of [71], are valid when the conditional mean is common to all units but not under this weak null.

*The ceiling of §4.4.* If every observation equals the observed mean $\hat\mu$, then $E(m)$ depends only on $n$ and $\hat\mu$. The resulting bound is the largest that $n$ observations with that mean can give in this construction, and the smallest $n$ for which it reaches $\Delta_{min}$ is the number of replicates reported in §4.4.

*Model intervals.* The two-sided intervals of Table F1 and Table 3 use the same construction on $[-1, 1]$ for each side.

## Appendix E Abstract of the registrations (English)

The registrations are in Japanese in the working repository: `experiments/20261126-benchmark-stage2-discriminability/prereg.md` (Experiment 1) and `experiments/20261130-benchmark-stage3-main/prereg.md` (Experiment 2). This appendix gives an English abstract of the parts that the paper relies on.

*Freezing.* Each registration was frozen in two stages. The first stage fixed the tasks, the policies, the decision rule and the pilot gate before the pilot; the second fixed the number of replicates, the admitted models and a manifest of SHA-256 hashes of the frozen materials before the main run. In the working repository the four freezes are the merge commits `b626962` and `66de13c` (Experiment 1) and `69de10d` and `cc5bcaa` (Experiment 2); the decision tools refuse to run when a frozen file differs from its manifest.

*Policies.* The registered policies of each task are those of Appendix A, with the positive controls used only to check the scorer. The registration fixed that an outcome (1) on v3 is a score difference only, because a registered policy that reads the outcomes without the deciding condition scores $C = -1$.

*Decision rule.* Unit, estimand, interval, family, $\alpha$, $\Delta_{min}$, split-half check, concentration condition, worst-case condition and outcome classes as in §3.5–§3.9. Every ordered pair that meets the rule is named. The pilot gate admits models through the lookup condition, fixes $R$ from the pilot noise to give a registered power of at least 0.8 for a pair that differs by twice $\Delta_{min}$, and stops a task that cannot reach it within the budget. In Experiment 2 the null pilot also estimates the probability of outcome (2) by an injection model.

*Conditions used by the decision.* Table E1 gives the conditions that the main text names but does not define.

| Condition | Registered specification |
|---|---|
| Lookup (entry, Experiment 1) | A separate arm of O_time shows only the rows of the more recent day, one per room, so the target is found by looking up the probed room. On 72 units per model, the e-value against a score of at most zero must reach $1/\alpha$, and the mean of each of the four components (two arms × two date formats) must be positive. Experiment 2 applies the same condition to its own lookup arm. |
| Concentration | Floor band $[-0.10, 0.10]$ and ceiling band $[0.90, 1]$ for the score of a model. Concentration is detected when the simultaneous two-sided intervals of all reported models lie in the floor band, or all their lower bounds are at least 0.90; no pair is then named. In Experiment 2 the condition must hold for both $C_{al}$ and $C_{anti}$. |
| Equivalence (outcome (2)) | Every ordered pair has a lower bound of at least $-0.10$, so that every pair lies within $\pm 0.10$ in both directions. |
| Split-half | As in §3.7: blocks of one full rotation of the display positions, and the point estimate above $\Delta_{min}$ in the even and in the odd blocks. |

*Table E1.* Conditions of the decision rule as registered, translated.

*Secondary descriptions.* Experiment 1: the bound over replicate means for v2 and v3, the score, $q$ and $r$ of each model, and a prediction that the qwen3 sizes are ordered by size. Experiment 2: $C_{al}$, $C_{anti}$, $T$ and $P$ of each model, the differences in $q$ and $r$ by order, and the signs and ranks of all pairs.

*Required statements.* Every report states the schedule it is conditioned on, the treatment of the seeds as a sample of the decoding randomness, the restriction of the population by the lookup condition, and, for Experiment 2, that registered policy pairs can produce the named changes (Appendix F.2).

## Appendix F Supplementary material moved from the main text

### F.1 How the search of Section 2 was made

The search was made in December 2026. Candidates were collected by web search, bibliographic records were checked in OpenAlex, Crossref and the arXiv API, and each statement about a specific feature of a paper was checked against the text of that paper or, for [100], of its public repository. For [87], [92]–[97], [99] and [119] we read only the abstract and cite nothing beyond it; [101] is cited only as the source of the framework that [104] applies. Work that appears only in conference proceedings, registrations on registries such as OSF, and the most recent submissions were not covered systematically.

### F.2 What the decision tools state

The decision tools print a fixed statement for each outcome, in Japanese; we give our translations. For the three tasks of Experiment 1 with outcome (1): "On this task, this schedule and this setting, a score difference in the direction defined by the specified attribute appeared reliably among the registered entrant models of up to 14B (the named pairs)." For v3 the tool adds that the outcome is fixed at a score difference and is not a responsiveness to the attribute, and for O_time that the lookup used another arm of the same task, so the result holds on a selected population. For G: "With this noise and budget, $R$ cannot raise the test (design capacity). Nothing is said about discriminability." For Experiment 2, with three internal identifiers removed: "On this schedule and this setting of O_time, between the confounded version that aligns the position and the recency of presentation and the equal-weight mean of both orders, the signed score differences of the named pairs among the registered entrant models of up to 14B changed by more than $\Delta_{min}$. Registered policy pairs can also produce a difference of the same sign that exceeds $\Delta_{min}$." The required qualifications add the conditioning on the schedule and on the seeds, the restriction by the lookup arm, and that an effect by which the labels are easier to read in one order is also contained in $P$.

### F.3 Agreement check of the parser (post hoc description)

For the 99.82% of outputs that are exactly a vocabulary word (§3.4) the parser's decision is trivial. From the remaining 463 outputs we drew 108 (all 8 that the parser classed as *bot*, plus 100 at random). The sample is stratified, so the agreement below is not an agreement rate for all outputs. The outputs were read by the LLM assistant of §3.11, without seeing the parser's result, with the instruction to record the choice the model intended. The reading agreed with the parser on 102 of the 108; all 6 disagreements are outputs the parser classed as *bot* (scored 0). Across all outputs there are 8 *bot* outputs (0.003%), too few to create a difference in $q$. The 6 outputs are kept so that a human reading can replace this one.

### F.4 The pre-registration simulations of Experiment 2

In the ADEMP form (aims, data-generating mechanisms, estimands, methods and performance measures): *aim*, the operating characteristics of the whole decision table; *data generation*, unit values for model × unit × order produced as means of pairs with values in $\{+1, 0, -1\}$, with 22 shapes of the true $P$ and 12 noise types (three noise levels × common or independent noise across models × uniform draws shared or independent across the orders); *method*, the production decision code; *target*, the true shape of $P$; *performance measures*, the probability of each outcome and the size of each branch. There were 2,000 repetitions for each of the 1,056 cells (four values of $R$: 24, 72, 138 and 204). The largest number of false namings in a cell was 2 of 2,000 (Monte Carlo standard error 0.0007, one-sided 95% Clopper–Pearson upper bound 0.0031, no correction for the number of cells). False calibrated negatives were 0 of 2,000 in every cell (upper bound 0.0015). With all models given equal $P$, outcome (2) was reached at $R$ = 204 with probability 0.9955 to 1.000 across the noise types; in the boundary shape (one model at $+0.10$) the decision fell into outcome (3) with probability at least 0.9995. The injection model gave 0.84 (0.8375, Monte Carlo standard error 0.008) for outcome (2); because it makes the per-item $P$ equal across models, it may lean to the optimistic side. The simulations of Experiment 1 and of G are described in the registrations.

### F.5 $P$ and $T$ (post hoc description)

One reading is that $P$ only scales with $T$. For qwen3:4b, $T$ = 0.221 and $P$ = 0.192; for qwen3:8b, $T$ = 0.121 and $P$ = 0.255, so the two models are ordered oppositely by $T$ and by $P$. These are six points, and the ratio is unstable for the two models with $T$ near zero, so we do not claim to have rejected the proportional reading.

### F.6 Three scores of O_time

O_time has three scores per model: $C$ in the shuffled order of Experiment 1 (0.01 to 0.30 across the six models), and $C_{al}$, $C_{anti}$ and $T$ of Experiment 2. The two experiments use different replicates and seeds, and their named sets rest on different quantities (Experiment 1: the difference in $C$, five pairs; Experiment 2: the difference in $P$, 11 pairs), so we use neither to confirm the other.

### F.7 Pooling by item type (post hoc description)

Pooling the units by item type (the probe for v2 and v3, giving six types; the family and room for O_time, giving 12 types), the lower bound reaches $\Delta_{min}$ for none of the 28 pairs of Experiment 1. Even if every type had the same difference, equal to the observed mean, the bound would be −1.60 to −1.51 for v2, −1.59 to −1.48 for v3 and −1.08 to −1.03 for O_time, and reaching $\Delta_{min}$ would take 36 to 360 types. The point estimates per type are positive in every type for 25 of the 28 pairs; the exceptions are qwen3:4b − qwen3:1.7b and qwen3:8b − qwen3:4b on v2 and gemma2:9b − llama3.1:8b on v3, none of which reaches step 3. In Experiment 2 the bound with no variance across types would be −0.96 to −0.82, reaching $\Delta_{min}$ would take 57 to 275 types, and the point estimates per type are positive in 10 to 12 of the 12 types.

### F.8 Scores of each model in Experiment 1

<!-- table: e1_models -->

| Model | v2 $C$ [interval] | v2 $q$ / $r$ | v3 $C$ [interval] | v3 $q$ / $r$ | O_time $C$ [interval] | O_time $q$ / $r$ |
|---|---|---|---|---|---|---|
| qwen3:1.7b | 0.342 [0.310, 0.375] | 0.848 / 0.702 | 0.102 [0.082, 0.125] | 0.808 / 0.563 | 0.009 [−0.009, 0.028] | 0.752 / 0.506 |
| qwen3:4b | 0.588 [0.544, 0.630] | 0.920 / 0.819 | 0.184 [0.151, 0.219] | 0.887 / 0.604 | 0.140 [0.109, 0.172] | 0.943 / 0.574 |
| qwen3:8b | 0.780 [0.743, 0.812] | 0.972 / 0.901 | 0.314 [0.275, 0.353] | 0.943 / 0.666 | 0.102 [0.075, 0.132] | 0.970 / 0.553 |
| qwen3:14b | 0.990 [0.978, 0.996] | 0.999 / 0.995 | 0.913 [0.894, 0.929] | 0.996 / 0.958 | 0.301 [0.262, 0.343] | 0.994 / 0.652 |
| llama3.1:8b | 0.977 [0.963, 0.986] | 0.993 / 0.992 | 0.439 [0.404, 0.472] | 0.795 / 0.776 | 0.061 [0.030, 0.094] | 0.870 / 0.535 |
| gemma2:9b | 0.881 [0.853, 0.906] | 0.983 / 0.948 | 0.675 [0.643, 0.705] | 0.971 / 0.847 | 0.132 [0.103, 0.164] | 0.970 / 0.568 |

*Table F1.* Score $C$ of each model with its simultaneous two-sided interval, and $q$ and $r$. The intervals are simultaneous over the 24 series of the registration (six models and four tasks, counting G), with each side at level α/48. They are descriptions and are not used in the decision.

### F.9 The named pairs of Experiment 1

<!-- table: e1_named -->

| Task | Pair $a - b$ | $\Delta$ | Lower bound | Contribution of $q$ | Contribution of $r$ | Worst-case condition | Policy pair | Lower bound over replicate means |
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

*Table F2.* The 28 named pairs of Experiment 1. 1.7b, 4b, 8b and 14b are the qwen3 sizes; llama is llama3.1:8b and gemma is gemma2:9b. The contributions of $q$ and $r$ are post hoc descriptions. The last column is the lower bound when the units of a replicate are pooled: a pre-registered secondary description for v2 and v3 and a post hoc description for O_time.

### F.10 The two orders of Experiment 2 separately (description)

The raw differences in $q$ and $r$ by order are pre-registered secondary descriptions and their contributions post hoc; none was tested. In the aligned order the $r$ difference of every named pair is positive (+0.149 to +0.371). In the anti-aligned order it is negative for 10 of the 11 pairs (−0.002 to −0.129); the remaining pair, qwen3:14b − qwen3:8b, has +0.004. In both orders the $C$ differences come from the contribution of $r$ (aligned +0.283 to +0.651, with $q$ contributing +0.002 to +0.084; anti-aligned −0.245 to +0.008, with $q$ contributing −0.011 to +0.006).

The $C_{anti}$ difference is negative for nine of the 11 named pairs, which follows almost entirely from how the pairs were named: it equals the $T$ difference minus the $P$ difference.

*Signs and ranks of all pairs (pre-registered secondary description).* Outside the named pairs, gemma2:9b − qwen3:8b changes sign: −0.036 in $C_{al}$ and +0.018 in $T$. It is the only one of the 15 model pairs whose sign differs between $C_{al}$ and $T$. We do not make changes of rank a conclusion.

### F.11 Further results of the standard analysis (post hoc description)

Accuracy and $C$ can order a pair differently, since twice the accuracy difference equals the $C$ difference plus the $q$ difference. On v3, qwen3:8b − llama3.1:8b has an accuracy difference of +0.011 and a $C$ difference of −0.125 ($q$ difference +0.148); the anchor does not report it, and $C$ with the same clustered test reports it in the other direction.

Suppose O_time had been measured in one order only and analysed with the anchor of §4.5, here with Holm over the 15 pairs of each quantity. By $C$, the anchor reports all 15 pairs in the aligned order and 13 in the anti-aligned order, and for 10 pairs it reports a difference in both orders but in opposite directions; for example qwen3:14b − llama3.1:8b (+0.682 aligned, −0.239 anti-aligned). By accuracy the corresponding counts are 14, 13 and six. The single-order scores are not protected by the pairing, so neither direction is evidence about the attribute, and these reversals are not a test of the effect of the order. Applied to the $P$ differences, the anchor reports 13 pairs, which contain all 11 named pairs and two more whose $P$ difference is below $\Delta_{min}$. A difference quoted from one order can thus change its direction in the other, which is the case for §5.5.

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
- [119] Kane, M. T. *Validating the Interpretations and Uses of Test Scores*. Journal of Educational Measurement, 50(1), 1–73, 2013. DOI:10.1111/jedm.12000.
- [120] Demšar, J. *Statistical Comparisons of Classifiers over Multiple Data Sets*. Journal of Machine Learning Research, 7, 1–30, 2006. https://jmlr.org/papers/v7/demsar06a.html.
