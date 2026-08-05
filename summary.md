# Summary — Group AI-policy talk

Summary of the slides and points raised in Toby's segment of the group AI-policy meeting (source: `transcript.md`).

## 1. Leiden Declaration on AI and mathematics
Mathematics-focused declaration aimed at researchers, departments, funding bodies, and governments. Raised concerns:
- LLMs produce **plausible-but-unreliable** output (fake-looking citations, unsound-but-convincing proofs) — slow to check, straining peer review.
- Models were trained without consent on copyrighted material, making proper citation of LLM output effectively impossible.
- Heavy AI funding (e.g. recent STFC cuts favouring "AI for science") risks crowding out core physics work.

Additional threats raised at the National Astronomy Meeting (NAM):
- Paid/premium models are meaningfully better — an access/equity concern.
- **De-skilling**: cognitive risk of losing core skills (e.g. no longer knowing how to make a package pip-installable) from over-reliance on AI.
- Accountability litmus test: *"If this work succeeds or fails, do I genuinely understand it well enough to claim responsibility for the outcome?"*

## 2. "How to Craft the Right Language AI Policy for Your Research Group"
Central paper of the talk. Provides a framework (radar chart) for aligning AI policy with a group's values, built from criteria including:
- Fair attribution
- Researcher development
- Open science
- Integrity and reproducibility
- Security and privacy
- Data integrity (LLM input may be chunked/fragmented and misread; output needs interpretation)
- Speed

Toby's take: the group scores high on almost all of these already (open science, reproducibility, good science), with privacy/security the one axis less relevant to the group's work (not in large closed collaborations). Connected back to the group's existing publishing policy: **AI is a tool, not an author — responsibility for output always sits with the human researcher.**

## 3. Physics AI-capability benchmarking papers (arXiv:2607.25672 / arXiv:2607.25881)
Two related studies tested LLMs on literature review and idea/project-planning generation:
- Only ~6% overlap between AI-selected and expert-human-selected references — AI literature search doesn't yet match a competent expert search.
- Only ~3% of AI-generated references were fully fabricated (lower than expected, and without citation-checking tools), but ~60% had some metadata error.
- Proposal-generation experiment: 8 ideas, each written up by an expert human and by 3 different LLMs, then anonymized and reviewed by both humans and LLMs.
  - AI reviewers rated AI-written proposals as clearer/better — mirrors the group's own experience that AI-written text can be so structured/over-explained it's harder for humans to read.
  - Human reviewers could **not** reliably tell human- vs AI-written proposals apart; the **AI reviewers could**, perfectly.
  - What makes a proposal "detectably LLM-generated" is itself informative for writing better proposals.

## 4. Hiranya Peiris, "Large language models are not the problem" (Nature Astronomy piece, arXiv:2604.22071)
- Argument: if an LLM can now replace one of your papers, that paper was probably low-value to begin with.
- Pushes back on the idea that ideation is cheap and implementation is the bottleneck — instead, we should raise the bar on *which ideas* get pursued, since LLMs mainly expose that we weren't being selective enough.
- Echoes the group's own policy: value lies in intellectual work / problem formulation, not the mechanical act of implementation.
- References Blade Runner: the risk isn't the tools themselves, it's what the tools reveal about the people/incentives behind them.

## 5. Toby's own additions and opinion
Interesting related work flagged:
- A large (~14,000-line) Rust paper/pipeline with extensive recommendations on AI-built research pipelines, and where the human physicist-expert should stay in the loop.
- An agentic skill that generates and validates custom Pallas GPU kernels against a JAX reference test suite — a step beyond simple "write me a test suite" prompting.
- Antony Lewis's CAMB v2 is substantially AI-written, under human supervision.
- A paper on an "astro tutor" exploring LLM use in astronomy education.

Closing opinion:
- The old rules haven't changed: no nonsense citations, no plagiarism/uncited work, no broken code, no low-quality papers. AI hasn't removed these obligations, it's just made things faster — most "AI threats" are really just laziness in disguise, fixable with a bit of extra diligence (e.g. checking citations).
- If the group's policy is simply "produce good, high-integrity work," that's most of the defence needed against AI making things worse.
- Real remaining concerns: environmental impact (more relevant elsewhere, e.g. medicine), inherent model bias from training data, uneven integrity standards across the wider research community, and strain on peer review.
- Suggestion: a **lab handbook**, extending the existing policy — covering not just *how we should do things* but *how we actually do things*, plus a "who does what" directory (something raised before and still worth doing).
- **Transparency** is probably the single most useful thing for this group specifically: the group already uses these tools more/differently than most, and being open internally about *how* — beyond ad-hoc "hey, how did you do this?" messages — would help everyone use them better, especially if access tiers or costs change. That same openness should extend outward too: being honest with other groups about how the group actually uses these tools.
