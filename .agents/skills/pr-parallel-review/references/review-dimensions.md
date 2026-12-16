# Review dimensions

## 1. Security issue

Focus on concrete vulnerabilities introduced or exposed by the diff:

- authn/authz regressions
- secrets exposure
- injection risks
- XSS
- SSRF
- path traversal
- insecure redirects
- unsafe deserialization
- missing validation at trust boundaries
- sensitive data leakage

Reject vague best-practice advice. Prefer exploitability and impact.

## 2. Code quality

Focus on reviewability and engineering quality problems:

- unnecessary complexity
- weak naming or structure that obscures intent
- duplication introduced by the PR
- over-abstraction or under-abstraction
- dead branches or inconsistent patterns
- error handling that is hard to reason about

Ignore pure style preferences unless they materially hurt clarity, or unless the user explicitly asked for taste/style/tone review. For visible site changes under that explicit request, follow the writing/design routing in `AGENTS.md` and the repo-local `site-taste-audit` skill.

## 3. Bugs

Focus on correctness and behavioral regressions:

- broken control flow
- wrong assumptions about nullability or data shape
- off-by-one or boundary handling
- missed error states
- invalid state transitions
- mismatches between caller and callee expectations

Prefer issues that can be tied to specific paths in the changed code.

## 4. Race

Interpret `Race` as race conditions and ordering hazards:

- async ordering bugs
- shared mutable state
- stale closure/state usage
- duplicate in-flight requests
- cache invalidation timing
- non-atomic read/modify/write behavior
- build-time or runtime concurrency hazards

Mark items clearly as confirmed or plausible.

## 5. Test flakiness

Focus on test nondeterminism and patterns that create flaky tests:

- timing-dependent assertions
- reliance on real clocks or random values
- order dependence
- shared mutable fixtures
- environment leakage
- network or filesystem assumptions
- async tests that do not fully await stabilization

If the PR changes production code in a way that is likely to destabilize tests, report that too.

## 6. Maintainability of the code

Focus on change cost over time:

- tightly coupled code paths
- hidden assumptions
- long functions or mixed concerns
- difficult extension points
- unclear ownership boundaries
- missing local documentation where logic is non-obvious
- changes that make future refactors riskier

Keep this distinct from code quality by emphasizing long-term evolution cost.
