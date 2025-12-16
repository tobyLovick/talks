# Oleg's Field-Level Inference Methods: Relevance to LAO

## Executive Summary

Oleg's Gaussian Neural Posterior Estimation (NPE) framework learns the same quantities needed for LAO:
1. **MAP estimate** (his learned mean μ̂)
2. **Precision matrix Q** (or equivalently, the Hessian H in LAO)
3. **Normalization constant** log det(Q) for the evidence

The key difference: Oleg learns these from simulations using neural networks, while LAO computes them via auto-diff at each likelihood call. However, **Oleg's computational tricks for handling million-dimensional matrices are directly applicable to scaling LAO to field-level inference**.

---

## 1. The Core Parallel: What Oleg Learns vs What LAO Needs

### What LAO Does (Current Implementation)
For each sample of cosmological parameters θ:
1. **Find MAP**: Optimize nuisance parameters φ to find φ̂_MAP(θ) = argmax[log L(θ,φ) + log π(φ|θ)]
2. **Compute Hessian**: Use JAX auto-diff to get H = -∇²[log L + log π] at φ̂_MAP
3. **Laplace Approximation**:
   ```
   L(θ) ≈ L(θ, φ̂_MAP) × |2π H⁻¹|^(1/2)
        = L(θ, φ̂_MAP) × exp(-1/2 log det H)
   ```

### What Oleg Learns (Gaussian NPE)
From training simulations {(x, z)}:
1. **Mean estimator**: μ̂_φ(x|θ) - a U-Net that outputs the posterior mean (≈ MAP)
2. **Precision matrix**: Q_φ(x|θ) - parameterized as trainable diagonal matrices in Fourier and real space
3. **Log determinant**: Implicitly in the Gaussian normalization via log det(Q)

**The connection**:
- Oleg's μ̂ ≈ Your φ̂_MAP
- Oleg's Q ≈ Your H (Hessian)
- Oleg's log det(Q) ≈ Your log det(H)

---

## 2. Oleg's Parameterization of the Precision Matrix

### The Problem
Cannot explicitly represent a 1M × 1M matrix (128³ ≈ 2M dimensions for initial conditions).

### Oleg's Solution: Structured Factorization
*From transcript 18:59 and meeting_synthesis.tex equations*

The precision matrix is parameterized as a product:
```
Q = R₁ · F · D · F⁻¹ · R₂
```

Where:
- **D**: Diagonal in **Fourier space** (captures linear decoupling of modes)
  - Motivated by: "at the linear level, our Fourier modes decouple and evolve independently" (18:59)
  - This is cheap: just a vector of N values

- **R₁, R₂**: Diagonal in **real/configuration space** (captures nonlinear mode coupling)
  - "At the nonlinear level, there is coupling within modes, so we multiply by matrices which are diagonal in real configuration space" (18:59)
  - Also cheap: just vectors of N values

- **F, F⁻¹**: Fourier transform and inverse
  - Fast via FFT: O(N log N)

**Key insight**: "When you multiply something in Fourier space and in real space, it becomes like a dense matrix" (18:59)

### Why This Works
- **Physical motivation**: Gravity is local in real space → diagonal R captures local correlations
- **Statistical motivation**: Initial conditions are Gaussian in Fourier space → diagonal D captures mode-by-mode variance
- **Computational**: Never explicitly form Q, only compute Q·v (matrix-vector products)

**Total parameters**: 3N instead of N² (e.g., 6M parameters instead of 4×10¹²)

---

## 3. Computational Tricks for Matrix Operations

### Never Explicitly Form Large Matrices
*From transcript 24:11*

**Oleg's approach**: "I never work with matrices explicitly. The only thing I have is just matrix-vector products. I sample some random vectors and then I apply these operators."

This is critical for:
1. Computing log det(Q)
2. Sampling from the Gaussian
3. Computing gradients during training

---

### 3.1 Computing log det(Q): Chebyshev Polynomial Expansion

*From LAO_elevator_pitch.tex lines 249 and meeting_synthesis.tex Section 2.3*

**The Problem**: Need log det(Q) for the normalization constant, but Q is million-dimensional.

**Oleg's Solution**: Chebyshev polynomial expansion
```
log det(Q) = tr(log(Q)) ≈ Σₖ cₖ tr(Tₖ(Q̃))
```

Where:
- Q̃ = normalized version of Q (rescaled by eigenvalue range)
- Tₖ are Chebyshev polynomials
- Traces estimated via **Hutchinson's stochastic trace estimator** (see below)

**Why Chebyshev?**:
- "Similar to Taylor expansion but because of some properties of Chebyshev polynomials, this works much more efficiently and much more stable" (transcript 23:27)
- From ML literature, more stable than direct series expansion

**Usage**:
- For **validation** and tracking loss during training
- For computing the **normalization constant C(θ,x)** needed for cosmological inference

---

### 3.2 Computing Gradients: Conjugate Gradient Method

*From transcript 23:53*

**The Problem**: During training, need gradients of log det(Q) w.r.t. network parameters.

**Key insight**: ∇ log det(Q) = tr(Q⁻¹ ∇Q)

This requires computing Q⁻¹ · v (or equivalently, solving Qx = v).

**Oleg's Solution**: Conjugate Gradient (CG) algorithm
- Iteratively solves Qx = v without forming Q⁻¹
- Only requires Q·v operations (which are cheap given the factorization)
- "Conjugate gradient allows you to estimate matrix-vector products of inverse of a matrix without knowing it explicitly" (23:27)

**Performance**:
- "It's actually a bit surprising that it works at all, because at every training step you need to do this conjugate gradient for many steps" (23:53)
- "Training takes a few hours" (23:53)
- **Oleg found CG faster than Chebyshev for training**: "You can also use Chebyshev expansion for training, but I found that conjugate gradient works better and also much faster" (23:27)

---

### 3.3 Hutchinson's Stochastic Trace Estimator

*From transcript 23:13 and meeting_synthesis.tex*

**The Problem**: Need tr(f(Q)) for some function f (e.g., f = log, or f = inverse).

**The Method**:
```
tr(M) = E[v^T M v]  for v ~ N(0, I) or Rademacher distribution
```

**Algorithm**:
1. Sample random vectors v₁, v₂, ..., vₖ from N(0,I) or {-1,+1}ⁿ
2. Compute tr(M) ≈ (1/k) Σᵢ vᵢᵀ M vᵢ

**Advantages**:
- Unbiased estimator
- Only requires M·v products (never form M explicitly)
- Variance decreases as 1/√k

**Usage in Oleg's framework**:
- Estimate tr(log Q) via Chebyshev + Hutchinson
- Estimate tr(Q⁻¹ ∇Q) via CG + Hutchinson

---

### 3.4 Sampling from High-D Gaussian: Langevin Dynamics

*From transcript 23:53 and meeting_synthesis.tex*

**The Problem**: Once trained, need to sample z ~ N(μ, Q⁻¹) where Q is million-dimensional.

**Cannot use**: Cholesky decomposition (would need to form Q explicitly)

**Oleg's Solution**: Langevin dynamics (stochastic differential equation)
```
dz = ∇ log p(z|x) dt + √(2dt) dW
```

Where:
- ∇ log p(z|x) = Q(z - μ)
- W is Brownian motion
- Run for sufficient time to reach stationary distribution

**Implementation**:
- "Just write this stochastic differential equation and run it for enough time" (23:53)
- Uses standard SDE solvers (e.g., Euler-Maruyama)
- Each step only requires Q·v product

**Note**: You likely wouldn't need this for LAO, since you only need the MAP and log det, not actual samples from the nuisance posterior.

---

## 4. Direct Relevance to LAO at Field Level

### Current LAO Bottleneck (Your 37D Problem)
- 7 cosmological parameters θ
- 30 nuisance parameters φ
- At each NS iteration: optimize φ for fixed θ, get Hessian H
- JAX auto-diff gives you H, JAX gives you log det(H)
- **This works because 30×30 matrices are manageable**

### Scaling to Field Level (Million Dimensions)
- 7 cosmological parameters θ
- ~2M initial conditions z (128³ pixels)
- At each NS iteration: optimize z for fixed θ, get Hessian H

**Problem**: JAX auto-diff will try to form a 2M × 2M Hessian → impossible

---

### Solution 1: Use Oleg's Structured Hessian

Instead of auto-diff Hessian, **learn or parameterize H** as:
```
H(θ) = R₁ · F · D(θ) · F⁻¹ · R₂
```

Where D(θ) captures the cosmology-dependence (through the power spectrum).

**How to get R₁, R₂**:
- **Option A**: Pre-train them from sims (like Oleg does)
- **Option B**: Initialize from physics (e.g., R = I) and refine via a few evaluations
- **Option C**: Learn them on-the-fly during first few NS iterations

**Then**:
- Optimize z using L-BFGS (as you already do) to find ẑ_MAP(θ)
- Compute log det H using Chebyshev + Hutchinson
- Your Laplace approximation likelihood: L(θ) ≈ L(θ, ẑ_MAP) · exp(-1/2 log det H)

---

### Solution 2: Block-Diagonal Approximation

*Mentioned in your transcript at 1:19:16*

"If there's a way to adapt this into diagonal in Fourier space... all I care about is the log det"

**Key insight**: If H is diagonal in Fourier space:
```
log det(H) = Σᵢ log(Hᵢᵢ)  [in Fourier basis]
```

This is **exactly** what Oleg's D matrix captures!

**Implementation**:
1. At MAP, compute diagonal elements of Hessian in Fourier space
   - This might be accessible via auto-diff without forming full matrix
   - JAX can compute Hessian diagonal via `jax.hessian` + slicing
   - Or use finite differences: Hᵢᵢ ≈ (∇ᵢf(z+εeᵢ) - ∇ᵢf(z)) / ε

2. Compute log det as simple sum

**Validity**:
- Exact if fields are Gaussian (true for initial conditions!)
- "Initial conditions are Gaussian random fields" (meeting_synthesis.tex, line 62)
- Fourier modes decouple in linear theory
- Should be good approximation even with nonlinear evolution

---

## 5. Training Strategy Discussion from Meeting

*From transcript 1:02:23 onwards*

### Sequential Approach (Oleg's Preference)
Factor the joint posterior:
```
p(θ, z | x) = p(z | x, θ) · p(θ | x)
```

**Two separate networks**:
1. **Field network**: p(z | x, θ) using Gaussian NPE (learns μ̂, Q)
2. **Cosmology network**: p(θ | x) using standard SBI (e.g., NPE, NLE)

**Train simultaneously** using Dynamic SBI (Lyu et al. 2022):
- Networks interact through evolving training set
- Cosmology network guides sims to promising θ regions
- Field network refines reconstruction at those θ
- Avoids explicit marginalization

### Analytical Marginalization Approach
*This is closest to your LAO philosophy*

Once networks are trained for μ̂(x|θ) and Q(x|θ), analytically marginalize z:
```
p(x|θ) = ∫ p(x|z,θ) p(z|θ) dz
       = [Gaussian integral using learned μ̂ and Q]
```

**Loss function** (from meeting_synthesis.tex Section 3.6):
```
L(φ) = E[ -log p_φ(z|x,θ) - log p_φ(x|θ) ]
```

Where the second term requires learning **C(θ,x)** normalization constant.

**Your comment** (transcript 1:21:36):
"Even folding it into SBI, you train, you learn this R, D, then you have to... lots of numerical methods to actually get them. But it does work here."

---

## 6. The Critical Normalization Constant C(θ, x)

*From meeting discussion at 1:00:00-1:10:00 and whiteboard*

### Why It Matters for Cosmology

In the likelihood:
```
log p(x | z, θ) = C(x|θ) - 1/2 (z - μ̂)ᵀ Q (z - μ̂)
```

When you marginalize out z:
```
log p(x | θ) = C(x|θ) + [Gaussian integral terms involving Q]
```

**The problem**: "The theta dependence of C here is the thing that drives that kind of bit" (transcript 44:55)

- For **parameter inference** on z alone, C drops out (doesn't depend on network params)
- For **cosmological inference**, C(θ) is essential - it captures how well the data fits different cosmologies

### How to Get It

**Meeting proposal** (transcript 42:48):
"You can always just say... use an additional neural network (e.g., a ResNet) to learn this scalar normalization constant"

```
C_φ(x|θ) = NN(x, θ) → scalar
```

**For LAO**: You implicitly have this!
- C = log L(θ, ẑ_MAP) is just the log likelihood at the MAP
- You already compute this as part of finding the MAP
- The non-trivial part is log det(H), which is where Oleg's tricks help

---

## 7. Whitened/Preconditioned Optimization

*From your Rambling_instructions.txt and Oleg's discussion*

### Your Current Trick
"If I whiten the parameter space using like an initial guess Hessian, and then I use LBFGS... these things are fairly quadratic... it does actually optimize in very few steps" (Rambling line 13)

### Why This is Crucial at Field Level

**The problem**: Initial conditions have vastly different scales in Fourier space
- Large-scale modes (low k): high variance
- Small-scale modes (high k): low variance
- Condition number of H could be ~10⁶ or worse

**Oleg's related approach**: His D matrix in Fourier space essentially captures this
- Each mode k has its own variance
- This is like a diagonal preconditioner

**Your approach translated**:
1. **Initial guess for H**: Use the prior precision matrix Q_p(θ)
   - This is known! It's just the inverse power spectrum
   - For initial conditions: Q_p = diag(1/P(k)) in Fourier space

2. **Whiten**: Transform to ξ = H_0^(1/2) · z where H₀ ≈ Q_p

3. **Optimize in ξ space**: Well-conditioned, isotropic

4. **Transform back**: z_MAP = H_0^(-1/2) · ξ_MAP

**Warm starting** (your comment):
"Your MAP from your previous likelihood evaluation is probably a very good initial guess for your next likelihood evaluation" (Rambling line 13)

This should work even better at field level:
- Small step in θ → small change in optimal z
- Can initialize next optimization at previous z_MAP

---

## 8. Diagonal Structure in Fourier Space

*Key insight from transcript 18:59 and meeting*

### Physical Justification

**Linear theory**: Fourier modes evolve independently
```
δ(k, z) = T(k, z) · δ(k, z=∞)
```

Where T(k,z) is the transfer function.

**Implication**:
- Prior Q_p is diagonal in Fourier space: Q_p = diag(1/P_linear(k))
- Likelihood precision at MAP should be "close" to diagonal in Fourier space
- Nonlinear effects cause off-diagonal coupling (captured by R matrices)

### Practical Approximation for LAO

**Simplest approach**: Assume H is diagonal in Fourier space

1. Transform to Fourier: z_k = FFT(z)
2. Optimize in Fourier space (modes are nearly decoupled)
3. H is diagonal: H_kk = ∂²(-log L)/∂z_k²
4. log det(H) = Σ_k log(H_kk) - **trivial to compute!**

**Getting H_kk**:
- Option A: Finite differences (cheap since only N evaluations for diagonal)
- Option B: JAX might be able to give you just the diagonal without full matrix
- Option C: During L-BFGS, the algorithm builds up a low-rank approximation to H⁻¹
  - Could potentially extract diagonal of H from L-BFGS history

---

## 9. Comparison: Learned vs Auto-Diff Approach

### Oleg's Learned Approach
**Pros**:
- Amortized: train once, evaluate fast (seconds per field)
- Handles masks, complicated noise naturally
- "Non-linear generalization of Wiener filter"

**Cons**:
- Needs large training set (1000s of sims)
- Limited by training data (finite θ hypercube)
- Accuracy depends on network expressivity
- "There is a big debate... some people think field level improves results by 5x, others think you don't get almost any improvement" (transcript 1:06:14)

### Your LAO Auto-Diff Approach
**Pros**:
- No training - works immediately with differentiable likelihood
- Exact for any θ in prior (not limited to training grid)
- Asymptotically exact as likelihood becomes more Gaussian
- Well-understood approximation error (Laplace approximation theory)

**Cons**:
- Must optimize at every likelihood call (5-6 L-BFGS steps × NS iterations)
- Requires likelihood to be differentiable and reasonably quadratic
- May be slower per-evaluation than amortized approach

### Hybrid Approach?

Use Oleg's learned Q as:
1. **Initial Hessian guess** for whitening
2. **Warm start** for optimization
3. **Cross-check** on whether H is well-approximated by factorization

Then refine with a few L-BFGS steps to get exact MAP and H at that θ.

---

## 10. Computational Costs: Field Level Numbers

*Rough scaling estimates*

### Memory
- **2M parameters** (128³): 16 MB in float64
- **Q factorization** (3N params): 48 MB
- **U-Net for μ̂**: ~50-100 MB depending on architecture
- **Total**: few hundred MB - easily fits on GPU

### Per-evaluation cost

**Oleg's amortized approach**:
- U-Net forward pass: ~10-50ms on GPU
- Sampling via Langevin: ~seconds for few hundred steps
- **Total inference**: seconds per field

**Your LAO approach (projected)**:
- Likelihood evaluation: ~10ms (if JAX-compiled)
- L-BFGS: 5-6 iterations × (grad + 1 Hessian-vector product)
  - Gradient: ~10ms
  - Hessian-vector: ~20ms (2× gradient cost via autodiff)
- log det(H):
  - If diagonal in Fourier: trivial (~1ms)
  - If Chebyshev: 10-20 iterations × matrix-vector product (~200ms)
- **Total per NS sample**: ~200-500ms

**Nested sampling requirement**:
- 7D problem: ~10-20k likelihood evaluations
- Total: ~2-10k seconds = **0.5-3 hours** per cosmology

Compare to:
- Your 37D problem: 2 days on A100 (full NS)
- 157D problem: 250 GPU-days (projected)
- **7D with 2M marginalized**: feasible!

---

## 11. Open Questions Discussed in Meeting

*Directly relevant to your LAO extension*

### 1. Is the Gaussian approximation good enough?
*From transcript 1:24:28*

You: "Do you know of any relevant cases where this latent space is non-Gaussian?"

Oleg: "If the latent space is non-Gaussian but you don't have that many objects, then your posterior is going to be quite biased. But actually the point of hierarchical analysis... is that you have hundreds or thousands of weak observations."

**For initial conditions**:
- Linear theory → exactly Gaussian
- Nonlinear evolution → weakly non-Gaussian
- Many modes → central limit theorem helps
- **Your cosmic shear result**: 2-3 log evidence penalty over 30D ≈ 0.1 per dimension
  - Over 2M dimensions: could be significant!
  - But: "maybe it's slightly wrong, but actually, good luck doing anything more" (transcript 1:26:19)

### 2. Diagonal in Fourier vs Dense
*From your transcript 1:19:03*

Will: "Is there an argument that says why you would expect to be diagonal in real space?"

Oleg: "Gravitational interactions are local in space... but I just found empirically that it works well"

**For your purposes**:
- Diagonal in Fourier is physically motivated (linear theory)
- Diagonal in real is empirically good (Oleg's finding)
- R matrices capture residual coupling
- **You probably only need Fourier-diagonal** for log det(H)

### 3. How much does field-level actually help?
*From transcript 1:05:43*

"Fabian Schmidt and his group argue that posteriors get five times more narrow"
"Marco Simonović and others think you don't get almost any improvement"
"It depends a lot on your forward model"

**Implication for LAO**:
- If field-level gives modest improvement: LAO penalty (2-3 log evidence) might be acceptable trade-off
- You're making results **feasible** rather than **impossible**
- "For ultra-high-D problems: it's not 'perfect vs approximate', it's 'feasible vs impossible'" (LAO_elevator_pitch.tex line 320)

---

## 12. Concrete Next Steps for LAO-Field-Level

### Minimum Viable Test
1. **2D toy problem** (e.g., 64×64 = 4k pixels)
   - Small enough to compare against full Hessian
   - Large enough to test Fourier-diagonal approximation

2. **Simple likelihood**:
   ```
   x = forward_model(z, θ) + noise
   ```
   Where forward_model is differentiable (e.g., LPT-based)

3. **Test three approaches**:
   - Full auto-diff Hessian (ground truth, only possible at 4k D)
   - Diagonal Hessian in Fourier space
   - Oleg's R·F·D·F⁻¹·R factorization (pre-trained on sims)

4. **Compare**:
   - MAP values (should all agree)
   - log det(H) (diagonal vs full vs learned)
   - Posterior on θ
   - Evidence for θ₀ vs θ₁

### Medium Scale Test
- 128³ initial conditions (~2M D)
- Simple cosmology (just Ω_m, σ₈)
- Known forward model (LPT or emulator)
- Nest-sample with LAO likelihood
- **Compare to**:
  - Oleg's method (if he shares code/trained models)
  - Power spectrum analysis (summary statistic baseline)

### Full Pipeline
- Cosmic shear with field-level
- 7 cosmo + 2M IC parameters → LAO over IC
- Compare to: your current 37D (7 cosmo + 30 nuisance)
- **Key question**: Does field-level justify the evidence penalty?

---

## 13. Potential Collaboration Opportunities

### With Oleg
- He provides: trained Q (mean estimator + precision structure)
- You use it as: prior/initialization for your auto-diff LAO
- **Test**: Does refining his learned Q with a few L-BFGS steps improve accuracy?

### Practical Division
- Oleg's method: **reconstruction** (get samples of z|x,θ)
- Your method: **evidence** (get p(x|θ) for model comparison)
- Combined: Best of both worlds?

### Paper Potential
"Laplace Approximation Optimization for Field-Level Cosmological Inference"
- Use Oleg's structured Hessian tricks
- Scale LAO to million-D
- Maintain NS for robust evidences
- **Message**: Feasible ultra-high-D model comparison

---

## Key Takeaways

1. **You need exactly what Oleg learns**: MAP and log det(Hessian)

2. **His computational tricks are essential** for scaling to millions of dimensions:
   - Structured matrix factorization (R·F·D·F⁻¹·R)
   - Never form explicit matrices
   - Chebyshev + Hutchinson for log det
   - Conjugate gradient for gradients

3. **Simplest path forward**: Assume H diagonal in Fourier space
   - Physically motivated (linear theory)
   - Makes log det trivial
   - Only need N values instead of N²

4. **Your existing tricks still apply**:
   - Whitening with prior covariance
   - Warm starting from previous MAP
   - L-BFGS for well-conditioned optimization

5. **Trade-off is explicit**:
   - LAO: some evidence penalty (~0.1 per dimension)
   - But: makes nested sampling feasible
   - Alternative: no evidences at all

6. **Validation path**:
   - Small 2D grid (can compute full H)
   - Compare diagonal, factored, and full Hessian
   - Scale up if diagonal is accurate

The meeting revealed that your LAO and Oleg's work are deeply complementary - he's solving the same linear algebra problems you'll face at scale, just from a different (learned) perspective.
