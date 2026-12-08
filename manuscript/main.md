# What a score gap licenses: paired controls for comparing small open models on context-record tasks

<!-- Draft. Sections are written in the order 3, 4, 5, 2, 1, 6, 7. Every number in this file is
checked against data/raw/ by analysis/scripts/check_numbers.py through manuscript/numbers.toml. -->

## Abstract

*To be written last.*

## 1 Introduction

*To be written.*

## 2 Related work

*To be written.*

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

*Independence.* Conditional on the fixed schedule, we treat the pre-fixed sequence of seeds as a sample of the decoding randomness. Under this idealisation the units are independent (Experiment 1 and Experiment 2 registrations, §D). The unit means differ across the items of the schedule. The validity of the interval does not assume a common mean: the betting rate is a mixture of twelve constants that do not depend on the data, and under the weak null that the mean of the unit means is at most $m$, the expectation of the product over independent units is at most one by the inequality of arithmetic and geometric means. The interval also does not depend on the order of the units. We do not claim that the setting matches condition (Q1) of Waudby-Smith and Ramdas (common conditional mean) as stated, and we make no inference about sampling from a fixed list (Q2).

*Correlation within replicates (post hoc description).* The design effect of the unit differences of the named pairs is 6.1–13.3 for v2, 1.9–4.9 for v3, 0.97–1.29 for O_time in Experiment 1, and 0.76–0.97 for $P$ in Experiment 2. For v2 the replicate (layout) means vary widely, so generalisation to a new layout is weakest there. For O_time, the drop in the lower bound when units are pooled into replicates comes from the smaller number of observations, not from within-replicate correlation.

### 3.6 Intervals and the test family

Each decision uses a one-sided lower bound on the mean of the paired unit differences, which lie in $[-2, 2]$. The bound is the *fixed-time* interval of a betting e-value (Waudby-Smith and Ramdas), with $R$ fixed in advance and the betting rate a mixture of twelve constants. The family is the set of ordered model pairs, and we apply Bonferroni at $\alpha/K$ with $\alpha$ = 0.05. In Experiment 1, $K = \sum_{\text{task}} M(M-1)$ = 120 (four tasks with $M(M-1)$ = 30 ordered pairs each, counted in advance including G). In Experiment 2, $K = M(M-1)$ = 30. The two experiments were registered separately and ask different questions (score differences, and the change of a difference with the order of the records), so we do not correct across them.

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

*To be written.*

## 5 Experiment 2: record order

*To be written.*

## 6 Limitations and what we do not claim

*To be written.*

## 7 Release and uses to avoid

*To be written.*

## References

*To be written.*
