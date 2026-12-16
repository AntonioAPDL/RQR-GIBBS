# An external-variance benchmark for finite menus

**Scope.** This supplement asks how much stronger a claim is possible given an independently justified bound $\operatorname{Var}(X)\le V_0<\infty$, with $V_0>0$. The tests below do give simultaneous, finite-sample protection with an explicit real-line fallback. They can be extremely conservative. They are analytical comparisons outside the Stage 4 estimation experiments. The formulas are derivations for this audit and carry no priority claim.

Fix $c\in(0,1)$, $e>0$, confidence $\gamma$, and an iid scalar sample. For a fixed interval let $J=1_I(X)$, $p=EJ$ and $D=E[X\mid J=1]-EX$ if $p>0$. A successful result must have $p\ge c$ and $|D|\le e$. An e-value here is a nonnegative variable with expectation at most one under the null. Markov's inequality gives a level-$a$ test at threshold $1/a$. See [Vovk and Wang, §§2–3](https://arxiv.org/pdf/1912.06116), and [Wang and Ramdas, Lemma 3 and Theorem 9](https://arxiv.org/pdf/2202.01250) for products of conditional test factors and variance-based Catoni constructions.

## 1. A fixed grid

Pair the observations once in an order fixed independently of their values, omitting the last if n is odd. For each independent pair let

$$
Z=\tfrac12(X-X')(J-J'),\qquad A=(J+J')/2,\qquad W_s=sZ-eA,\quad s\in\{-1,1\}.
$$

Then $EZ=pD$, $EA=p$, $EZ^2\le V_0/2$, $ZA=Z/2$ and $EA^2=(p+p^2)/2$. Hence $E W_s=p(sD-e)$. Under the null $sD\ge e$,

$$
E W_s^2=EZ^2-seEZ+e^2EA^2\le V_0/2-e^2p(1-p)/2.
$$

For any fixed $\lambda\ge0$, the product over pairs of
$(1-\lambda W_s+\lambda^2W_s^2/2)/(1+\lambda^2 V_0/4)$
is an e-value for this sign null. This uses positivity of the polynomial, the moment inequality and independence. For each candidate require both sign rejections and rejection of $p\le c$ by the ordinary upper binomial tail at c. For M predeclared intervals test every component at $(1-\gamma)/M$. A bad candidate has at least one true component null, so its chance of certification is at most this level. No independence of components and no factor of three are needed. A union bound over candidates completes the proof. This is the multiple-risk argument of [Learn then Test, §2.4, Proposition 6](https://arxiv.org/pdf/2110.01052). If $p=0$ the count test cannot pass. Returning the narrowest certified interval or the whole line if none qualifies gives unconditional success at least $\gamma$. Independent auxiliary data may determine the grid by conditioning on those data.

Alternatively $\operatorname{sd}(W_s)\le(\sqrt{V_0}+e/2)/\sqrt 2$ holds *without* a sign null by the triangle inequality and $\operatorname{Var}(A)\le1/8$. [Catoni (2012), Proposition 2.4, p. 1153](https://www.numdam.org/item/AIHPB_2012__48_4_1148_0.pdf) gives a deviation radius $\sqrt{2v\log(1/\epsilon)/(m-2\log(1/\epsilon))}$ for his specified M-estimator on m independent pairs, with error at most $2\epsilon$ for $m>2\log(1/\epsilon)$. The proposition writes v for the true variance. Replacing it throughout the tuning and radius by a known upper bound follows because increasing v enlarges the right sides of both exponential moment bounds in Proposition 2.1. Taking $m=250$, $2\epsilon=.05$, $e=.10\sqrt{V_0}$ and the displayed squared SD bound gives about $.129\sqrt{V_0}$, larger than e. This suggests limited sensitivity for that particular construction, without proving impossibility.

## 2. Intervals with endpoints selected from this sample

Using the preceding fixed-grid tests at the random observed endpoints would bypass their fixed-candidate premise. The following conditional construction handles these endpoints without requiring a separate calibration sample. Assume an atomless response law. Fix a set $\mathcal H\subset\{k,\ldots,n\}$ of allowed closed counts before fitting. Use [the Stage 2 scan](../../stage2/scan.md) with success probability $A_n(k,c)$ and write $\beta=A_n(k,c)-\gamma>0$. There are $M=\sum_{h\in\mathcal H}(n-h+1)$ candidate intervals. The result below controls the probability of a bad report, even when only some of these candidates are examined.

**Conditional test.** Fix two distinct unsorted row labels. Condition on their observed values, the resulting interval I between them, the closed count h and the set of labels among the remaining rows that fell inside I. The other $h-2$ inside observations are independent draws from the inward truncation of F. The $n-h$ outside observations are independent draws from the **combined complement** and independent of the inside observations. This follows by factoring the iid law conditional on the membership pattern. Do not condition on the separate numbers on the left and right. Do not sort the values to match pairs.

Pair distinct inside and outside observations by their original labels, making $m=\min(h-2,n-h)$ independent differences $W=X_{\rm in}-X_{\rm out}$, excluding the two defining rows. For $0<p<1$,

$$
EW=D/(1-p),\qquad p(1-p)EW^2\le V_0.
$$

The first follows by total expectation. For the second, the within-group contributions to the left side are bounded by $p\operatorname{Var}(X\mid I)+(1-p)\operatorname{Var}(X\mid I^c)$ and the between-group contribution is exactly $p(1-p)(EW)^2$.

Put $\lambda=ce/V_0$ and $r=1-ce^2/\{V_0(1-c)\}$. Under the conditional null $p\ge c,\ sD>e$,

$$
E(1-s\lambda W)^2
 \le 1-\frac{2\lambda e-\lambda^2 V_0/p}{1-p}
 \le r.
$$

For $r>0$ the product of $(1-s\lambda W)^2/r$ over these m pairs is a conditional e-value. The empty product is one. Require each sign product to reach $M/\beta$. If $r\le0$, Cauchy–Schwarz gives $D^2\le V_0(1-p)/p\le e^2$ whenever $p\ge c$, so the sign tests are unnecessary. If $p=1$, the displacement vanishes.

**Selection proof.** For each fixed row pair, the conditional probability of certifying a bad mean at sufficient content is at most $\beta/M$ whenever h is allowed. At most one sign can violate the bound. Integrate and sum over unordered label pairs. The sum of their probabilities of inclusion in the menu is exactly M, since the number with h observations is $n-h+1$ on every tie-free sample. Thus the probability of even one falsely certified mean among intervals with sufficient content is at most $\beta$. The probability of any content failure is at most $1-A_n(k,c)$. The total error is at most $1-\gamma$. This proof permits data-dependent choice among certified pairs, including MTI selection followed by certification. A rejection of the selected fit must trigger a certified alternative or a valid fallback. The proof gives no conditional-on-return guarantee. A whole-line fallback changes the action space of the feasibility theorem.

**Cost of this particular certificate.** If every pair gap has magnitude at most $\sqrt{2}/\lambda$, the geometric mean of the two test products cannot exceed $r^{-m}$ because $|1-\lambda^2 W^2|\le1$. For $n=500$, $\gamma=.95$, $c=.90$, $e=.10\sqrt{V_0}$ and counts 467 or 468, $M=67$, $\beta\approx.00525125$ and $r=.91$. The threshold is about 12,759, whereas $r^{-33}\approx22.47$. Thus no pair can pass on any sample whose range is at most $(\sqrt2/.09)\sqrt{V_0}$. The same obstruction applies to smaller menus if the adjusted threshold remains above $r^{-33}$. This deterministic example separates the cost of this test from the structural feasibility ceiling. No efficacy claim is justified.

Run `python bound.py` here for the pure-Python reference implementation of the observed-endpoint rule. It checks exact pair moments for 704 fixed sign nulls and 442 conditional nulls, rank multiplicities and deterministic return cases. The finite laws check algebra only. Application of the observed-endpoint theorem still requires iid atomless observations in original row order. The implementation returns None to denote the full real line. It reuses the exact scan and is for small diagnostic tasks. In particular it does not convert the empirical variance or a data-chosen upper bound into external information.
