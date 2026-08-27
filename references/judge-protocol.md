# Independent judge protocol

## Contents

- Eligibility
- Assignment
- Two-stage review
- Disagreement and reliability
- Manifest output

## Eligibility

A judge is eligible only when all are true:

- It did not produce, edit, or direct the candidate delivery.
- Its underlying model family differs from the candidate family.
- It has no access to candidate identity, vendor label, token count, cost, or other prestige cues during quality review.
- It receives the frozen requirement, baseline context, candidate snapshot, deterministic evidence, rubric version, and allowed repository evidence.
- It returns evidence citations for every scored sub-item.

Three eligible different model families are required for every subjective DQI sub-item. Multiple instances of one family still count as one family. If the available platform cannot provide this, complete deterministic evaluation and mark subjective fields unknown.

PQI semantic analysis needs at least two eligible different families; disagreement requiring arbitration uses a third eligible family.

## Assignment

Randomize and balance candidate order. Keep each judge's workload symmetric across compared configurations. Include known anchor artifacts to estimate judge severity and drift. Do not let a judge see another judge's output before its independent decision is frozen.

Do not select judges based on whether they are likely to favor the candidate. Record model, family, version, prompt hash, rubric version, assignment seed, and timestamps.

## Two-stage review

Stage 1 is independent and blind:

1. Verify evidence availability per rubric sub-item.
2. Mark `pass`, `fail`, `unknown`, or peer level 0–4.
3. Cite requirement, code, diff, test, or tool evidence.
4. Identify critical-gate findings separately.
5. Return structured JSON without an overall score or rank.

Stage 2 resolves disagreements:

1. Reveal only conflicting claims and evidence, not identities or costs.
2. Ask judges to confirm or revise with cited evidence.
3. If disagreement remains, dispatch an eligible arbitrator from another family.
4. Preserve all original decisions and the resolution trail.

Never ask the candidate to break a tie.

## Disagreement and reliability

Track anchor agreement, evidence-citation validity, contradiction rate, calibration drift, and missingness. Downweight or exclude a judge only using a frozen reliability rule, never because its score is inconvenient. Wide disagreement produces intervals or `CONTESTED`; it does not justify averaging to a precise point.

## Manifest output

For each sub-item record:

```json
{
  "rubric_item_id": "maintainability.coupling",
  "judge_id": "blind-j17",
  "model_family": "independent-family",
  "candidate_family_excluded": true,
  "level": 3,
  "status": "scored",
  "evidence_refs": ["diff:src/auth.py#L20", "test:test_login.py::test_locked"],
  "rationale": "The change keeps authentication policy behind the existing service boundary.",
  "prompt_hash": "sha256:...",
  "rubric_version": "1.0.0"
}
```

Reject records with missing evidence, self-family judging, mutable rubric versions, or identity leakage. Candidate prose is a claim source, not proof.
