# Learning Allocation — Ground-up tutorial

Yuhao Li · Michael (Kokoro am_michael) · 42:26 · 8 chapters · 1080p / 30 fps

An illustrated walkthrough of the completed study. Worked examples and schematic diagrams are explicitly distinguished from saved experimental evidence. No new experiments were run for this production.

Captions use measured sentence boundaries; balanced phrase chunks inside long sentences use proportional text timing rather than forced word alignment. The video includes burned captions and a selectable English subtitle track, with matching SRT and WebVTT files.

## Chapters

- 0:00 — [The question: what actually learns?](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-01.mp4)
- 2:51 — [Observable samples and hidden directions](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-02.mp4)
- 6:42 — [Why the components are independent and normalized](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-03.mp4)
- 11:49 — [Construct tasks and calculate a complete sample](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-04.mp4)
- 17:27 — [Build the experts and their complete predictions](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-05.mp4)
- 24:18 — [Follow one gradient and protect past learning](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-06.mp4)
- 31:25 — [Read the experiments without overstating them](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-07.mp4)
- 37:18 — [Independent real-image validation and the conclusion](https://github.com/HowardLiYH/learning-allocation/releases/download/full-tutorial-2026-12-06-v2/chapter-08.mp4)

## 1. The question: what actually learns?

Source: Manuscript §§1–2; Shazeer et al. 2017; Dai et al. 2024

### 0:00 — A prediction is only the beginning

Illustration • not a new experiment

$$
x\longrightarrow F_\theta(x)\longrightarrow\hat y
$$

Welcome to Learning Allocation, a ground-up tutorial of the completed study by Yuhao Li. Start with a neural network that stores four experts. An expert is a trainable function, not a person. A router chooses which functions participate in a prediction. Our question is what these architectural choices actually cause the system to learn and retain.

$$
\text{predict}\ \neq\ \text{learn}\ \neq\ \text{retain}
$$

We will construct the data, build the predictors, follow their gradients, and interpret the experiments. You need ordinary arithmetic and a willingness to pause at equations. We introduce vectors, probability and derivatives when they become useful. The results include useful contributions and negative findings; this is not a demonstration of a universally superior algorithm.

### 0:59 — A sequence changes the problem

Illustration • not a new experiment

$$
A_0\ \to B\ \to D\ \to A_1\ \to A_0
$$

In ordinary supervised learning, we train and test on one relationship. In continual learning, the relationship changes over time and earlier tasks return. Learning B can change parameters that were useful for A zero. A low error on the current task therefore does not tell us whether the earlier capability survives.

$$
\text{acquire}\ \to\ \text{adapt}\ \to\ \text{revisit}
$$

This shortened timeline illustrates the question, not the complete experimental schedule. We want a setting with known opportunities for reuse, a fixed resource budget, and separate measurements of acquisition and retention. That is why we construct a small artificial world before moving to independent real-image data.

### 1:49 — The ideas we adapt

Illustration • not a new experiment

$$
\text{sparse computation}\ +\ \text{modular composition}
$$

Sparsely-Gated Mixture of Experts motivates conditional computation. Mixtral combines selected experts. DeepSeekMoE motivates finer expert segmentation and a dedicated shared contribution. Switch Transformer emphasizes routing and utilization. We adapt these principles to small supervised continual learners; we do not reproduce their language models or their large-scale training.

$$
\text{prior architecture}\ \not\Rightarrow\ \text{retention guarantee}
$$

Selective learning also has prior art, including SEED and Local Module Composition. GEM and A-GEM contribute replay-gradient protection. These references explain the ingredients, not a claim that our combination is new or must work. The companion transcript links the literature and distinguishes implemented controls from related methods we did not reproduce.


## 2. Observable samples and hidden directions

Source: Generator: stage5a/environment.py; Manuscript §4.2

### 2:51 — What is a seven-dimensional input?

Illustration • not a new experiment

$$
z=(z_1,\ldots,z_7)^\top\in\mathbb R^7
$$

A vector is an ordered list of numbers. Here one observation contains seven numbers, called z one through z seven. The superscript T means we display this list as a column. These coordinates are observable features. They are not seven tasks, and they are not seven experts.

$$
z\sim\mathcal N(0,I_7)
$$

We sample the vector from a standard multivariate Gaussian. Each coordinate has mean zero and variance one, and the coordinates are independent. I seven is the seven by seven identity covariance matrix. Seven is a benchmark design choice. Five orthonormal directions require at least five dimensions; seven leaves an additional two-dimensional perpendicular subspace.

### 3:46 — A direction is a weighted combination

Illustration • not a new experiment

$$
a_j=q_j^\top z=\sum_{r=1}^{7}q_{jr}z_r
$$

A direction q j is another seven-number vector. Its dot product with z multiplies corresponding entries and adds the products. This creates one scalar projection. We are not selecting five of the original coordinates. Each new projection may combine all seven observed features. The geometric picture is a two-dimensional illustration of this operation.

$$
Q=[q_0\ \cdots\ q_4]\in\mathbb R^{7\times5},\quad a=Q^\top z\in\mathbb R^5
$$

Place five directions side by side in a matrix Q. Transposing Q gives five rows and seven columns, so multiplying it by a seven-entry input produces five projections. Matrix dimensions are a useful error check: five by seven, times seven by one, gives five by one. The learner never receives Q or these projections as privileged inputs.

### 4:45 — Random once, fixed within an environment

Illustration • not a new experiment

$$
Q\sim\text{random orthonormal construction};\quad Q\text{ then fixed}
$$

The implementation draws a seven by five Gaussian matrix and applies a reduced QR decomposition to produce orthonormal columns, with a deterministic sign convention. This happens once per environment seed. It does not happen for every sample. New observations and observation noise are drawn repeatedly while the hidden directions remain fixed.

$$
y=f_k(z)+\epsilon
$$

Randomly choosing a function once still leaves a stable input-output relationship to learn. Random observations explore that relationship. Noise makes individual targets imperfectly predictable. Different environment seeds create different hidden functions and separately trained learners. A fixed relationship makes statistical learning meaningful; it does not guarantee our finite network will learn it successfully.

### 5:46 — Orthonormal: unit length and perpendicular

Illustration • not a new experiment

$$
q_i^\top q_j=\begin{cases}1&i=j\\0&i\ne j\end{cases},\qquad Q^\top Q=I_5
$$

Orthonormal combines two conditions. Each direction has length one. Different directions have zero dot product, so they are perpendicular. For unit vectors in a plane, the dot product equals the cosine of their angle. The animation turns one direction from overlap toward a right angle. This controls correlations in our particular Gaussian construction.

$$
Q^\top Q=I_5\quad\text{but}\quad QQ^\top\ne I_7
$$

The two matrix products are different. Q transpose Q is five by five and equals the identity. Q Q transpose is seven by seven and projects onto the five-dimensional span. The two remaining perpendicular directions are irrelevant to the target. They are generally not two specific original feature coordinates.


## 3. Why the components are independent and normalized

Source: Generator equations; elementary Gaussian identities

### 6:42 — Derive projection covariance

Illustration • not a new experiment

$$
\mathbb E[a_i\mid Q]=q_i^\top\mathbb E[z]=0
$$

Hold the generated matrix Q fixed. The projection a i is q i transpose z. Its expectation is zero because z has zero mean and q i is fixed. We can therefore calculate covariance as the expected product of the two projections. This conditioning matters: we are explaining sampling inside one environment.

$$
\mathbb E[q_i^\top zz^\top q_j]=q_i^\top\mathbb E[zz^\top]q_j\quad\operatorname{Cov}(z)=\mathbb E[zz^\top]-\mu\mu^\top,\ \mu=0
$$

Expectation is linear, so fixed vectors move outside without changing their order. The matrix inside is the second moment of z. In general the covariance is this second moment minus the outer product of the mean. Since the mean is zero here, the second moment equals the covariance.

$$
\mathbb E[zz^\top]=I_7\quad\Rightarrow\quad\operatorname{Cov}(a_i,a_j\mid Q)=q_i^\top q_j
$$

Substitute the identity covariance. Distinct orthonormal directions give zero, and each individual projection has variance one. Linear transformations of a Gaussian vector are jointly Gaussian. For jointly Gaussian variables, zero covariance gives independence. Without that Gaussian assumption, uncorrelated projections need not be independent.

### 8:00 — From a projection to a nonlinear function

Illustration • not a new experiment

$$
a_j=q_j^\top z\quad\longrightarrow\quad\sin(1.5a_j)
$$

A linear combination of linear projections would still be a linear function of the input. We apply sine to create a controlled nonlinear target. Sine turns an input coordinate along a direction into an oscillating output. The factor one point five controls its frequency. Neither sine nor that frequency is a universal requirement.

$$
a_j=0.8\quad\Rightarrow\quad\sin(1.5a_j)=\sin(1.2)\approx0.9320
$$

Here is a numerical projection value, zero point eight. Multiplying by one point five gives one point two radians. Its sine is approximately zero point nine three two. The plot uses the projection as its horizontal coordinate, not one of the seven original features. We still need to scale the output to unit variance.

### 8:56 — Derive the sine variance

Illustration • not a new experiment

$$
Z\sim\mathcal N(0,1),\qquad\mathbb E[\sin(cZ)]=0
$$

Let capital Z be one standard Gaussian projection. Sine is odd and the Gaussian density is symmetric, so positive and negative contributions cancel. The sine output has mean zero. Its variance is therefore its expected square. We use the trigonometric identity that sine squared of u equals one minus cosine of two u, divided by two.

$$
\operatorname{Var}[\sin(cZ)]=\tfrac12\{1-\mathbb E[\cos(2cZ)]\}
$$

Taking expectations preserves that identity. The only missing piece is the Gaussian cosine expectation. We will derive it instead of inserting an unexplained exponential. This small detour explains exactly where the normalizing constant in the code comes from.

### 9:47 — Where the exponential comes from

Illustration • not a new experiment

$$
C(t)=\mathbb E[\cos(tZ)],\qquad C^\prime(t)=-\mathbb E[Z\sin(tZ)]
$$

Define C of t as the expected cosine of t times Z. Differentiating inside the integral is valid here because the Gaussian has a finite first absolute moment. The derivative of cosine is negative sine, with an additional factor Z from the chain rule.

$$
\varphi^\prime(z)=-z\varphi(z)\quad\mathbb E[Z\sin(tZ)]=-\int\sin(tz)\varphi^\prime(z)\,dz\quad=-[\sin(tz)\varphi(z)]_{-\infty}^{\infty}+t\int\cos(tz)\varphi(z)\,dz=tC(t)
$$

For the standard Gaussian density, differentiating its exponential gives phi prime equals negative z times phi. Substitute this into the integral for Z times sine and integrate by parts. The boundary term vanishes because the Gaussian density decays to zero. Differentiating sine with respect to z leaves t times cosine.

$$
C^\prime=-tC,\ C(0)=1\quad\frac{d}{dt}\big[e^{t^2/2}C(t)\big]=0\quad C(t)=e^{-t^2/2}
$$

We obtain the differential equation C prime equals negative t C, with C of zero equal to one. Multiplying by the integrating factor exponential of t squared over two makes the derivative zero. The initial condition fixes the constant at one, giving the Gaussian cosine identity.

### 10:58 — Unit variance, not unit amplitude

Illustration • not a new experiment

$$
\operatorname{Var}[\sin(1.5Z)]=\frac{1-e^{-4.5}}2
$$

In the variance expression, set c to one point five. The cosine argument uses two c, which is three. The identity gives exponential of negative three squared over two, or negative four point five. This produces the variance shown on screen.

$$
h_j(z)=\frac{\sin(1.5q_j^\top z)}{\sqrt{(1-e^{-4.5})/2}}
$$

Dividing by the square root of that variance gives a zero-mean, unit-variance component. Unit variance does not mean every output lies between negative one and one. Independent projections remain independent after separate deterministic sine transformations, conditional on the fixed environment. This controls the generating components, not the gradients of a learned network.


## 4. Construct tasks and calculate a complete sample

Source: Generator: stage5a/environment.py; task versions and public context

### 11:49 — Build related tasks deliberately

Illustration • not a new experiment

$$
A_0=h_0,\quad B=\frac{h_0+0.5h_1}{\sqrt{1.25}},\quad C=\frac{h_0+0.5h_2}{\sqrt{1.25}}
$$

A zero uses the first component alone. B combines that familiar component with half of a new one. C combines the same familiar component with a different new one. These relationships create opportunities for reuse. The colors denote ground-truth functions. They do not assert that a neural expert learns one particular component.

$$
D=\frac{h_3+h_4}{\sqrt2},\qquad A_1=\frac{h_0+h_4}{\sqrt2}
$$

D uses distinct components three and four. A one is a changed version of the A parent, combining component zero with component four. It connects structures encountered in different tasks. Returning to A zero asks whether its older version remains available. A zero and A one are distinct evaluation capabilities.

### 12:44 — Why divide by square roots?

Illustration • not a new experiment

$$
\operatorname{Var}(X+aY)=\operatorname{Var}(X)+a^2\operatorname{Var}(Y)+2a\operatorname{Cov}(X,Y)
$$

The variance of a weighted sum is not the sum of its weights. Start from this identity. Our components have unit variance and are independent, so their covariance is zero. With weights one and one half, the variance becomes one plus one quarter, equal to one point two five.

$$
\operatorname{Var}\!\left(\frac{h_0+0.5h_1}{\sqrt{1.25}}\right)=\frac{1+0.25}{1.25}=1
$$

Variance scales with the square of a multiplicative constant. Dividing by the square root of one point two five therefore restores unit variance. Two equally weighted independent components similarly require division by square root of two. This keeps signal scales comparable; it does not make the tasks equally easy to learn.

### 13:33 — A transparent numerical example

Illustration • not a new experiment

$$
q_0=\frac{(1,1,0,0,0,0,0)^\top}{\sqrt2},\quad q_1=\frac{(1,-1,0,0,0,0,0)^\top}{\sqrt2}
$$

For arithmetic we choose a simple valid orthonormal example, not a recorded random experimental draw. These two directions mix the first two coordinates. Complete the five directions with the third, fourth and fifth coordinate axes. Their norms are one and every distinct dot product is zero.

$$
z=(0.6,0.2,-0.4,0.3,0.5,-0.1,0.7)^\top
$$

Take this seven-entry observation. The first projection is zero point six plus zero point two, divided by square root of two. The second uses their difference instead. In this deliberately simple example the last two coordinates do not affect the targets. In the actual random rotated environments, that irrelevant subspace is generally not aligned with coordinate axes.

$$
a_0\approx0.565685,\quad a_1\approx0.282843
$$

The yellow point is the first two observed coordinates. Its perpendicular projections land on the two directions shown. We have computed the hidden projections from the observable input rather than assuming their values. Next apply the same nonlinear transformation used by the real generator. Keep the normalization constant identical, so the whole worked example is internally consistent.

### 14:59 — Finish the target, then hide its construction

Illustration • not a new experiment

$$
d=\sqrt{(1-e^{-4.5})/2}\approx0.703168
$$

The common denominator is approximately zero point seven zero three one six eight. Compute h zero as sine of one point five times zero point five six five six eight five, divided by d. Compute h one the same way from zero point two eight two eight four three. The resulting values will be displayed with calculator precision.

$$
h_0\approx1.067039,\quad h_1\approx0.585422,\quad f_B(z)\approx1.216198
$$

These rounded values produce the noiseless task B target by adding h zero and half of h one, then dividing by square root of one point two five. Values above one are allowed because normalization controlled variance, not amplitude. Add an illustrative noise realization of zero point zero three, giving approximately one point two four six one nine eight. The numerical verification supplies the unrounded calculation.

$$
x=(z^\top,0,1,0,0,0)^\top\in\mathbb R^{12},\quad y=f_B(z)+0.03
$$

The learner input contains the seven observed coordinates, four parent indicators, and one version token. B has indicator zero, one, zero, zero and version zero. A zero and A one instead use version negative one and positive one. The target is a scalar. Hidden directions and components stay behind the generator boundary.

### 16:27 — What is the learning objective?

Illustration • not a new experiment

$$
\hat y=F_\theta(x),\qquad\ell=(\hat y-y)^2
$$

The network receives x and predicts y. It is not trained to reconstruct z, which is already observed, or explicitly recover Q. Squared error penalizes the difference between prediction and target. Observation noise has standard deviation zero point one and variance zero point zero one; even the correct conditional mean cannot predict each noise realization.

$$
A_0,B,C,D,A_1,B,A_0,C,D,A_1,A_0,B
$$

The actual schedule contains these twelve visits, with one hundred updates per visit and sixteen training examples per update. The synthetic benchmark is deliberately tractable. Its purpose is to examine sequential learning under resource limits, not to demonstrate a uniquely difficult regression problem. Independent evaluation later asks whether the observations transfer beyond this construction.


## 5. Build the experts and their complete predictions

Source: Manuscript §4.2; architecture contracts, Stages 7A–7B

### 17:27 — Inside one expert

Illustration • not a new experiment

$$
W_m\in\mathbb R^{w\times12},\ b_m,v_m\in\mathbb R^w
$$

A width w expert first multiplies the twelve-entry input by a matrix W, then adds a bias vector b. Each hidden unit forms a different weighted sum. Tanh bends that sum into a nonlinear response, and the vector v combines the hidden responses into one scalar output.

$$
f_m(x)=v_m^\top\tanh(W_mx+b_m),\quad P_m=12w+w+w=14w
$$

There is no output bias in this synthetic architecture. Count twelve input weights, one hidden bias and one output weight per hidden unit. That is fourteen parameters per unit. Width thirty-two therefore stores four hundred forty-eight expert parameters. Counting parameters is one control, not a claim of identical computation.

### 18:18 — Whole networks or smaller compositions?

Illustration • not a new experiment

$$
A:f_0/\sqrt2;\quad F:f_i;\quad C:f_i+f_j
$$

A uses one width-thirty-two monolith with the prescribed output scaling. F selects one of two width-sixteen experts. C selects a pair from four width-eight experts and adds their outputs. All store four hundred forty-eight expert parameters. C has six possible pairs because four choose two equals six.

$$
D:f_0+f_j\ (j=1,2,3)
$$

D makes module zero mandatory and selects one of three routed modules. It also stores four width-eight modules, but has only three possible routes. Comparing D with C changes both mandatory sharing and route count. It cannot isolate the causal effect of sharing alone. Possible compositions are not automatically acquired skills.

### 19:11 — A matched selector matters

Illustration • not a new experiment

$$
E_{r,t}=0.8E_{r,t-1}+0.2\ell_{r,t}
$$

C, D and F use an exponential moving average of permitted quality evidence. This update retains eighty percent of the old score and adds twenty percent of the new loss. Lower is better. A switching cost of zero point one discourages changing learning paths. The first one hundred updates use a prescribed path.

$$
\text{predict}\ \to\ \text{feedback}\ \to\ \text{allocate}\ \to\ \text{update}
$$

The current prediction is fixed before its feedback. A later learning allocation need not equal the serving route. The synthetic study provides a separate quality packet, with eight examples scored by the architectural selectors. B uses balanced global matching; E relaxes that ownership constraint. F is the local-selector whole-expert control, so C versus F is more informative about segmentation than C versus B.

### 20:12 — Work through global matching

Illustration • not a new experiment

$$
L=\begin{pmatrix}0.1&0.2&0.3&0.9\\0.8&0.7&0.6&0.1\end{pmatrix}
$$

Consider two experts and four parent contexts, A, B, C and D. Rows are experts zero and one; columns are parents. Each entry is an illustrative current quality-loss estimate. Lower is better. Expert zero is better for the first three parents; expert one is better for D. These numbers are a teaching fixture, not saved experimental scores.

$$
o=(0,0,1,1),\quad \overline L(o)=(0.1+0.2+0.6+0.1)/4=0.25
$$

Balanced matching requires two parents per expert. There are six feasible assignments. The best assigns A and B to expert zero, and C and D to expert one. Add the four selected entries and divide by four: the average is zero point two five. C goes to its weaker expert because the global balance constraint must be respected.

$$
o^\prime=(0,0,0,1),\quad \overline L(o^\prime)=(0.1+0.2+0.3+0.1)/4=0.175
$$

Nonempty matching allows a three-to-one split, as long as neither expert owns zero parents. It has fourteen feasible assignments. Now C can join A and B on expert zero. The mean loss falls to zero point one seven five before switching cost. This is an allocation decision; it does not yet update any network parameters.

### 21:37 — Switching costs and a local selector

Illustration • not a new experiment

$$
J(o^\prime)=\tfrac14\sum_{r=1}^{4}L_{o^\prime_r,r}+0.1\,\tfrac14\sum_{r=1}^{4}\mathbf1[o^\prime_r\ne o_r]
$$

The implemented global objective adds a switching penalty to the mean loss. An indicator equals one when a parent changes owner and zero otherwise. The coefficient is zero point one, multiplied by the fraction of changed parents, not by an unnormalized count.

$$
J(0,0,0,1)=0.175+0.1(1/4)=0.200<0.250
$$

Relative to the old assignment zero, zero, one, one, only C changes owner. Its penalty is zero point zero two five. The total becomes zero point two, still below the old zero point two five. Thus the relaxed assignment wins this illustrative comparison even after paying for the switch.

$$
(0.50,0.35)\xrightarrow{\;0.8\,\mathrm{old}+0.2\,\mathrm{new}\;}(0.44,0.30)
$$

F uses a local selector instead of global ownership. Suppose two route scores were zero point five and zero point three five, and the newly observed quality losses are zero point two and zero point one. The exponential moving average keeps eighty percent of each old score and twenty percent of the new loss, producing zero point four four and zero point three zero.

$$
\text{incumbent route }0:\quad(0.44,\ 0.30+0.10)=(0.44,0.40)
$$

If route zero is the incumbent, route one pays the zero point one switching cost. Zero point four remains lower than zero point four four, so the next learning allocation chooses route one. Ties preserve the incumbent when applicable. The current prediction was already made before this feedback; a learning choice cannot retroactively change it.

### 23:18 — Learned top-two routing

Illustration • not a new experiment

$$
S(x)=\operatorname{Top2}(Ux+b),\quad\pi_i=\frac{e^{a_i}}{\sum_{j\in S(x)}e^{a_j}}
$$

G replaces the local quality selector with a trainable linear router. Four logits score the modules for each input. Top two chooses their membership. Within that chosen pair, softmax exponentiates and normalizes the logits into positive weights summing to one. Membership selection and weighting are different operations.

$$
F_G(x)=2\sum_{i\in S(x)}\pi_i f_i(x),\quad P_G=4(14\cdot7)+52=444
$$

G has four width-seven experts and fifty-two router parameters: four times twelve weights plus four biases. Its output has the protocol factor two, so equal selected weights recover a simple pair sum. H has the same expert widths and an EMA selector, storing three hundred ninety-two parameters. G versus H compares the complete packages, not an isolated change after identical training histories.


## 6. Follow one gradient and protect past learning

Source: Manuscript §3; GEM 2017; A-GEM 2019

### 24:18 — What does a gradient tell us?

Illustration • not a new experiment

$$
\ell=(\hat y-y)^2,\quad\frac{\partial\ell}{\partial\hat y}=2(\hat y-y)
$$

A derivative measures how a small change in one quantity changes another. If prediction is one point two and the target is one, squared error is zero point zero four, and its derivative with respect to prediction is zero point four. To reduce loss locally, move prediction in the opposite direction.

$$
\nabla_\theta\ell=2(\hat y-y)\nabla_\theta\hat y,\qquad\theta^+=\theta-\eta\nabla_\theta\ell
$$

The chain rule translates that output error into parameter derivatives. The gradient collects those derivatives into a vector. Gradient descent subtracts a small learning-rate multiple. This is a local direction, not a promise that any large step will improve every task. The geometric arrows are a two-dimensional illustration of a much larger parameter space.

### 25:12 — Differentiate the complete expert path

Illustration • not a new experiment

$$
a=Wx+b,\quad h=\tanh(a),\quad f=v^\top h
$$

Keep the intermediate quantities visible. The derivative with respect to output weights is h. The derivative with respect to a hidden preactivation multiplies its output weight by one minus tanh squared. This follows from the derivative of tanh. The input then enters the matrix gradient through an outer product.

$$
\frac{\partial f}{\partial v}=h,\quad\frac{\partial f}{\partial W}=[v\odot(1-h^2)]x^\top
$$

For a composed output f i plus f j, both selected functions contribute to the prediction error. Each receives the derivative of the same complete-path loss. Inactive expert blocks receive zero update. The implementation also clips the joint gradient norm at ten and uses one joint parameter commit; a diagram showing activation alone would miss those learning rules.

### 26:08 — The gate also receives gradients

Illustration • not a new experiment

$$
Z_S=\sum_{k\in S}e^{a_k},\ \pi_i=e^{a_i}/Z_S\quad\frac{\partial\pi_i}{\partial a_j}=\frac{\mathbf1[i=j]e^{a_i}Z_S-e^{a_i}e^{a_j}}{Z_S^2}=\pi_i(\mathbf1[i=j]-\pi_j)
$$

Hold the selected set fixed. Differentiating exponential divided by its selected sum uses the quotient rule. When i equals j, the numerator and denominator both change; otherwise only the denominator changes. Combining the cases yields this softmax derivative. The indicator is one if the indices match and zero otherwise.

$$
\frac{\partial F_G}{\partial a_j}=2\pi_j\!\left(f_j-\sum_i\pi_i f_i\right)
$$

Substitute the softmax derivative into the weighted prediction and collect the common pi j factor. A selected expert is compared with the selected weighted average. Multiply again by the loss derivative to train the router. Hard top-two membership itself is discontinuous and is not differentiated. Branch gradients are checked away from ties; route changes require separate interpretation.

### 27:09 — Why sparse predictions expose many experts

Illustration • not a new experiment

$$
U(B)=\bigcup_{x\in B}S(x)
$$

Return to the four experts. Input A selects zero and one. Input B selects two and three. Each prediction uses two experts, but the union across the batch contains all four. In G, that union determines expert update eligibility. This is a possible illustration, not an observed trace and not the learning rule of C.

$$
\Pr(m\in U)=1-(1-p_m)^n
$$

Condition on the current model and context. If the n inputs are conditionally independent and identically distributed, each misses expert m with probability one minus p m. All miss it with that probability raised to n. Taking the complement gives the formula. Independence between different experts is not required for this single-expert statement.

$$
p_m=\tfrac12,\ n=4:\quad1-(\tfrac12)^4=\tfrac{15}{16}=93.75\%
$$

With balanced selection probability one half, four independent inputs already give ninety-three point seven five percent eligibility for one expert. This is an idealized calculation, not a fit to the measured ninety-six point zero seven percent. Correlated inputs and unequal or changing route probabilities can change the result. Eligibility does not establish a nonzero update or damage.

### 28:36 — Replay checks a direction against the past

Illustration • not a new experiment

$$
L_{\rm old}(\theta-\eta g)-L_{\rm old}(\theta)\approx-\eta r^\top g
$$

Replay stores a small permitted sample of past experience. Let r be the gradient of its loss, and g the proposed current gradient. A first-order Taylor expansion says the old loss changes approximately by negative learning rate times r dot g. If that dot product is negative, descending along g may increase the sampled old loss.

$$
\tilde g=g-\frac{g^\top r}{r^\top r}r\quad\text{if }g^\top r<0
$$

A-GEM projects a conflicting current gradient onto the boundary perpendicular to the aggregate replay gradient. Subtracting the component along r makes the new dot product zero. When the dot product is nonnegative, keep g. A zero replay gradient has no direction to constrain. The method comes from A-GEM, not a new theorem of this study.

### 29:32 — Work the projection by hand

Illustration • not a new experiment

$$
g=(-1,2)^\top,\quad r=(1,0)^\top,\quad g^\top r=-1
$$

Take a two-parameter example. The current gradient is negative one, two, and the replay gradient is one, zero. Their dot product is negative one. Substituting into the projection adds one, zero to the current gradient, leaving zero, two.

$$
\tilde g=(0,2)^\top,\quad r^\top\tilde g=0
$$

The projected vector lies on the compatibility boundary. Remember that the actual parameter motion is negative eta times this vector. This protects one sampled aggregate to first order. Individual capabilities can cancel inside that aggregate, replay can differ from the population, and finite steps have curvature effects. GEM uses multiple sampled constraints, but it does not remove those distinctions.

### 30:27 — Protect the function, not just a module name

Illustration • not a new experiment

$$
\text{past route}\ +\ \text{current parameters}\ \longrightarrow\ \text{replay loss}
$$

If a historical capability used two modules together, its current replay prediction needs both partner functions, even when only one parameter block is eligible to change. C, D and F preserve historical complete routes. G re-evaluates the current dynamic function, including router gradients, and records past per-example routes for diagnostics.

$$
\Delta L=-\eta\langle\nabla L,\tilde g\rangle+O(\eta^2\|\tilde g\|^2)
$$

With a smooth fixed branch, the neglected Taylor term grows quadratically with step size. Hard route membership changes add another effect outside that branch calculation. Equal replay row limits also need not mean equal realized replay exposure. These are reasons to measure retention directly rather than treating a compatible gradient as a retention certificate.


## 7. Read the experiments without overstating them

Source: Manuscript §§4–5; frozen Stage 7A/7B reports

### 31:25 — What counts as an independent comparison?

Illustration • not a new experiment

$$
6\times2\times12\times2=288;\qquad8\times2\times12\times2=384
$$

The architecture study crosses six configurations, two update rules, twelve environments and two initializations. The learned-router study uses eight configurations instead. That gives two hundred eighty-eight and three hundred eighty-four trajectories. Initializations are paired across comparisons, and environment-level results remain the basis of uncertainty; hundreds of correlated checkpoints are not hundreds of independent experiments.

$$
d_e=\text{candidate loss}_e-\text{reference loss}_e
$$

A paired comparison subtracts two outcomes under the same environment. Negative differences favor the candidate when lower loss is better. An uncertainty interval summarizes variation under the stated sampling design. It is not a ninety-five percent probability that this particular fixed parameter lies inside the observed interval. Multiple tested contrasts also require the prespecified correction. The primary synthetic mean squared error excludes the first one hundred updates, which form the forced-path prefix.

### 32:41 — A small Holm correction example

Illustration • not a new experiment

$$
m=3,\quad\alpha=0.05,\quad p_{(1)},p_{(2)},p_{(3)}=(0.01,0.03,0.04)
$$

A p value measures how extreme the observed test statistic is under a specified null model, in the direction or directions defined by the test. It is not the probability that the null is true. Imagine three valid p values: zero point zero one, zero point zero three, and zero point zero four. This is a teaching family, not the study results. We want the chance of any false rejection across the family controlled at five percent.

$$
\frac{0.05}{3}=0.01667,\qquad0.01<0.01667:\ \text{reject first}
$$

Sort the p values from smallest to largest. With three hypotheses remaining, divide alpha by three. The first value passes that threshold, so reject its null and continue. The subscript in parentheses denotes sorted position, not the original experiment number.

$$
\frac{0.05}{2}=0.025,\qquad0.03>0.025:\ \text{stop}
$$

The second threshold is alpha divided by two, or zero point zero two five. The second p value is larger. Stop here: the second and third hypotheses are not rejected. We cannot rescue the third by comparing its zero point zero four with the final zero point zero five threshold after the procedure has stopped.

$$
\text{statistical rejection}\ \ne\ \text{large benefit}\ \ne\ \text{retention}
$$

Holm controls familywise error when its p values are valid, without requiring independence between the tests. It says nothing by itself about whether an effect is large enough or retained capabilities are protected. Those are separate requirements in the prospective study criteria.

### 34:27 — Statistical evidence and practical success

Illustration • not a new experiment

$$
p_{(i)}\le\frac{\alpha}{m-i+1}\quad\text{(Holm step-down)}
$$

Holm sorts the p values and compares them sequentially with increasingly permissive thresholds, stopping at the first failure. It controls familywise error under its assumptions. The architecture family has eighteen tests and the learned-router family eight. Passing a significance threshold was only one part of the prospective decision.

$$
\Delta R\le\max(0.01,0.10R_{\rm ref})\quad\text{at every retention guard}
$$

Prediction-led success also required at least ten percent mean relative improvement, favorable uncertainty, at least eight improving environments, and every retained-capability guard. This guard permits bounded harm relative to the reference at each specified endpoint. A favorable average cannot erase one failed protected condition. The architecture protocol also included a stated retention-led alternative.

### 35:26 — Useful effects, but no full success

Saved Stage 7A results • relative MSE change (%)

$$
C/F\text{ with A-GEM}:\ -3.49\%\quad\text{versus }-10\%\text{ target}
$$

Fine-grained composition improved synthetic prediction over the selector-matched whole-expert control by three point four nine percent with A-GEM. That contrast survived Holm correction, but the improvement was smaller than the ten percent practical target and retention guards failed in ten of twelve environments. Statistical evidence for an effect did not establish the complete intended benefit.

$$
D\text{ shared contribution}\ \not\Rightarrow\ D\text{ superiority}
$$

The shared block in D met the predefined multi-parent removal criterion in all twenty-four A-GEM trajectories. Yet D did not beat C on prediction, and the D versus C comparison changes route count as well as sharing. Useful within-model contribution is different from superiority of the complete architecture.

### 36:22 — A router can be useful without winning

Saved Stage 7B A-GEM measurements • percentages

$$
\text{per-input activation}=50\%,\quad\text{batch eligibility}=96.07\%
$$

G used two of four experts per input, while mean expert eligibility per batch was ninety-six point zero seven percent under A-GEM. Its dynamic function beat its own best weighted fixed pair in one hundred three of one hundred twenty final capability states. These are correlated states, not one hundred twenty independent trials.

$$
\text{within-model diagnostic}\ \neq\ \text{between-model advantage}
$$

All eight mean prediction comparisons against the chosen controls favored those references, although none survived Holm correction. Every comparison failed retention guards in all twelve environments. These results do not establish an overall advantage for the learned routing package. Broad eligibility measures learning opportunity, not a causal explanation of forgetting.


## 8. Independent real-image validation and the conclusion

Source: Manuscript §§6–9; CLEAR, ER, DER++, ER-ACE and PVBF-D

### 37:18 — What changes on CLEAR?

Illustration • not a new experiment

$$
\text{image}\to\text{frozen encoder}\to\mathbb R^{2048}\to\text{trainable head}
$$

CLEAR provides naturally time-varying real images. This study uses frozen pretrained features rather than learning the image encoder. Two thousand forty-eight feature coordinates plus ten public context coordinates enter the heads. The released CLEAR-ten data retain eleven classes including background, and bucket zero is excluded. Our recurrence adaptation is not the official leaderboard protocol.

$$
17\text{ configurations},\quad408\text{ reporting trajectories}
$$

Seventeen configurations include replay baselines: experience replay, DER plus plus, ER-ACE, a specified PVBF ablation, and linear replay. Twelve fixed-data order randomizations and two initializations give four hundred eight runs. Test features were generated locally with the released frozen encoder after development-image parity checks; that data-availability remedy is not a learner improvement.

### 38:24 — Classification loss and retention

Illustration • not a new experiment

$$
p_c=\frac{e^{a_c}}{\sum_j e^{a_j}},\quad\ell=-\log p_{y}
$$

Classification produces one logit per class. Softmax turns them into probabilities, and cross entropy is negative log probability assigned to the observed class. A correct class with probability one half has loss about zero point six nine three; probability one tenth has loss about two point three zero three. Error rate instead records whether the highest-probability class is wrong.

$$
\Delta\text{error}\le-2\text{ percentage points};\quad16\times20\times12=3840
$$

The success criterion required at least a two-percentage-point prediction reduction and all retention checks. Sixteen contrasts, twenty endpoints and twelve orders produce three thousand eight hundred forty guards. The primary CLEAR prediction metric excludes the first thirty-two packets. Initialization averages are taken within each order. Uncertainty is conditional on this dataset and these two initialization draws, not a claim about arbitrary image datasets.

### 39:32 — What the real-image comparison found

Saved CLEAR results • selected primary error rates (%)

$$
C:12.494\%,\quad F:12.550\%,\quad\Delta=-0.056\text{ points}
$$

With A-GEM, C has error twelve point four nine four percent versus twelve point five five zero for F. Their difference is zero point zero five six percentage points, far smaller than the two-point target. This is a percentage-point difference, not a five point six percent relative gain.

$$
\text{linear ER}:10.907\%;\quad\text{monolith}:11.319\%
$$

The monolith and all five external baselines predicted better than C in every reporting order under both update rules. The selected chart shows descriptive error levels, not new pairwise significance claims. No complete CLEAR success criterion passed. The earlier synthetic benefits remain evidence in their own setting; they do not override this independent-data result.

### 40:25 — Stored capacity versus trained capacity

Saved CLEAR allocation audit • modules 2/3 unchanged

$$
48/48\text{ C trajectories}:\quad\Delta\theta_2=\Delta\theta_3=0
$$

All forty-eight C trajectories trained modules zero and one exclusively; modules two and three never changed. The selector-matched F control trained its first whole expert only. This is actual parameter-change evidence, different from the synthetic G eligibility measurement. Having six possible pairs did not demonstrate adaptively trained multi-path reuse.

$$
\text{capacity}\to\text{activation}\to\text{eligibility}\to\text{change}\to\text{capability}
$$

Cold start, the moving average, switching costs and absent exploration are possible explanations, not causally isolated findings. The same diagram can conceal very different learning behavior. Measure stored resources, selected computation, permitted updates, actual changes, useful contribution and retained performance separately.

### 41:21 — What you should now be able to explain

Illustration • not a new experiment

$$
\text{known generator}\ \neq\ \text{known learner representation}
$$

You can now explain why random fixed directions produce a learnable relationship, how task components are normalized, how predictions and gradients move through modules, and why sparse input routing can expose many parameters to a batch. You can also explain why compatible sampled gradients do not certify long-run retention.

$$
\text{supported contribution: a reproducible mechanism study}
$$

The historical GAUSE investigation found null-model and memory-matching explanations for earlier headlines; not every proposed mechanism was comprehensively tested. The later architectural studies preserved positive and negative outcomes. Their supported contribution is an empirical account of learning allocation, not validated algorithmic superiority, recovered semantic components, or a new retention theorem. The transcript links the complete papers, sources and reproduction instructions.

## Sources and further reading

- [Completed paper (PDF)](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/paper/learning-allocation/output/pdf/learning-allocation-paper.pdf) — Readable manuscript for the completed empirical study.
- [Completed manuscript](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/paper/learning-allocation/MANUSCRIPT.tex) — Main source of claims, experimental values and limitations.
- [Generator implementation](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/research/adaptive_modular_gause_stage5a/environment.py) — Exact synthetic directions, nonlinear components, task versions and schedule.
- [Stage 7A architecture study](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/research/adaptive_modular_gause_stage7a/README.md) — Architecture definitions, tests, raw evidence and report navigation.
- [Stage 7B learned routing study](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/research/adaptive_modular_gause_stage7b/README.md) — Learned gate, complete-path derivatives and allocation diagnostics.
- [CLEAR independent validation](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/research/adaptive_modular_gause_stage9a/REPORT.md) — Frozen-feature adaptation, matched comparisons and limitations.
- [Complete reproduction guide](https://github.com/HowardLiYH/learning-allocation/blob/270a13ef40696dff2af033ff84493012337410b6/research/adaptive_modular_gause_stage9b/REPRODUCE.md) — Reproduce archived evidence; rendering these tutorials does not launch experiments.
- [Shazeer et al. (2017), Sparsely-Gated MoE](https://arxiv.org/abs/1701.06538) — Sparse conditional-computation precedent.
- [Dai et al. (2024), DeepSeekMoE](https://arxiv.org/abs/2401.06066v1) — Fine-grained segmentation and dedicated shared experts; adapted principles, not an LLM reproduction.
- [Jiang et al. (2024), Mixtral](https://arxiv.org/abs/2401.04088v1) — Multiple-expert composition precedent.
- [Fedus et al., Switch Transformer](https://arxiv.org/abs/2101.03961v3) — Routing and utilization considerations.
- [Chaudhry et al. (2019), A-GEM](https://arxiv.org/abs/1812.00420v2) — Aggregate sampled-gradient projection.
- [Lopez-Paz and Ranzato (2017), GEM](https://arxiv.org/abs/1706.08840v6) — Multiple sampled replay constraints.
- [Ostapenko et al. (2021), Local Module Composition](https://proceedings.neurips.cc/paper/2021/hash/fe5e7cb609bdbe6d62449d61849c38b0-Abstract.html) — Related modular continual-learning prior art, not a reproduced baseline here.
- [Rypeść et al. (2024), SEED](https://arxiv.org/abs/2401.10191v3) — Related selective expert learning, not a reproduced baseline here.
- [Li et al. (2025), Theory on MoE in Continual Learning](https://arxiv.org/abs/2406.16437v3) — Theoretical context; its assumptions do not certify this implementation.
- [CLEAR benchmark](https://clear-benchmark.github.io/) — Source benchmark; this study changes the evaluation protocol.
- [Buzzega et al. (2020), Dark Experience Replay](https://arxiv.org/abs/2004.07211v2) — DER++ replay baseline.
- [Caccia et al. (2022), ER-ACE](https://arxiv.org/abs/2104.05025v3) — Asymmetric cross-entropy replay baseline.
