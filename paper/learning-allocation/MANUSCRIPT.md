---
title: 'From Sparse Activation to Learning Allocation'
subtitle: 'An Empirical Study of Resource-Constrained Modular Continual Learning'
author: 'Yuhao Li'
date: 'Technical report · Revised 6 December 2026'
lang: en-US
bibliography: sources/references.bib
link-citations: true
---

**Author and materials.** Yuhao Li. [Public profile](https://github.com/HowardLiYH) · [Project and evidence](https://HowardLiYH.github.io/learning-allocation/). This manuscript revises the presentation of the completed Stage 9B report. The experiments, statistical decisions and archived evidence are unchanged.

# Abstract {.unnumbered}

Sparse modular networks distribute predictions across selected experts, but their learning updates can use the available capacity very differently. We examine how prediction activation, parameter updates and retained capabilities relate in controlled synthetic studies and a CLEAR real-image recurrence adaptation. The comparisons separate fine segmentation, shared computation and learned routing, with explicit parameter, memory and computation budgets. On synthetic data, a learned top-2 router activated two of four experts per input while making 96.1% of experts eligible for a minibatch update under A-GEM. Fine segmentation produced a small prediction benefit against a routing-matched whole-expert control, but failed the joint prediction and retention criterion. Across 408 reporting trajectories and 17 configurations on CLEAR, fine segmentation improved over the routing-matched whole-expert control by only 0.043 and 0.056 percentage points under SGD and A-GEM, below the prospective two-point threshold and accompanied by retention failures. All 48 fine-grained reporting trajectories trained one module pair exclusively; the monolith and five external replay baselines predicted better in every reporting order. The synthetic and real-image observations concern different architectures and information processes, so they support distinct descriptions rather than one causal explanation. The study provides reproducible evidence for assessing modular continual learning through actual learning allocation and independently measured retention, including useful contributions, small conditional gains and failed overall criteria.

# Introduction

Sparse mixture-of-experts architectures make it possible to store many computations and select only a few for each input. Sparsely-Gated MoE established sparse conditional execution, while DeepSeekMoE developed fine expert segmentation and dedicated shared experts; Switch and Mixtral provide further routing and composition precedents [@shazeer2017; @dai2024; @fedus2022; @jiang2024]. Continual learning asks an additional question: how does the resulting training process acquire new functions while preserving capabilities that will be needed again?

Prediction sparsity leaves this learning process partly unspecified. A top-2 router can use different expert pairs for different examples, exposing most of its experts to a single minibatch update. Conversely, a model with many available paths can repeatedly train the same path. In either case, the architecture diagram describes possible computation, while the update trace records which parameters actually changed. Whether those changes improve or damage a recurring capability requires a separate evaluation.

We examine this distinction in a completed sequence of controlled synthetic studies and an independent-data CLEAR adaptation. The synthetic comparisons test fine segmentation against a whole-expert control with the same selector, mandatory sharing, and learned input-dependent routing. CLEAR tests the modular candidate against that selector-matched control, a monolith and external replay baselines on frozen image representations. Each study states its information, memory and computation contract, and evaluates prediction together with capability-specific retention. Reporting protocols were fixed within stages; the research program adapted across stages.

The overarching research question is: **under what conditions do modular neural architectures translate available computational specialization into useful learning allocation and retained capabilities?** Three questions organize the investigation:

1. Does segmentation improve a complete system relative to a whole-expert control with the same selector?
2. Does shared or input-dependent computation yield useful contribution together with retention?
3. Do those benefits survive a distinct real-image problem and strong, resource-bounded replay baselines?

The evidence identifies tested settings where this translation is incomplete; it does not characterize all necessary or sufficient conditions.

Figure \ref{fig:overview} illustrates why prediction activation, learning eligibility and actual updates require separate measurements.

![Sparse prediction and learning allocation are distinct observations. Left: illustrative top-2 input routes can expose all four expert blocks within a minibatch; the measured A-GEM eligibility was 96.07%. Right: CLEAR C committed updates to one pair throughout all 48 trajectories. Displayed modules 1–4 correspond to implementation blocks 0–3. The panels concern different studies and architectures, not a matched causal comparison. Neither exposure nor update counts alone establish retention.](figures/learning_allocation_overview.png){#fig:overview width=100%}

The findings combine useful computation with incomplete system-level benefits. Fine segmentation improved synthetic prediction under A-GEM, but missed the practical benefit threshold and retention requirements. Learned routing provided useful input-dependent contributions within its own model, while broad minibatch eligibility accompanied failure of its prospective comparisons. On CLEAR, the fine-grained candidate gained little over the selector-matched control, trained only one pair, and predicted worse than the monolith and all external baselines in every order. These observations concern different architectures and data processes; a common cause remains untested.

The contribution is an empirical account organized around seven measurable objects: stored capacity, activation, update eligibility, actual parameter change, competence, functional reuse and retention. Selective learning already appears in SEED and local module composition [@rypesc2024; @ostapenko2021]; our contribution is the evidence from these declared comparisons. The earlier GAUSE audit supplies the historical motivation and remains in the appendix. The following sections define the measurements, report the synthetic and CLEAR findings, and state their resource costs and limits.

# Targeted related work

**Sparse and modular computation.** Sparsely-Gated MoE established sparse conditional expert computation; Switch emphasizes simpler routing and utilization; Mixtral composes two selected experts. DeepSeekMoE specifically motivates fine expert segmentation and always-active shared experts [@shazeer2017; @fedus2022; @jiang2024; @dai2024]. We adapt these principles to small supervised continual learners. We do not reproduce their language models, training scale, learned routing systems or balancing objectives. The number of potential combinations is an architectural possibility, not evidence that those combinations acquire distinct skills.

**Selective learning is prior art.** SEED selectively trains one expert while using an ensemble and class-distribution models; local module composition learns relevance-based compositions and can expand its inventory [@rypesc2024; @ostapenko2021]. Our distinction between inference participation and learning allocation is therefore not an invention. These methods also show why fixed capacity, online packet access and stored statistics must be stated when comparing systems. Neither method was implemented as a direct baseline here, which limits comparison with the broader modular continual-learning literature.

**Protection and overlap.** GEM and A-GEM constrain replay gradients, with A-GEM using an aggregate reference [@lopez2017; @chaudhry2019]. NTK-overlap analysis already studies relations between task subspaces and forgetting [@doan2021]. MoE continual-learning theory establishes results under structured overparameterized linear tasks and specified router dynamics; those assumptions do not directly describe our nonlinear small experts or finite replay [@li2025]. Our probability, block-gradient and routing identities are explanatory bookkeeping, not new theoretical contributions.

**Applicable comparisons and nearby mechanisms.** DER++ combines current learning with replay of past logits and labels; ER-ACE uses asymmetric current/replay classification objectives [@buzzega2020; @caccia2022]. PVBF studies imbalanced parameter changes, and CP-MoE combines transient experts, routing bias and historical protection in a different model regime [@tao2025; @liu2026]. These works preclude generic novelty claims about selective protection or interference-aware routing. CLEAR supplies naturally time-varying imagery, but our delayed-recurrence schedule is an adaptation rather than its official evaluation protocol [@lin2021; @clear2022]. This is a targeted verification of relevant primary sources, not an exhaustive priority search.

# Mathematical definitions and framework

## Seven distinct objects

To distinguish what a model can compute from what it learns, record the state immediately before each round. Expert $m$ has parameters $\theta_m\in\mathbb R^{P_m}$, for $m=1,\ldots,M$; an optional router has parameters $\phi\in\mathbb R^{P_r}$; and $H_t$ stores evidence and selector state. Prediction uses the current input and public context before its target is revealed. After permitted feedback arrives, allocation determines which parameter blocks may be updated. The table separates this sequence into seven objects.

| Object | Definition or operational measurement | What it does not establish |
|:--|:--|:--|
| Stored capacity | $\sum_m P_m+P_r$ parameters, plus declared persistent state | Capacity actually trained or useful |
| Prediction activation | $a_m(x,t)=1$ if module $m$ is selected for that prediction | Update eligibility or positive contribution |
| Update eligibility | $u_m(t)=1$ if an update to block $m$ is permitted | A nonzero update |
| Actual change | $\Delta\theta_m=\theta_m^{t+1}-\theta_m^t$, with its norm and nonzero indicator | Benefit or harm to a capability |
| Acquired competence | Independently evaluated task risk after acquisition, relative to a declared reference | Semantic specialization |
| Functional reuse | A module contributes usefully to multiple complete functions under a stated diagnostic | Independent redundancy or causal transfer |
| Retained capability | Later independent risk on the same capability/version, alongside acquisition risk | Successful retrieval by every serving rule |

For capability $k$, fix an evaluation distribution $D_k$ and define served risk as $L_k(\theta,\phi,H)=\mathbb E_{D_k}[\ell(F(x),y)]$. This risk includes the serving selector. By contrast, $\min_{r\in\mathcal R}L_{k,r}$ evaluates the best complete path chosen with evaluator access to the capability. For dynamic input-dependent routing, that fixed-path minimum need not be a lower bound: choosing a different path for each input can achieve lower average loss than every single fixed path. Increasing the path inventory can also lower the minimum without improving causal serving. We therefore report serving performance and available-path performance separately.

A removal diagnostic holds the original selected route and coefficients fixed and suppresses one module. If loss rises beyond the study's threshold, that module made a useful contribution under that intervention. Contributions on several parents are evidence of reuse in this limited functional sense. They do not identify latent semantics, establish independent adequate predictors or show that a new task benefited causally from previous learning. CLEAR's unused modules especially rule out an account based on adaptively learning multiple training paths.

## Sparse examples can expose many blocks to a batch update

For learned top-$k$ routing, the eligible expert set in our G implementation is the union across the current minibatch $B_t=\{x_1,\ldots,x_n\}$:

$$u_m(t)=\mathbf 1\!\left[\sum_{i=1}^n a_m(x_i,t)>0\right].$$

The probability of eligibility is easiest to obtain by counting the opposite event: no example selects expert $m$. Condition on the current model, history and context, and write $p_m=\Pr(a_m(x_i,t)=1)$. If inputs are conditionally iid, the probability of avoiding the expert on all $n$ inputs is $(1-p_m)^n$. Taking its complement gives

$$\Pr(u_m=1)=1-\Pr(a_m(x_1)=\cdots=a_m(x_n)=0)=1-(1-p_m)^n.$$

Linearity then gives $\mathbb E[\sum_m u_m]=\sum_m\Pr(u_m=1)$, without requiring independence between experts. With a hypothetical balanced four-expert top-2 router, $p_m=1/2$ and $n=16$ yield $1-2^{-16}\approx0.999985$. This is an illustration, not a fit to our measured 96.1%. Context-dependent probabilities, correlated inputs and changing states prevent replacing actual counts by a pooled-probability formula. In C, eligibility instead follows one separately chosen learning path, so this union rule must not be imposed on C.

## Eligibility does not determine damage

Write the committed descent vector as $v=(u_1d_1,\ldots,u_Md_M,d_r)$ and the update as $\Theta^+=\Theta-\eta v$, where $\Theta=(\theta_1,\ldots,\theta_M,\phi)$ and $d_r$ is omitted when no router is trained. Holding serving state and hard route memberships fixed, assume differentiability, valid interchange of expectation and gradient, and a $K$-Lipschitz gradient along this update segment. The usual smooth expansion gives

$$L_k(\Theta-\eta v)-L_k(\Theta)
=-\eta\langle\nabla L_k(\Theta),v\rangle+R_k,
\qquad |R_k|\le\frac{K\eta^2}{2}\|v\|^2.$$

The first term measures alignment between the committed descent vector and the capability's distribution gradient. Its sign, together with the finite-step remainder, determines the local risk change. A-GEM instead requires nonnegative alignment with one sampled aggregate replay gradient. Individual conflicts can cancel in that aggregate. Capability-wise GEM imposes separate sampled-gradient constraints, but those gradients can differ from the distribution gradients and the finite-step remainder remains. These distinctions explain the meaning of the constraints without attributing a long-run outcome to one mechanism.

Hard membership adds a further distinction. Let $S_t(x)$ be the old selected set, and let $L_k(\Theta;S_t)$ force that set while recomputing selected softmax weights. With selector state fixed, adding and subtracting the new-parameter forced-set risk gives the exact identity

$$\begin{aligned}
L_k^{\rm dyn}(\Theta^+)-L_k^{\rm dyn}(\Theta)
={}&[L_k(\Theta^+;S_t)-L_k(\Theta;S_t)]\\
 &+[L_k^{\rm dyn}(\Theta^+)-L_k(\Theta^+;S_t)].
\end{aligned}$$

The first term changes parameters and selected probabilities on a fixed branch; the second captures the additional membership effect. For selected logits $z_i$, $\pi_i=e^{z_i}/\sum_{j\in S_t}e^{z_j}$ has derivative $\partial\pi_i/\partial z_j=\pi_i(\mathbf1[i=j]-\pi_j)$ on that branch. Hard top-$k$ membership itself is not differentiable. Projection on branch gradients cannot generally certify the second term. Changes in an EMA serving state are another dependency, not silently included in this parameter-only identity.

# Experimental methods

## Design and evidence hierarchy

The evidence has five roles: prospective within-stage tests, descriptive diagnostics, exploratory saved-artifact analyses, mathematical counterexamples and untested interpretations. We keep those roles separate throughout the results. Each stage fixed its reporting seeds and statistical decision family before fresh reporting, although repository locks are not independent preregistration and the sequence of stages was adaptive. Inference averages initializations within each environment or order. Updates and correlated probe states do not become additional independent replicates, and results are not pooled into a cross-stage significance test.

The strongest appropriate controls vary with the question. Equal-total-memory controls address historical retention. Ordinary matching tests affinity/allocation modifications. F matches C's selector while retaining whole experts; E tests a strong nonempty assignment rule; A tests dense use of the parameter budget. H matches G's expert width, while external replay and linear ER test practical value beyond the modular family. Equal parameter count does not imply equal function class, active capacity, replay exposure or computation.

## Synthetic calibration and architecture contracts

The synthetic environment makes functional overlap explicit to the evaluator while hiding it from the learner. Each environment draws five random orthonormal directions in a seven-dimensional Gaussian input space and keeps those directions fixed across its samples. Unit-variance sinusoidal components $h_j$ define related targets: $A0=h_0$, $B=(h_0+0.5h_1)/\sqrt{1.25}$, $C=(h_0+0.5h_2)/\sqrt{1.25}$, $D=(h_3+h_4)/\sqrt2$, and $A1=(h_0+h_4)/\sqrt2$. Gaussian observation noise has standard deviation .1. Four public parent indicators and one version token augment the seven observed coordinates to twelve inputs; hidden directions and components are never exposed. The schedule is $A0,B,C,D,A1,B,A0,C,D,A1,A0,B$, with 100 updates per visit and sixteen training examples per update. Selectors score the first eight examples of a separate permitted quality channel. Evaluation retains A0 and A1 as distinct capabilities.

Each scalar module is $f_m(x)=v_m^\top\tanh(W_mx+b_m)$, with no output bias. A hidden unit uses fourteen parameters. The architecture table states forward functions; allocation and replay are separately specified. Architecture IDs and task-parent names are separate labels.

| ID | Synthetic expert widths | Complete prediction | Selector / role |
|:--|:--|:--|:--|
| A | 32 | $f_0/\sqrt2$ | Monolith |
| B | 16,16 | $f_i$ | Balanced global matching |
| E | 16,16 | $f_i$ | Nonempty global matching |
| F | 16,16 | $f_i$ | Common local EMA selector |
| C | 8,8,8,8 | $f_i+f_j$, six pairs | Same local selector as F |
| D | 8,8,8,8 | $f_0+f_j$, three pairs | Mandatory shared module 0 |
| H | 7,7,7,7 | $f_i+f_j$, six pairs | Same expert width as G |
| G | 7,7,7,7 | $2\sum_{i\in S(x)}\pi_i(x)f_i(x)$ | Learned linear top-2 gate |

A-F store 448 parameters. H stores 392; G adds 52 router parameters, totaling 444. Common expert initialization couples comparisons, with the specified gains/scales; this does not promise bitwise-identical modular training. C/D/F choose learning paths from current permitted quality EMA plus a .1 switching cost, with EMA rate .2. They preserve a forced first-100-update path; G routes and learns immediately. Gradients flow through complete paths and, for G, selected softmax weights. Only eligible experts and the permitted router block can change. Updates use learning rate .03, norm-10 clipping and one joint commit. No auxiliary balancing loss is added.

Historical complete routes are finalized at observed visit changes using the final-50 learning-route majority, with recency resolving ties. A-GEM replays current functions on historical routes, restricted to eligible parameter blocks; all historical partner modules still contribute to the forward function. G instead re-evaluates its historical current dynamic function, including router gradients, and records per-example past routes for comparison. Its shared router broadens replay eligibility. Equal row limits therefore do not match realized replay exposure.

The architecture experiment has six architectures times two rules times twelve fresh environments times two initializations (288 trajectories; Stage 7A). The learned-routing experiment has eight times two times twelve times two (384; Stage 7B). Primary MSE excludes the first 100 updates. Their Holm families contain eighteen and eight tests respectively. Prediction-led success requires at least 10% mean relative improvement, favorable uncertainty, Holm p<.05, at least eight improving environments and every retained-capability guard. Each guard allows candidate harm at most $\max(.01,.10L_{\rm reference})$. The architecture study also retains its prospective D/E retention-led alternative; favorable selected endpoints do not replace either full criterion.

# Synthetic findings: sparse prediction and broad learning exposure

## Fine segmentation and mandatory sharing

| Study / comparison | Relative change | Ordinary 95% interval | Holm p |
|:--|--:|:--|--:|
| Architecture: C/F sgd | -4.15% | [-6.94%, -1.36%] | 0.08194 |
| Architecture: C/F agem | -3.49% | [-5.05%, -1.92%] | 0.006574 |
| Architecture: D/C agem | +5.58% | [+2.44%, +8.71%] | 0.02892 |
| Learned routing: G/H sgd | +3.34% | [-0.48%, +7.17%] | 0.4032 |
| Learned routing: G/H agem | +3.99% | [+0.45%, +7.53%] | 0.2134 |
| Learned routing: G/C agem | +3.96% | [+0.24%, +7.69%] | 0.2337 |

Table: Selected prospectively tested synthetic prediction effects. Differences are relative MSE changes, not percentage-point classification changes. Intervals are ordinary paired 95%; all failed the joint criterion. Complete test families remain in the immutable evidence archive.

Fine segmentation improved prediction relative to the selector-matched whole-expert control, but did not satisfy the joint success criterion. Under A-GEM, C's 3.49% gain over F survived Holm correction; it remained below the required 10%, and retention guards failed in ten of twelve environments. Larger gains over balanced B combine architectural and allocation changes, so they cannot identify segmentation alone. C's prediction contrasts with nonempty E did not survive the full Holm family.

The shared block contributed usefully without producing overall superiority. D met the fixed multi-parent removal criterion in all 24 A-GEM trajectories, yet its prediction disadvantage against C survived correction. Because D/C changes both mandatory sharing and route count (three versus six), the contrast cannot isolate the causal effect of sharing. D also improved one prospective available-A1 endpoint against E by 20.74% (Holm p=.0269), while failing the complete served-retention, prediction-noninferiority and guard criterion. A useful shared component and a superior complete system are separate empirical conclusions.

## Learned routing: within-model opportunity without overall benefit

Learned routing failed its prospective overall comparisons. All eight G-versus-H/C/E/F mean prediction effects favored the references, and every comparison violated retention guards in all twelve environments. None of those prediction contrasts survived Holm correction, so the result is failure of the joint criterion rather than adjusted significant inferiority on every prediction endpoint. G/H matches expert width, but compares complete routing/allocation packages with different router parameters, cold starts and replay exposure.

Figure \ref{fig:allocation} contrasts the two studies descriptively. Within-model diagnostics nevertheless found useful input-dependent computation. G's dynamic served loss was lower than its own best weighted fixed pair in 103/120 final A-GEM capability states (85.8%). The states are correlated observations from 24 trajectories. Mean per-expert minibatch eligibility was 95.17% with SGD and 96.07% with A-GEM, although only two of four experts were active per input. Fixed zero-opportunity and below-5%-example diagnostics found no global starvation. These observations measure useful contribution and exposure; neither identifies semantic specialization or quantifies damage from interference.

![Two distinct allocation observations. Left: G's per-input expert activation and mean per-expert minibatch eligibility on synthetic data. Right: actual changed-block fractions in CLEAR C/F, under both update rules. Different architectures and distributions; no matched causal contrast or pooled inference.](figures/allocation_observations.png){#fig:allocation width=95%}

# Independent validation: available capacity and unused learning paths

## Data, feature reproducibility and protocol

The independent-data test uses the 2022 CLEAR-10 release, retaining all eleven classes including BACKGROUND and excluding bucket 0. It is a minimally deduplicated recurrence adaptation, not official leaderboard evaluation. One train/test content duplicate and sixteen within-training duplicates are excluded, leaving 32,983 eligible released training vectors and all 5,500 primary test images. Development uses 1,056 fitting and 264 evaluation images; reporting uses the remaining 31,663 training images. Frozen halves and the twenty-episode schedule are specified in the appendix. Source-photographer overlap remains disclosed.

Missing released test features were a data-availability problem, not an algorithmic result. The initial modern extraction failed per-image parity for five of 32 development images. One bounded diagnosis identified a historically documented crop-rounding difference. The fixed recipe passed all original 32 and 64 additional prospectively selected development images, each at relative L2 tolerance $10^{-4}$ and maximum coordinate tolerance $5\times10^{-4}$. The 64 IDs were fixed before diagnosis and their discrepancies read only after recipe freeze. Released training vectors remained unchanged; 5,500 test vectors were generated locally with the released frozen bucket-0 MoCo encoder in CPU evaluation mode. No test labels or learner outcomes selected preprocessing. The original failed gate remains preserved. This validates the remedy on 96 images, not the publisher's entire historical environment.

The heads receive 2,048 normalized frozen coordinates plus ten public context coordinates. A/B/C/E/F/H each use SGD and A-GEM; ER, DER++, ER-ACE, PVBF-D and linear ER complete seventeen configurations. Each reporting run consumes 31,663 images once in 1,993 packets of at most sixteen examples. Twelve fixed-data order randomizations and two paired initializations yield 408 runs. A three-rate grid {.01,.03,.1} with four development repetitions per arm gives 204 development runs. Core arms use one shared selected rate .03; ER uses .1, other external arms .03. All seventeen full ten-context preflights used development data only.

The first 32 packets train every arm but are excluded from primary prediction scoring. Prediction precedes current feedback; CLEAR updates route EMA from the same subsequently revealed packet. Core allocation uses the inherited .2 EMA and .1 switching cost. The independent test therefore preserves architectural principles without claiming an identical information process to the synthetic study's separate quality channel. All arms have one joint update, a 120-record reservoir allowance and at most sixteen replay accesses. No model was dropped to meet the resource gate.

Baseline adaptations are explicit. DER++ uses current CE plus .1 replay logit MSE and .5 replay CE with independent 8+8 draws. ER uses equal current/replay mean-CE weights when memory is nonempty. ER-ACE masks the current loss to present classes, retains full-class replay/inference, and follows the paper's set definition rather than the author's numeric-suffix mask. PVBF-D is the no-D-CWR ablation with historical parameter-correlation scaling and public episode boundaries; undefined normalization fails closed, and none occurred. These are verified bounded adapters, not replications of the papers' original image-network experiments.

## Primary results in the main text

For each order and initialization, primary error averages equally over class, first/return half and bucket. Initialization-averaged order differences use twelve paired units, ordinary 95% t intervals, one sixteen-test Holm family and conservative simultaneous intervals. These quantify order-randomization uncertainty **conditional on this dataset and two initialization draws**, not uncertainty across independent datasets. Success requires at least a two-percentage-point mean reduction, ordinary upper interval below zero, Holm p<.05, at least eight improving orders and all 240 guards per contrast. Guards permit at most two points of retained-error harm at each of twenty endpoints in every order.

| Configuration | Primary error (%) | Mean retention endpoint error (%) |
|:--|--:|--:|
| A sgd | 11.398 | 14.332 |
| A agem | 11.319 | 14.358 |
| B sgd | 14.101 | 17.613 |
| B agem | 13.994 | 17.394 |
| C sgd | 12.605 | 16.212 |
| C agem | 12.494 | 15.860 |
| E sgd | 13.270 | 16.730 |
| E agem | 13.131 | 16.514 |
| F sgd | 12.648 | 16.194 |
| F agem | 12.550 | 15.846 |
| H sgd | 13.054 | 16.233 |
| H agem | 12.910 | 16.150 |
| ER | 11.619 | 15.456 |
| DER++ | 10.965 | 13.806 |
| ER-ACE | 11.253 | 13.997 |
| PVBF-D | 11.204 | 13.719 |
| linear-ER | 10.907 | 14.839 |

Table: All seventeen CLEAR configurations. Primary prequential error and the descriptive mean of twenty retention endpoints are percentages; the latter cannot replace individual guards. Rankings among external baselines are descriptive.

| C rule / reference | Difference (points) | Ordinary 95% interval | Holm p | Failed guards |
|:--|--:|:--|--:|--:|
| sgd / F | -0.043 | [-0.075, -0.011] | 0.0129 | 4/240 |
| sgd / E | -0.665 | [-0.778, -0.552] | 2.12e-07 | 13/240 |
| sgd / A | +1.207 | [+1.163, +1.251] | 5.2e-14 | 103/240 |
| sgd / ER | +0.986 | [+0.909, +1.063] | 7.57e-11 | 49/240 |
| sgd / DER++ | +1.640 | [+1.573, +1.707] | 1.61e-13 | 156/240 |
| sgd / ER-ACE | +1.352 | [+1.281, +1.422] | 1.48e-12 | 126/240 |
| sgd / PVBF-D | +1.401 | [+1.331, +1.470] | 1.01e-12 | 142/240 |
| sgd / linear-ER | +1.697 | [+1.624, +1.771] | 2.79e-13 | 108/240 |
| agem / F | -0.056 | [-0.083, -0.030] | 0.00142 | 5/240 |
| agem / E | -0.638 | [-0.748, -0.527] | 2.12e-07 | 4/240 |
| agem / A | +1.175 | [+1.117, +1.234] | 1.02e-12 | 70/240 |
| agem / ER | +0.875 | [+0.798, +0.951] | 2.26e-10 | 24/240 |
| agem / DER++ | +1.529 | [+1.459, +1.599] | 4.81e-13 | 116/240 |
| agem / ER-ACE | +1.241 | [+1.160, +1.321] | 1.2e-11 | 90/240 |
| agem / PVBF-D | +1.290 | [+1.218, +1.361] | 2.35e-12 | 116/240 |
| agem / linear-ER | +1.586 | [+1.512, +1.661] | 6.18e-13 | 82/240 |

Table: Every prospective CLEAR prediction contrast. Negative point differences favor C. Intervals are ordinary 95%; Holm adjustment covers all sixteen tests. Each contrast has 240 retention guards. No comparison passes the practical prediction requirement or full criterion.

Figure \ref{fig:clear} shows the complete prediction contrast family. CLEAR detected small comparative differences while rejecting the practical and retention requirements. All sixteen mean prediction contrasts survived Holm correction: four favored C and twelve favored its references. The C/F gains of .043 and .056 points failed four and five retention guards under SGD and A-GEM. C/E gained .665/.638 points but failed thirteen/four guards. Against A and every external baseline, C had higher prediction error in all twelve orders under both rules. Linear ER, with fewer parameters, had the lowest descriptive primary error. Thus detectable C/F and C/E differences coexist with an unfavorable comparison against simpler alternatives.

![All sixteen CLEAR prediction differences and ordinary intervals. The prospective benefit threshold is -2 percentage points. This figure reproduces the frozen CLEAR result without changing its endpoints or test family.](figures/clear_prediction_effects.png){#fig:clear width=94%}

## Exclusive training through one path

The CLEAR training trace shows unused learning paths directly. Across all 48 C trajectories, every update trained modules 0 and 1; modules 2 and 3 received zero actual parameter updates under both SGD and A-GEM. F likewise trained only its first whole expert. Both learned computations therefore had active width sixteen despite larger stored budgets. Other forward paths remained available and were occasionally served, but this does not demonstrate that they acquired distinct capabilities through adaptive training. CLEAR C provides no evidence of adaptively learned multi-path compositional reuse.

A post-hoc decomposition of existing traces associates most of the small C/F difference with first-observation serving packets. Their weighted contributions are -.04977 points (SGD) and -.05128 (A-GEM); all other packets contribute +.00693 and -.00496 respectively. These sum to the primary differences. They are not errors averaged only within the small first-packet subgroup, and are not new primary tests. Coupled initial functions do not imply identical floating-point training histories; final parameters differ. No analysis has causally isolated the cold-start policy, EMA, switching penalty, tie rule or lack of exploration as the reason for the exclusive training path.

Secondary analyses preserve acquisition, pre-return, recovery and final losses alongside all 3,840 guards. The source-represented/absent groups contain 3,602/1,898 images; the source-absent bucket-10 hockey cell is empty, so its eleven-class macro and corresponding aggregate remain undefined. Within-cell deduplication leaves 5,498 evaluation images but does not remove one cross-bucket duplicate from both cells. These groups do not establish photographer-disjoint generalization or rescue a failed primary criterion.

# Negative findings and alternative explanations

Actual learning allocation is observable, but its causal explanation remains open. Broad synthetic G eligibility could accompany interference, positive transfer or negligible parameter changes. CLEAR C's unchanged modules establish that additional training paths were unused, but do not show that exploring those paths would improve held-out performance. The architectures and distributions differ, so the two observations cannot estimate a common dose-response relationship between update exposure and retention.

Several explanations remain compatible with CLEAR's trace: forced initial acquisition may produce persistent quality differences; the EMA and switching cost may favor incumbency; deterministic ties and lack of exploration may affect access to untrained routes; frozen features and the chosen stream may simply reward a compact shared predictor. These are hypotheses, not experimentally separated causes. Favorable linear-ER performance is consistent with effective pretrained features but does not measure linear separability or identify representation quality as the cause of C's deficit.

The joint criteria distinguish a qualified overall benefit from a selected favorable endpoint. Failing a demanding conjunction does not imply equivalence or harm on every outcome; passing one endpoint does not replace the conjunction. Useful shared contributions, stronger sampled constraints and within-model routing benefits remain findings even though no overall architecture criterion passed. The completed study retains those results without adding post-result training, router repairs, balancing losses, protection variants or benchmarks.

# Resource accounting

Synthetic A-F store 448 float64 parameters (3,584 bytes); G stores 444 (3,552 bytes) and H 392 (3,136 bytes). Each synthetic evidence/manager contract is 14,336 bytes, with no optimizer-momentum state. Explicit-array scratch limits are distinct from total process RSS. The learned-router G/A-GEM costs about 2.01 times H's complete trajectory CPU, or about 1.58 times prediction-plus-learning time. Diagnostics account for a substantial part of complete runtime. These are implementation-specific CPU observations, not deployment-throughput comparisons.

CLEAR full nonlinear heads store 66,240 float32 parameters; H stores 57,960 and linear ER 22,649. The reservoir reserves 990,720 bytes. Maximum measured complete manager use is 1,525,555 bytes against 2 MiB; maximum reporting scratch is 2,518,160 against 8 MiB. The maximum monitored process-family RSS across recorded scientific commands is 1,486,045,184 bytes, below 2 GiB. Native workspaces and external dataset storage are distinguished from learner numerical state.

The approved cumulative CLEAR ceiling is 28,800 CPU seconds, including prior stopped attempts. The passed conservative projection was 17,364.02, preserving the 3,600-second analysis reserve. Reporting charged 4,743.60; final cumulative accounting, including bulk publication and routine allowances, is 7,207.26. C/F complete CPU is 9.70/8.67 seconds with SGD and 15.64/15.05 with A-GEM. All-module EMA scoring, replay, diagnostics and serialization remain charged; sparse serving does not imply reduced total learning computation. The frozen encoder has 23,508,032 parameters, with inherited pretraining cost unavailable rather than zero. Feature extraction is charged separately. This is a head-learning resource study, not an end-to-end low-cost claim.

# Limitations and scope

The synthetic studies use one adaptively developed nonlinear calibration family with public parent/version tokens and a fixed schedule. CLEAR supplies independent real-image data, but its recurrence adaptation has public bucket contexts, frozen pretrained representations, source overlap and only one fixed dataset. Its order-level uncertainty does not measure population generalization across datasets. Two initialization draws are not a comprehensive initialization study.

Architecture comparisons control selected axes, not all axes. D/C changes route count and mandatory sharing. G/H changes router parameters, cold start and replay exposure. C/F matches the selector but changes overlapping function families and scoring work. Dense A activates greater capacity per input at equal stored parameters. External baselines have disclosed adaptations and limited development grids; SEED, LMC and recent CL-MoE systems were not directly reproduced. No universal method ranking follows.

The sequence was adaptive across stages, even though reporting protocols were frozen within stages. Saved-state diagnostics share data and trajectories with their source studies. Removal and oracle analyses are operational probes, not semantic or causal certification. Mathematical counterexamples reject particular universal claims, while elementary identities explain measurements without establishing a new theorem. Historical real-data headlines are provenance, not independent validations of the later methods. Original M1-M6 work ended before every proposed mechanism was comprehensively investigated.

# Conclusion

The completed comparisons show why modular continual learning must be evaluated through its updates and retained functions as well as its forward architecture. Synthetic experiments found useful shared contributions and a small segmentation benefit, but neither the modular architectures nor learned routing passed their full prospective criteria. Learned top-2 routing exposed most experts to minibatch updates. In the separate CLEAR adaptation, the fine-grained candidate trained one pair exclusively, gained little over the selector-matched control, and predicted worse than the monolith and external replay baselines in every order.

These findings establish bounded empirical outcomes, not a common causal failure mechanism or a universal ranking of modular methods. The contribution is the reproducible separation of capacity, activation, learning allocation and retained capability under explicit resources. The experimental program is complete; the report supports neither a validated superior algorithm nor a new theoretical or priority claim.

# Reproducibility appendix

## Evidence snapshot, claim audit and prior studies

All experimental claims refer to repository snapshot **`c030fd1febe69e87e31d3a85cf92a84981189884`**, which contains the completed source locks, raw results, statistical analyses and resource ledgers. The separate Stage 9B preparation package adds this manuscript, figures, source verification and a claim-to-evidence matrix without changing those files. The companion claim matrix and editorial traceability document retain the original E01-E22 and L01-L16 tags, with exact sources, uncertainty, resources and limitations. Audit identifiers are omitted from the narrative text. A separate critical assessment is a fresh adversarial document review, not external peer review or an independent experimental replication.

The archive retains historical audits, reconciliation, linear and neural pilots, quality-gated and interference-aware allocation, responsibility/competence work, selective protection, modular architectures, learned routing and CLEAR intake/validation. Main-text selection follows the research questions and strongest controls. It does not erase unreported studies or combine their runs into a larger inferential sample. Source implementations remain historical evidence even where their claims were rejected.

## Historical mechanism studies

A random-winner null reached mean Specialization Index .663, close to the historical .650 headline, without scores or task information. In the audited slot-memory setting, the six-slot monolith's post-reactivation error was .253 versus .283 for the six-slot population. These descriptive historical controls invalidate those particular specialization/allocation interpretations; they do not establish that all neural population effects are memory effects. A quality gate repaired a specific exclusion pathology and gain-minus-damage allocation improved gain-only allocation, but neither established reliable overall superiority over ordinary matching. Even the final privileged one-step diagnostic retained prediction disadvantages of 8.43% and 11.77% versus matching, with ordinary paired intervals [1.58%,15.28%] and [2.10%,21.43%].

Flexible allocation and stronger sampled protection also had mixed consequences. Removing balanced ownership improved prediction on the reusable calibration family but failed retention guards; that benefit was not reliable on the separate original balanced synthetic setting. Capability-wise GEM then reduced sampled conflicts, yet the focused repair criterion failed: nonempty GEM versus A-GEM changed served A1 risk by -0.62% (95% interval [-3.81%,2.58%], Holm p=1), while prediction was 1.33% worse ([.86%,1.80%]). The approved 5% prediction-noninferiority component passed, but three of twelve environments violated retention guards. Sampled compatibility and retained independent competence are different outcomes.

## Exact CLEAR aggregation and stopping rules

Let $o$ index twelve orders, $j\in\{1,2\}$ initializations, $b\in\{1,\ldots,10\}$ buckets, $h\in\{a,b\}$ recurrence halves and $c\in\{0,\ldots,10\}$ classes. For the nonempty post-prefix index cell $I_{obhc}$,

$$P_{oj}=\frac1{10}\sum_b\frac12\sum_h\frac1{11}\sum_c
\frac1{|I_{obhc}|}\sum_{i\in I_{obhc}}\mathbf1[\hat y_i\ne y_i].$$

Differences are $d_o=100(\frac12\sum_jP^C_{oj}-\frac12\sum_jP^{r}_{oj})$ in percentage points, with a paired t test on twelve $d_o$ values. Retained error averages eleven class errors on each bucket's fifty test images per class. For each of twenty before-return/final endpoints and twelve orders, $100(\overline R^C-\overline R^r)\le2$ is required. Thus sixteen contrasts produce 3,840 guards. With two initialization draws, the boundary equals 22 additional misclassifications summed over them and is checked using integers. No alternative retention-led criterion was introduced for CLEAR.

The frozen schedule is `1a 2a 3a 4a 1b 5a 2b 6a 3b 7a 4b 8a 5b 9a 6b 10a 7b 8b 9b 10b`. Reporting order seeds are 811001-811012 and initialization seeds 819001/819002; development uses 801001/801002 and 809001/809002. Representation, split manifests, selected learning rates and analysis were fixed before fresh reporting. Passing intake was published at `36e2d87`; verified pre-reporting implementation at `ca96197`; complete scientific results at `46f0455`; final accounting at `c030fd1`.

## Source locks, numerical checks and reproduction commands

The package reproduction guide links each stage's exact source/dependency locks and entry points. Synthetic parity tests check the preserved baselines, complete-path/router gradients, selected probabilities, top-$k$ discontinuities, inactive blocks, historical replay, evaluator purity and checkpoint continuation. CLEAR reconstruction checked all 408 trajectories, 813,144 updates, 81,600 evaluation states and 113,520,000 raw path decisions. Independent statistical reconstruction checked every test and guard. Verification success does not upgrade failed scientific decision criteria.

The frozen CLEAR numerical environment records Python 3.11.7, NumPy 1.26.4, SciPy 1.11.4, PyTorch 2.12.0, torchvision .27.0 and Pillow 10.2.0 on arm64 macOS. Raw images, encoder weights, feature arrays and replay-containing checkpoints stay outside Git. Hashes and acquisition/extraction instructions identify them; published prediction arrays are outputs, not image features. Respect the recorded CLEAR/image licenses when acquiring source data. No new training or extraction is needed to rebuild this manuscript. Reproduction of experiments requires a separate isolated copy and its own accounting; it must not overwrite the original evidence or reset its ledger.

## Review status

This draft is suitable for author review as a public reproducible technical report and a candidate empirical study or negative-results manuscript. Suitability for a workshop depends on its scope and current submission rules; no venue acceptance, novelty judgment or completed submission is implied. Remaining weaknesses and disclosure requirements are listed in the accompanying critical assessment. No additional experiment is automatically authorized by those criticisms.

# References {.unnumbered}

::: {#refs}
:::
