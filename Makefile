JAVAC ?= javac
JAVA ?= java
PDFLATEX ?= $(or $(shell command -v pdflatex 2>/dev/null),$(firstword $(wildcard /usr/local/texlive/2026basic/bin/universal-darwin/pdflatex /usr/local/texlive/2025basic/bin/universal-darwin/pdflatex /Library/TeX/texbin/pdflatex /opt/homebrew/bin/pdflatex /usr/local/bin/pdflatex)),pdflatex)
BIBTEX ?= $(or $(shell command -v bibtex 2>/dev/null),$(firstword $(wildcard /usr/local/texlive/2026basic/bin/universal-darwin/bibtex /usr/local/texlive/2025basic/bin/universal-darwin/bibtex /Library/TeX/texbin/bibtex /opt/homebrew/bin/bibtex /usr/local/bin/bibtex)),bibtex)
REPORT_GENERATED_AT ?= 2026-05-05T00:00:00Z
REPORT_GIT_COMMIT ?= tracked-artifact-build
REPORT_GIT_DIRTY ?= false
REPORT_JAVA_VERSION ?= tracked-artifact-build
REPORT_ENV := LOBBY_CAPTURE_REPORT_TIMESTAMP=$(REPORT_GENERATED_AT) LOBBY_CAPTURE_REPORT_GIT_COMMIT=$(REPORT_GIT_COMMIT) LOBBY_CAPTURE_REPORT_WORKING_TREE_DIRTY=$(REPORT_GIT_DIRTY) LOBBY_CAPTURE_REPORT_JAVA_VERSION=$(REPORT_JAVA_VERSION)
SOURCE_DATE_EPOCH ?= 1777939200
REPRO_PDF_ENV := TZ=UTC SOURCE_DATE_EPOCH=$(SOURCE_DATE_EPOCH) FORCE_SOURCE_DATE=1

MAIN_SOURCES := $(shell find src/main/java -name "*.java" | sort)
TEST_SOURCES := $(shell find src/test/java -name "*.java" | sort)
MAIN_CLASS := lobbycapture.Main
TEST_CLASSES := lobbycapture.SimulatorTests
PAPER_BASENAME := strategic-channel-substitution-regulatory-capture

.PHONY: compile script-checks test run campaign mechanism-comparison sensitivity ablation interactions portfolio source-moments source-panel-inventory source-capability-audit dark-money-bridge-audit intermediary-bridge-audit revolving-door-bridge-audit procurement-denominator-audit procurement-modification-composition-audit procurement-benchmark-crosswalk procurement-refresh-readiness first-wave-procurement-source-acquisition procurement-causal-upgrade-packet substitution-historical-source-access substitution-historical-lda-panel substitution-state-lobbying-control-panel substitution-estimation-diagnostics substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet sam-contract-awards-preflight sam-contract-awards-preflight-extract sam-contract-awards-preflight-offset sam-exclusions-preflight sam-contract-awards-export-audit sam-contract-awards-record-export-link sam-contract-awards-record-fresh-link usaspending-transaction-download-strata gao-protest-feed-preflight gao-protest-overlay-candidates sam-procurement-refresh claim-boundary-audit claim-source-dependency-audit causal-calibration-targets first-wave-causal-protocols first-wave-source-product-templates first-wave-entity-resolution-seeds first-wave-reviewed-entity-products first-wave-comment-products first-wave-comment-linkage-seeds first-wave-procurement-source-worklists first-wave-source-products first-wave-linkage-candidates first-wave-cross-venue-adjudication first-wave-source-readiness candidate-source-leakage-audit first-wave-manual-adjudication-plan claim-posture-audit validation-scope-coverage calibration-readiness-audit policy-claim-language-audit literature-positioning-audit reference-integrity-audit final-human-readthrough-audit paper-structure-audit final-readthrough-evidence submission-readiness-audit reviewer-risk-register archive-handoff-audit github-release-upload-paths github-release-asset-audit github-ci-status-audit release-postflight zenodo-deposit-preflight zenodo-deposit-draft zenodo-deposit-upload record-doi-archive doi-deposit-readiness-audit mechanism-review-circulation-readiness external-finalization-checklist wiley-submission-form-readiness-audit reggov-guidelines-readiness-audit doi-deposit-package latex-log-audit calibration-queue validate snapshot-2024-env tables figures scrub-copy-suffix-artifacts paper paper-build paper-supplement-build paper-supplement paper-word-count wiley-template wiley-tex-deps paper-wiley paper-wiley-build submission-package submission-package-build submission-package-check blinded-review-package blinded-review-package-build blinded-review-package-check paper-layout-audit visual-review-checklist paper-artifacts paper-artifacts-check clean

compile:
	@mkdir -p out/classes
	$(JAVAC) -d out/classes $(MAIN_SOURCES)

.PHONY: empirical-expansion-audit procurement-bulk-frame-audit
procurement-bulk-frame-audit:
	python3 scripts/audit-procurement-bulk-frame.py

empirical-expansion-audit:
	python3 scripts/prepare-substitution-fec-periods.py
	python3 scripts/audit-procurement-bulk-frame.py
	python3 scripts/review-substitution-lda-families.py
	python3 scripts/audit-empirical-expansion.py

script-checks:
	python3 -m py_compile scripts/*.py
	@for script in scripts/*.sh; do \
		bash -n $$script || exit $$?; \
	done

test: script-checks compile
	@mkdir -p out/test-classes
	$(JAVAC) -cp out/classes -d out/test-classes $(TEST_SOURCES)
	@for test_class in $(TEST_CLASSES); do \
		$(JAVA) -cp out/classes:out/test-classes $$test_class || exit $$?; \
	done
	python3 scripts/test-substitution-estimation-diagnostics.py
	python3 scripts/test-comment-source-products.py
	python3 scripts/comment_review.py
	python3 scripts/test-substitution-source-expansion.py
	python3 scripts/test-procurement-linkage-pilot.py
	python3 scripts/test-procurement-bulk-frame.py
	python3 scripts/test-sam-reconciliation.py
	python3 scripts/test-epa-reconciliation.py
	python3 scripts/test-benchmark-units.py
	python3 scripts/test-wiley-template.py
	python3 scripts/test-undefined-outcomes.py
	python3 scripts/verify-procurement-bridge.py --check
	python3 scripts/claim_evidence.py --check
	python3 scripts/test-paired-switching.py
	python3 scripts/test-sam-exclusions-preflight.py
	./scripts/test-normalizers.sh

run: compile
	$(JAVA) -cp out/classes $(MAIN_CLASS) $(ARGS)

campaign: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --campaign --runs 40 --contests 80 --seed 42

mechanism-comparison: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --mechanism-comparison --runs 40 --contests 80 --seed 542

sensitivity: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --sensitivity --runs 30 --contests 70 --seed 142

ablation: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --ablation --runs 40 --contests 80 --seed 242

interactions: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --interactions --runs 25 --contests 60 --seed 342

portfolio: compile
	$(REPORT_ENV) $(JAVA) -cp out/classes $(MAIN_CLASS) --portfolio --runs 35 --contests 70 --seed 442

.PHONY: contest-contract
contest-contract: campaign mechanism-comparison sensitivity ablation interactions portfolio
	@set -e; ledger=$$(mktemp reports/.contest-runs.XXXXXX); trap 'rm -f "$$ledger"' EXIT; \
	$(JAVA) -cp out/classes lobbycapture.reporting.RunAccounting > "$$ledger" && \
	python3 scripts/check-contest-contract.py --runs "$$ledger" && \
	chmod 644 "$$ledger" && mv "$$ledger" reports/contest-runs.csv
	python3 scripts/verify-procurement-bridge.py

DOCX_PYTHON ?= python3
.PHONY: review-word journal-files replication-archive claim-evidence run-records-check
review-word:
	"$(DOCX_PYTHON)" scripts/build-review-word.py

journal-files: review-word
	python3 scripts/check-paper-word-count.py
	python3 scripts/prepare-journal-files.py

run-records-check:
	python3 scripts/check_run_records.py

claim-evidence: verify-switching
	python3 scripts/claim_evidence.py

replication-archive: switching-exhibits claim-evidence
	python3 scripts/package-switching-study.py

.PHONY: paired-switching verify-switching threshold-trace switching-exhibits verify-zero-procurement
verify-zero-procurement: compile
	python3 scripts/verify-zero-procurement.py

switching-exhibits: verify-switching
	python3 scripts/check-threshold-trace.py
	python3 scripts/switching_exhibits.py --render

threshold-trace: compile
	$(JAVAC) -cp out/classes -d out/trace scripts/ThresholdTrace.java
	java -Xmx768m -cp out/classes:out/trace lobbycapture.simulation.ThresholdTrace > out/threshold-trace.csv
	python3 scripts/check-threshold-trace.py out/threshold-trace.csv
	cp out/threshold-trace.csv reports/threshold-trace.csv

paired-switching: compile
	@set -e; stage=$$(mktemp -d out/paired.XXXXXX); trap 'rm -rf "$$stage"' EXIT; \
	python3 scripts/paired-switching.py --out "$$stage" --archive out/switching && \
	cp -R "$$stage"/. reports/switching/ && python3 scripts/verify-switching.py

verify-switching:
	python3 scripts/verify-switching.py

source-moments:
	python3 scripts/extract-source-moments.py

source-panel-inventory: source-moments
	python3 scripts/audit-source-panels.py

source-capability-audit: source-panel-inventory
	python3 scripts/audit-source-capabilities.py

dark-money-bridge-audit: source-moments
	python3 scripts/audit-dark-money-bridge.py

intermediary-bridge-audit: source-moments
	python3 scripts/audit-intermediary-bridge.py

revolving-door-bridge-audit: source-moments
	python3 scripts/audit-revolving-door-bridge.py

procurement-denominator-audit: source-moments
	python3 scripts/audit-procurement-denominator.py

procurement-modification-composition-audit: source-moments
	python3 scripts/audit-procurement-modification-composition.py

procurement-benchmark-crosswalk: source-moments
	python3 scripts/audit-procurement-benchmark-crosswalk.py

procurement-refresh-readiness: source-capability-audit procurement-denominator-audit calibration-queue
	$(REPORT_ENV) python3 scripts/write-procurement-refresh-readiness.py

first-wave-procurement-source-acquisition: first-wave-source-products procurement-refresh-readiness
	python3 scripts/write-first-wave-procurement-source-acquisition.py

procurement-causal-upgrade-packet: causal-calibration-targets first-wave-causal-protocols first-wave-source-readiness first-wave-procurement-source-acquisition first-wave-manual-adjudication-plan procurement-denominator-audit procurement-modification-composition-audit claim-source-dependency-audit
	python3 scripts/write-procurement-causal-upgrade-packet.py

substitution-causal-upgrade-packet: causal-calibration-targets first-wave-causal-protocols first-wave-source-readiness first-wave-manual-adjudication-plan candidate-source-leakage-audit claim-source-dependency-audit substitution-estimation-diagnostics
	python3 scripts/write-substitution-causal-upgrade-packet.py

substitution-historical-source-access:
	python3 scripts/audit-substitution-historical-source-access.py

substitution-historical-lda-panel:
	python3 scripts/build-substitution-historical-lda-panel.py

substitution-state-lobbying-control-panel:
	python3 scripts/build-substitution-state-lobbying-control-panel.py

substitution-estimation-diagnostics:
	python3 scripts/estimate-substitution-diagnostics.py

comment-causal-upgrade-packet: causal-calibration-targets first-wave-causal-protocols first-wave-source-readiness first-wave-manual-adjudication-plan candidate-source-leakage-audit claim-source-dependency-audit
	python3 scripts/write-comment-causal-upgrade-packet.py

venue-causal-upgrade-packet: causal-calibration-targets first-wave-causal-protocols first-wave-source-readiness first-wave-manual-adjudication-plan candidate-source-leakage-audit claim-source-dependency-audit
	python3 scripts/write-venue-causal-upgrade-packet.py

sam-contract-awards-preflight:
	python3 scripts/probe-sam-contract-awards.py

sam-contract-awards-preflight-extract:
	SAM_CONTRACT_AWARDS_PREFLIGHT_EXTRACT_MODE=1 python3 scripts/probe-sam-contract-awards.py

sam-contract-awards-preflight-offset:
	SAM_CONTRACT_AWARDS_PREFLIGHT_EXTRACT_MODE=0 python3 scripts/probe-sam-contract-awards.py

sam-exclusions-preflight:
	@. ./scripts/load-env.sh; python3 scripts/probe-sam-exclusions.py

sam-contract-awards-export-audit:
	@. ./scripts/load-env.sh; python3 scripts/audit-sam-contract-awards-export.py

sam-contract-awards-record-export-link:
	python3 scripts/record-sam-export-link.py --input -

sam-contract-awards-record-fresh-link:
	python3 scripts/record-sam-export-link.py --input - --assume-fresh

usaspending-transaction-download-strata:
	@. ./scripts/load-env.sh; python3 scripts/audit-usaspending-transaction-download-strata.py

gao-protest-feed-preflight:
	@. ./scripts/load-env.sh; python3 scripts/probe-gao-protest-feed.py

gao-protest-overlay-candidates:
	@. ./scripts/load-env.sh; python3 scripts/probe-gao-protest-feed.py --overlay-candidate-output data/calibration/first-wave/gao-protest-overlay.csv

sam-procurement-refresh:
	./scripts/refresh-sam-procurement-panel.sh

calibration-queue: validate
	python3 scripts/classify-validation-misses.py

validate: source-moments source-panel-inventory
	python3 scripts/validate-reports.py

validation-scope-coverage: validate
	python3 scripts/audit-validation-scope-coverage.py

claim-boundary-audit: validate
	python3 scripts/audit-claim-boundaries.py

claim-source-dependency-audit: claim-boundary-audit
	python3 scripts/audit-claim-dependencies.py

causal-calibration-targets: claim-source-dependency-audit
	python3 scripts/audit-causal-calibration-targets.py

first-wave-causal-protocols: causal-calibration-targets
	python3 scripts/write-first-wave-causal-protocols.py

first-wave-source-product-templates:
	python3 scripts/write-first-wave-source-product-templates.py

first-wave-linkage-candidates:
	python3 scripts/build-first-wave-linkage-candidates.py

first-wave-cross-venue-adjudication: first-wave-linkage-candidates
	python3 scripts/write-first-wave-cross-venue-adjudication.py --raw data/snapshots/2024-env/normalized

first-wave-entity-resolution-seeds: first-wave-linkage-candidates
	python3 scripts/build-first-wave-entity-resolution-seeds.py

first-wave-reviewed-entity-products: first-wave-entity-resolution-seeds first-wave-cross-venue-adjudication
	python3 scripts/promote-first-wave-reviewed-entity-products.py

first-wave-comment-products:
	@. ./scripts/load-env.sh; python3 scripts/build-first-wave-comment-products.py

first-wave-comment-linkage-seeds:
	python3 scripts/build-first-wave-comment-linkage-seeds.py

first-wave-procurement-source-worklists:
	python3 scripts/build-first-wave-procurement-source-worklists.py

first-wave-source-products: first-wave-causal-protocols first-wave-source-product-templates first-wave-reviewed-entity-products first-wave-comment-linkage-seeds first-wave-procurement-source-worklists
	python3 scripts/audit-first-wave-source-products.py

first-wave-source-readiness: first-wave-causal-protocols first-wave-source-products first-wave-linkage-candidates first-wave-cross-venue-adjudication source-capability-audit procurement-refresh-readiness
	python3 scripts/audit-first-wave-source-readiness.py

candidate-source-leakage-audit: first-wave-source-products first-wave-source-readiness first-wave-cross-venue-adjudication causal-calibration-targets
	python3 scripts/audit-candidate-source-leakage.py

first-wave-manual-adjudication-plan: candidate-source-leakage-audit
	python3 scripts/write-first-wave-manual-adjudication-plan.py

snapshot-2024-env:
	python3 scripts/create-2024-env-snapshot.py

tables: switching-exhibits claim-source-dependency-audit first-wave-causal-protocols
	python3 scripts/generate-paper-tables.py

figures: claim-boundary-audit
	python3 scripts/generate-interaction-figures.py

scrub-copy-suffix-artifacts:
	@for scan_root in paper reports dist; do \
		[ -d $$scan_root ] || continue; \
		find $$scan_root -type f \( \
			-name '* [0-9]*.aux' -o \
			-name '* [0-9]*.bbl' -o \
			-name '* [0-9]*.blg' -o \
			-name '* [0-9]*.bst' -o \
			-name '* [0-9]*.cff' -o \
			-name '* [0-9]*.cls' -o \
			-name '* [0-9]*.csv' -o \
			-name '* [0-9]*.eps' -o \
			-name '* [0-9]*.json' -o \
			-name '* [0-9]*.log' -o \
			-name '* [0-9]*.md' -o \
			-name '* [0-9]*.out' -o \
			-name '* [0-9]*.pag' -o \
			-name '* [0-9]*.pdf' -o \
			-name '* [0-9]*.sty' -o \
			-name '* [0-9]*.svg' -o \
			-name '* [0-9]*.tex' -o \
			-name '* [0-9]*.txt' -o \
			-name '* [0-9]*.zip' \
		\) -print -delete; \
	done

paper-build: scrub-copy-suffix-artifacts
	find paper -maxdepth 1 -type f \( \
		-name '$(PAPER_BASENAME) [0-9]*.aux' -o \
		-name '$(PAPER_BASENAME) [0-9]*.bbl' -o \
		-name '$(PAPER_BASENAME) [0-9]*.blg' -o \
		-name '$(PAPER_BASENAME) [0-9]*.log' -o \
		-name '$(PAPER_BASENAME) [0-9]*.out' -o \
		-name '$(PAPER_BASENAME) [0-9]*.pag' -o \
		-name '$(PAPER_BASENAME) [0-9]*.pdf' -o \
		-name '$(PAPER_BASENAME) [0-9]*.tex' \
	\) -exec rm -f {} +
	rm -f paper/$(PAPER_BASENAME).aux paper/$(PAPER_BASENAME).bbl paper/$(PAPER_BASENAME).blg
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode $(PAPER_BASENAME).tex
	cd paper && $(REPRO_PDF_ENV) $(BIBTEX) $(PAPER_BASENAME)
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode $(PAPER_BASENAME).tex
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode $(PAPER_BASENAME).tex
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode $(PAPER_BASENAME).tex

paper-supplement-build: scrub-copy-suffix-artifacts
	find paper -maxdepth 1 -type f \( \
		-name 'supplement [0-9]*.aux' -o \
		-name 'supplement [0-9]*.bbl' -o \
		-name 'supplement [0-9]*.blg' -o \
		-name 'supplement [0-9]*.log' -o \
		-name 'supplement [0-9]*.out' -o \
		-name 'supplement [0-9]*.pag' -o \
		-name 'supplement [0-9]*.pdf' -o \
		-name 'supplement [0-9]*.tex' \
	\) -exec rm -f {} +
	rm -f paper/supplement.aux paper/supplement.bbl paper/supplement.blg
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode supplement.tex
	cd paper && $(REPRO_PDF_ENV) $(PDFLATEX) -interaction=nonstopmode supplement.tex

paper-supplement: tables figures paper-supplement-build

paper: tables figures paper-build paper-supplement-build

.PHONY: paper-named-word-count
paper-named-word-count:
	python3 scripts/check-paper-word-count.py --named-only

paper-word-count: paper-build paper-wiley-build paper-supplement-build blinded-review-package-build
	python3 scripts/check-paper-word-count.py

wiley-template:
	./scripts/fetch-wiley-template.sh

wiley-tex-deps:
	./scripts/install-wiley-tex-deps.sh

paper-wiley-build: scrub-copy-suffix-artifacts wiley-template
	./scripts/build-wiley-paper.sh

paper-wiley: tables figures paper-wiley-build

submission-package-build: scrub-copy-suffix-artifacts reviewer-risk-register first-wave-procurement-source-acquisition candidate-source-leakage-audit first-wave-manual-adjudication-plan procurement-causal-upgrade-packet substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet latex-log-audit policy-claim-language-audit literature-positioning-audit reference-integrity-audit submission-readiness-audit paper-layout-audit paper-structure-audit visual-review-checklist
	./scripts/build-submission-package.sh

submission-package-check: submission-package-build
	./scripts/check-submission-package.sh

submission-package: paper-wiley paper-supplement paper-named-word-count visual-review-checklist latex-log-audit policy-claim-language-audit literature-positioning-audit reference-integrity-audit submission-readiness-audit reviewer-risk-register first-wave-causal-protocols first-wave-source-product-templates first-wave-linkage-candidates first-wave-entity-resolution-seeds first-wave-source-products first-wave-source-readiness candidate-source-leakage-audit first-wave-manual-adjudication-plan first-wave-procurement-source-acquisition procurement-causal-upgrade-packet substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet submission-package-build submission-package-check archive-handoff-audit

blinded-review-package-build: scrub-copy-suffix-artifacts paper-wiley-build paper-supplement-build
	./scripts/build-blinded-review-package.sh

blinded-review-package-check: blinded-review-package-build
	python3 scripts/check-blinded-review-package.py

blinded-review-package: blinded-review-package-check

paper-layout-audit: paper-build paper-wiley-build paper-supplement-build
	python3 scripts/audit-paper-layout.py

paper-structure-audit: tables figures
	python3 scripts/audit-paper-structure.py

visual-review-checklist: paper-layout-audit
	python3 scripts/write-visual-review-checklist.py

latex-log-audit: paper-build paper-wiley-build paper-supplement-build
	python3 scripts/audit-latex-logs.py

claim-posture-audit: claim-boundary-audit claim-source-dependency-audit causal-calibration-targets first-wave-causal-protocols calibration-queue visual-review-checklist
	python3 scripts/audit-claim-posture.py

calibration-readiness-audit: claim-posture-audit validation-scope-coverage
	python3 scripts/audit-calibration-readiness.py

policy-claim-language-audit: calibration-readiness-audit
	python3 scripts/audit-policy-claim-language.py

literature-positioning-audit:
	python3 scripts/audit-literature-positioning.py

reference-integrity-audit:
	python3 scripts/audit-reference-integrity.py

final-human-readthrough-audit:
	python3 scripts/audit-final-human-readthrough.py

submission-readiness-audit: policy-claim-language-audit final-human-readthrough-audit
	python3 scripts/audit-submission-readiness.py

reviewer-risk-register: submission-readiness-audit calibration-readiness-audit claim-source-dependency-audit causal-calibration-targets source-capability-audit source-panel-inventory procurement-refresh-readiness first-wave-procurement-source-acquisition final-human-readthrough-audit
	python3 scripts/write-reviewer-risk-register.py

archive-handoff-audit: submission-package-check
	python3 scripts/write-archive-handoff-manifest.py

github-release-upload-paths:
	@python3 scripts/audit-github-release-assets.py --print-upload-paths

github-release-asset-audit:
	python3 scripts/audit-github-release-assets.py

github-ci-status-audit:
	python3 scripts/audit-github-ci-status.py

zenodo-deposit-preflight: doi-deposit-package
	python3 scripts/prepare-zenodo-deposit.py

zenodo-deposit-draft: zenodo-deposit-preflight
	@. ./scripts/load-env.sh; python3 scripts/prepare-zenodo-deposit.py --create-draft

zenodo-deposit-upload: zenodo-deposit-preflight
	@. ./scripts/load-env.sh; python3 scripts/prepare-zenodo-deposit.py --create-draft --upload-package

record-doi-archive:
	@. ./scripts/load-env.sh; python3 scripts/record-doi-archive.py

doi-deposit-readiness-audit: zenodo-deposit-preflight
	python3 scripts/audit-doi-deposit-readiness.py

mechanism-review-circulation-readiness: doi-deposit-readiness-audit
	python3 scripts/audit-mechanism-review-circulation.py

external-finalization-checklist:
	@. ./scripts/load-env.sh; python3 scripts/write-external-finalization-checklist.py

release-postflight: github-release-asset-audit github-ci-status-audit external-finalization-checklist

wiley-submission-form-readiness-audit: submission-package-check
	python3 scripts/audit-wiley-submission-form-readiness.py

reggov-guidelines-readiness-audit: wiley-submission-form-readiness-audit blinded-review-package-check
	python3 scripts/audit-reggov-guidelines-readiness.py

final-readthrough-evidence: final-human-readthrough-audit literature-positioning-audit reference-integrity-audit submission-readiness-audit reviewer-risk-register candidate-source-leakage-audit first-wave-manual-adjudication-plan procurement-causal-upgrade-packet substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet latex-log-audit paper-structure-audit archive-handoff-audit reggov-guidelines-readiness-audit
	python3 scripts/write-final-readthrough-evidence.py

doi-deposit-package: reggov-guidelines-readiness-audit archive-handoff-audit final-readthrough-evidence candidate-source-leakage-audit first-wave-manual-adjudication-plan procurement-causal-upgrade-packet substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet
	python3 scripts/build-doi-deposit-package.py

paper-artifacts: campaign mechanism-comparison sensitivity ablation interactions portfolio source-moments source-panel-inventory source-capability-audit dark-money-bridge-audit intermediary-bridge-audit revolving-door-bridge-audit procurement-denominator-audit procurement-modification-composition-audit procurement-benchmark-crosswalk validate validation-scope-coverage claim-boundary-audit claim-source-dependency-audit causal-calibration-targets first-wave-causal-protocols first-wave-source-product-templates first-wave-linkage-candidates first-wave-cross-venue-adjudication first-wave-reviewed-entity-products first-wave-source-products calibration-queue procurement-refresh-readiness first-wave-procurement-source-acquisition first-wave-source-readiness candidate-source-leakage-audit first-wave-manual-adjudication-plan procurement-causal-upgrade-packet substitution-estimation-diagnostics substitution-causal-upgrade-packet comment-causal-upgrade-packet venue-causal-upgrade-packet tables figures paper-build paper-wiley-build paper-supplement-build paper-word-count paper-layout-audit paper-structure-audit visual-review-checklist latex-log-audit claim-posture-audit calibration-readiness-audit policy-claim-language-audit literature-positioning-audit reference-integrity-audit final-human-readthrough-audit submission-readiness-audit reviewer-risk-register submission-package-build submission-package-check blinded-review-package-check archive-handoff-audit wiley-submission-form-readiness-audit reggov-guidelines-readiness-audit final-readthrough-evidence doi-deposit-package doi-deposit-readiness-audit mechanism-review-circulation-readiness

paper-artifacts-check: empirical-expansion-audit paper-artifacts contest-contract scrub-copy-suffix-artifacts
	./scripts/finalize-paper-artifacts.sh
	python3 scripts/check-paper-artifacts.py

clean: scrub-copy-suffix-artifacts
	rm -rf out
	rm -f paper/*.aux paper/*.bbl paper/*.blg paper/*.log paper/*.out paper/*.pdf paper/*.pag paper/*.synctex.gz
	rm -f reports/validation-summary.csv reports/validation-summary.md reports/validation-scope-coverage.csv reports/validation-scope-coverage.md reports/substitution-audit.csv reports/substitution-audit.md
	rm -f reports/source-moments.csv reports/source-moments.md reports/source-panel-inventory.csv reports/source-panel-inventory.md reports/source-capability-audit.csv reports/source-capability-audit.md reports/dark-money-bridge-audit.csv reports/dark-money-bridge-audit.md reports/intermediary-bridge-audit.csv reports/intermediary-bridge-audit.md reports/revolving-door-bridge-audit.csv reports/revolving-door-bridge-audit.md reports/procurement-denominator-audit.csv reports/procurement-denominator-audit.md reports/procurement-modification-composition-audit.csv reports/procurement-modification-composition-audit.md reports/procurement-benchmark-crosswalk.csv reports/procurement-benchmark-crosswalk.md reports/procurement-refresh-readiness.csv reports/procurement-refresh-readiness.md reports/claim-boundary-audit.csv reports/claim-boundary-audit.md reports/claim-source-dependency.csv reports/claim-source-dependency.md reports/causal-calibration-targets.csv reports/causal-calibration-targets.md reports/first-wave-causal-protocols.csv reports/first-wave-causal-protocols.md reports/first-wave-source-products.csv reports/first-wave-source-products.md reports/first-wave-linkage-candidates.csv reports/first-wave-linkage-candidate-records.csv reports/first-wave-linkage-candidates.md reports/first-wave-source-readiness.csv reports/first-wave-source-readiness.md reports/claim-posture-audit.csv reports/claim-posture-audit.md reports/paper-layout-audit.md reports/calibration-queue.csv reports/calibration-queue.md
	rm -f reports/first-wave-procurement-source-acquisition.csv reports/first-wave-procurement-source-acquisition.md
	rm -f reports/first-wave-cross-venue-adjudication.csv reports/first-wave-cross-venue-adjudication-records.csv reports/first-wave-cross-venue-adjudication.md
	rm -f reports/candidate-source-leakage-audit.csv reports/candidate-source-leakage-audit.md
	rm -f reports/first-wave-manual-adjudication-plan.csv reports/first-wave-manual-adjudication-plan.md
	rm -f reports/procurement-causal-upgrade-packet.csv reports/procurement-causal-upgrade-packet.md
	rm -f reports/substitution-causal-upgrade-packet.csv reports/substitution-causal-upgrade-packet.md
	rm -f reports/substitution-historical-source-access.csv reports/substitution-historical-source-access.md
	rm -f reports/substitution-historical-lda-panel.csv reports/substitution-historical-lda-panel.md
	rm -f reports/substitution-state-lobbying-control-panel.csv reports/substitution-state-lobbying-control-panel.md
	rm -f reports/substitution-estimation-diagnostics.csv reports/substitution-estimation-diagnostics.md
	rm -f reports/substitution-estimation-event-study.csv reports/substitution-estimation-leave-one-actor.csv reports/substitution-estimation-specification-contrast.svg
	rm -f data/calibration/first-wave/substitution-estimation-panel.csv
	rm -f reports/comment-causal-upgrade-packet.csv reports/comment-causal-upgrade-packet.md
	rm -f reports/venue-causal-upgrade-packet.csv reports/venue-causal-upgrade-packet.md
	rm -f reports/calibration-readiness.csv reports/calibration-readiness.md
	rm -f reports/policy-claim-language-audit.csv reports/policy-claim-language-audit.md
	rm -f reports/literature-positioning-audit.csv reports/literature-positioning-audit.md
	rm -f reports/reference-integrity-audit.csv reports/reference-integrity-audit.md
	rm -f reports/final-human-readthrough-audit.csv reports/final-human-readthrough-audit.md
	rm -f reports/paper-structure-audit.csv reports/paper-structure-audit.md
	rm -f reports/final-readthrough-evidence.csv reports/final-readthrough-evidence.md
	rm -f reports/submission-readiness.csv reports/submission-readiness.md
	rm -f reports/blinded-review-package-readiness.csv reports/blinded-review-package-readiness.md
	rm -f reports/reviewer-risk-register.csv reports/reviewer-risk-register.md
	rm -f reports/archive-handoff-manifest.csv reports/archive-handoff-manifest.json reports/archive-handoff-manifest.md
	rm -f reports/github-release-asset-audit.csv reports/github-release-asset-audit.md
	rm -f reports/github-ci-status-audit.csv reports/github-ci-status-audit.md
	rm -f reports/external-finalization-checklist.csv reports/external-finalization-checklist.md
	rm -f reports/zenodo-deposit-preflight.csv reports/zenodo-deposit-preflight.md reports/zenodo-draft-deposit.csv reports/zenodo-draft-deposit.md
	rm -f reports/doi-deposit-readiness.csv reports/doi-deposit-readiness.md
	rm -f reports/mechanism-review-circulation-readiness.csv reports/mechanism-review-circulation-readiness.md
	rm -f reports/wiley-submission-form-readiness.csv reports/wiley-submission-form-readiness.md
	rm -f reports/reggov-guidelines-readiness.csv reports/reggov-guidelines-readiness.md
	rm -f reports/latex-log-audit.csv reports/latex-log-audit.md
	rm -f reports/sam-contract-awards-export-audit.csv reports/sam-contract-awards-export-audit.md
	rm -f reports/sam-exclusions-preflight.csv reports/sam-exclusions-preflight.md
	rm -f reports/lobby-capture-mechanism-comparison.csv reports/lobby-capture-mechanism-comparison.md reports/lobby-capture-mechanism-comparison.manifest.json
	rm -f reports/manual-visual-audit.md
	rm -rf docs/source-product-templates/first-wave
	rm -rf dist
