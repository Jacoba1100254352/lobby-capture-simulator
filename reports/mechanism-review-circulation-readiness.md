# Mechanism-Review Circulation Readiness

The automated checks cover the unreleased switching revision. The release date and generation stamp below identify the preceding repository checkpoint. This audit is not a DOI record, not a human scholarly signoff and not a calibrated policy-effect clearance. The author retains decisions on circulation, deposit and submission.

## Summary

- Generated at: `2026-06-19T00:00:00Z`
- Release tag: `paper-publication-readiness-2026-06-19-r208`
- Release date: `2026-06-19`
- Status: `ready_for_mechanism_review`
- Blocked gates: `0`
- Boundary: calibrated policy-effect claims remain blocked unless causal targets and source-panel upgrades clear.
- Boundary: final journal-submission claims remain uncleared unless DOI deposit, human read-through signoff, and same-day external checklist evidence are recorded.
- Mechanism-review condition: all automated artifact, build, packaging, and claim-boundary checks represented here are passing.

## Gate Summary

| Gate | Status | Evidence | Next action |
| --- | --- | --- | --- |
| review-posture | ready | overall=ready_for_mechanism_review; mechanism=ready; empiricalBridge=bounded; calibratedPolicy=blocked | Circulate only as a mechanism-model review bundle with a bounded empirical bridge. |
| automated-artifact-build-and-package-gates | ready | submissionGates=ready; wileyBlocked=0; blindedNotReady=0; reggovBlocked=0 | Rerun make paper-artifacts-check after any source, paper, package, or readiness edit. |
| package-surfaces | ready | missing=none; corrupt=none; doiPackage=ready | Keep the Wiley submission ZIP, blinded review ZIP, and DOI handoff ZIP buildable and inspectable. |
| calibrated-policy-claim-boundary | ready | submissionCalibrated=blocked; dependency=not_cleared; causalTargets=10; policyClaimStatuses={'not_cleared': 10}; blocksPolicySimulation=10 | Do not strengthen calibrated policy-effect language until causal targets and source-panel upgrades clear. |
| candidate-source-product-boundary | ready | candidateLeakageFailures=0; sourceProductGates={'schema_gate_ready': 2, 'candidate_only_blocked': 2}; readyToEstimateTargets=0 | Keep candidate-only source products marked until manual adjudication promotes reviewed rows. |
| reviewer-risk-boundary | ready | overall=bounded_for_mechanism_review; blockedRisks=0; emptyFields=0 | Keep reviewer-facing objections mapped to evidence, claim boundaries, and unresolved actions. |
| final-readthrough-evidence-boundary | ready | statusCounts={'automated_support_present': 11, 'external_manual_required': 2, 'manual_review_required': 1, 'manual_required': 1}; overall=manual_required; blocked=0 | Use the automated evidence packet for human read-through; do not treat it as signoff. |
| final-journal-submission-boundary | ready | submissionFinal=manual_required; doiFinal=manual_required; doiRecord=manual_required; humanReadthrough=manual_required; liveAuthorPage=manual_required | Leave final journal submission uncleared until DOI, human signoff, and same-day live author-page evidence are recorded. |
| overall-mechanism-review-circulation | ready_for_mechanism_review | checkedGates=8; blocked=0 | Circulate the package as a mechanism-review bundle only; calibrated policy-effect and final journal-submission claims remain outside the cleared posture. |

## Use

Use this report after `make paper-artifacts-check` as the compact release-control surface for mechanism-review circulation. A `ready_for_mechanism_review` overall status means the local bundle is suitable for mechanism-model review under the stated evidence boundaries. It does not mean a journal submission is final, a DOI has been minted, or real-world calibrated reform effects have been estimated.
