#!/usr/bin/env sh
set -eu

tmpdir="$(mktemp -d)"
repo_root="$(pwd)"
export PYTHONPATH="$repo_root/scripts${PYTHONPATH:+:$PYTHONPATH}"
preserve_report() {
  file="$1"
  if [ -f "$file" ]; then
    mkdir -p "$tmpdir/preserved-reports"
    cp "$file" "$tmpdir/preserved-reports/$(basename "$file")"
  fi
}
restore_report() {
  file="$1"
  backup="$tmpdir/preserved-reports/$(basename "$file")"
  if [ -f "$backup" ]; then
    cp "$backup" "$file"
  else
    rm -f "$file"
  fi
}
preserve_report reports/sam-contract-awards-export-audit.csv
preserve_report reports/sam-contract-awards-export-audit.md
cleanup() {
  restore_report reports/sam-contract-awards-export-audit.csv
  restore_report reports/sam-contract-awards-export-audit.md
  rm -rf "$tmpdir"
}
trap cleanup EXIT

mkdir -p "$tmpdir/load-env"
cat > "$tmpdir/load-env/.env" <<'ENV'
PRESET_VALUE=from_env_file
FRESH_VALUE="two words"
export EXPORTED_VALUE=from_export
SAM_CONTRACT_AWARDS_LIVE_URL=https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=example-token
INVALID-KEY=ignored
ENV
(
  cd "$tmpdir/load-env"
  LOAD_ENV_PATH="$repo_root/scripts/load-env.sh" PRESET_VALUE=from_caller sh -c '
    . "$LOAD_ENV_PATH"
    test "$PRESET_VALUE" = "from_caller"
    test "$FRESH_VALUE" = "two words"
    test "$EXPORTED_VALUE" = "from_export"
    test "$SAM_CONTRACT_AWARDS_LIVE_URL" = "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=example-token"
  '
)

cat > "$tmpdir/sam-link.env" <<'ENV'
SAM_API_KEY=fixture-private-key
SAM_CONTRACT_AWARDS_LIVE_CSV=/tmp/stale-export.csv
SAM_CONTRACT_AWARDS_LIVE_URL=https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=old-token
ENV
python3 scripts/record-sam-export-link.py \
  --env "$tmpdir/sam-link.env" \
  --url "https://api.sam.gov/contract-awards/v1/download?api_key=actual-private-key&token=fresh-token&extra=1" \
  --generated-at 2026-06-18T12:00:00Z \
  --valid-minutes 45 \
  --allow-expired >"$tmpdir/sam-link.out"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_CSV=$' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL=https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=fresh-token&extra=1$' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT=2026-06-18T12:00:00Z$' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT=2026-06-18T12:45:00Z$' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES=45$' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_RECORDED_AT=' "$tmpdir/sam-link.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=explicit_generated_at$' "$tmpdir/sam-link.env"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=explicit_generated_at' "$tmpdir/sam-link.out"
grep -q 'api_key=REDACTED' "$tmpdir/sam-link.out"
grep -q 'token=REDACTED' "$tmpdir/sam-link.out"
if grep -q 'actual-private-key\|fresh-token' "$tmpdir/sam-link.out"; then
  echo "SAM export link recorder leaked a key or token in stdout." >&2
  exit 1
fi
cat > "$tmpdir/sam-email.txt" <<'TXT'
Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=email-token
TXT
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-email.txt" \
  --generated-at 2026-06-18T13:00:00Z \
  --allow-expired >"$tmpdir/sam-email.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT=2026-06-18T13:00:00Z' "$tmpdir/sam-email.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT=2026-06-18T14:00:00Z' "$tmpdir/sam-email.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES=60' "$tmpdir/sam-email.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=explicit_generated_at' "$tmpdir/sam-email.out"
grep -q 'token=REDACTED' "$tmpdir/sam-email.out"
if grep -q 'email-token' "$tmpdir/sam-email.out"; then
  echo "SAM export link recorder leaked an email token in dry-run output." >&2
  exit 1
fi
cat > "$tmpdir/sam-email-date.txt" <<'TXT'
Date: Thu, 18 Jun 2026 01:05:45 -0400

Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=email-date-token
TXT
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-email-date.txt" \
  --allow-expired >"$tmpdir/sam-email-date.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT=2026-06-18T05:05:45Z' "$tmpdir/sam-email-date.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT=2026-06-18T06:05:45Z' "$tmpdir/sam-email-date.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=email_date_header' "$tmpdir/sam-email-date.out"
grep -q 'token=REDACTED' "$tmpdir/sam-email-date.out"
if grep -q 'email-date-token' "$tmpdir/sam-email-date.out"; then
  echo "SAM export link recorder leaked an email-date token in dry-run output." >&2
  exit 1
fi
mkdir -p "$tmpdir/causal-reports"
cat > "$tmpdir/causal-reports/claim-source-dependency.csv" <<'CSV'
claimKey,status
calibrated-policy-simulation,not_cleared
CSV
python3 scripts/audit-causal-calibration-targets.py --reports "$tmpdir/causal-reports" >/dev/null
test -s "$tmpdir/causal-reports/causal-calibration-targets.csv"
test -s "$tmpdir/causal-reports/causal-calibration-targets.md"
grep -q "allowedCurrentClaim" "$tmpdir/causal-reports/causal-calibration-targets.csv"
grep -q "barredClaim" "$tmpdir/causal-reports/causal-calibration-targets.csv"
grep -q "claimUpgradeTrigger" "$tmpdir/causal-reports/causal-calibration-targets.csv"
grep -q "The current manuscript may use this target" "$tmpdir/causal-reports/causal-calibration-targets.csv"
grep -q "Do not claim that current evidence estimates the" "$tmpdir/causal-reports/causal-calibration-targets.csv"
grep -q "Claim Boundary Matrix" "$tmpdir/causal-reports/causal-calibration-targets.md"
grep -q "Allowed current claim" "$tmpdir/causal-reports/causal-calibration-targets.md"
grep -q "Claim still barred" "$tmpdir/causal-reports/causal-calibration-targets.md"
cat > "$tmpdir/sam-multi-email.txt" <<'TXT'
Date: Thu, 18 Jun 2026 01:05:45 -0400

Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=older-token

Date: Thu, 18 Jun 2026 01:15:45 -0400

Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=newer-token
TXT
cat > "$tmpdir/sam-multi.env" <<'ENV'
SAM_API_KEY=fixture-private-key
ENV
python3 scripts/record-sam-export-link.py \
  --env "$tmpdir/sam-multi.env" \
  --input "$tmpdir/sam-multi-email.txt" \
  --allow-expired >"$tmpdir/sam-multi.out"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL=https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=newer-token$' "$tmpdir/sam-multi.env"
grep -q '^SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT=2026-06-18T05:15:45Z$' "$tmpdir/sam-multi.env"
grep -q 'SAM_CONTRACT_AWARDS_EXPORT_LINK_COUNT=2' "$tmpdir/sam-multi.out"
grep -q 'SAM_CONTRACT_AWARDS_EXPORT_LINK_SELECTION=latest dated URL; selected 2 of 2' "$tmpdir/sam-multi.out"
if grep -q 'older-token\|newer-token' "$tmpdir/sam-multi.out"; then
  echo "SAM export multi-link recorder leaked a token in stdout." >&2
  exit 1
fi
cat > "$tmpdir/sam-multi-no-date.txt" <<'TXT'
Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=first-no-date-token

Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=last-no-date-token
TXT
set +e
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-multi-no-date.txt" >"$tmpdir/sam-multi-no-date-reject.out" 2>"$tmpdir/sam-multi-no-date-reject.err"
no_date_multi_exit="$?"
set -e
if [ "$no_date_multi_exit" -ne 1 ]; then
  echo "Expected body-only multi-link SAM export recorder to fail closed without --assume-fresh, got $no_date_multi_exit." >&2
  exit 1
fi
grep -q 'ERROR: no email Date header or --generated-at timestamp was found' "$tmpdir/sam-multi-no-date-reject.err"
if grep -q 'first-no-date-token\|last-no-date-token' "$tmpdir/sam-multi-no-date-reject.out" "$tmpdir/sam-multi-no-date-reject.err"; then
  echo "SAM export multi-link no-date reject path leaked a token." >&2
  exit 1
fi
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --assume-fresh \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-multi-no-date.txt" >"$tmpdir/sam-multi-no-date.out"
grep -q 'SAM_CONTRACT_AWARDS_EXPORT_LINK_COUNT=2' "$tmpdir/sam-multi-no-date.out"
grep -q 'SAM_CONTRACT_AWARDS_EXPORT_LINK_SELECTION=last URL because no email Date headers were found; selected 2 of 2' "$tmpdir/sam-multi-no-date.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=recorded_at_fallback' "$tmpdir/sam-multi-no-date.out"
if grep -q 'first-no-date-token\|last-no-date-token' "$tmpdir/sam-multi-no-date.out"; then
  echo "SAM export multi-link no-date recorder leaked a token in dry-run output." >&2
  exit 1
fi
set +e
python3 scripts/record-sam-export-link.py \
  --env "$tmpdir/sam-expired-reject.env" \
  --input "$tmpdir/sam-email-date.txt" >"$tmpdir/sam-expired-reject.out" 2>"$tmpdir/sam-expired-reject.err"
expired_record_exit="$?"
set -e
if [ "$expired_record_exit" -ne 1 ]; then
  echo "Expected expired SAM export recorder to fail closed with exit 1, got $expired_record_exit." >&2
  exit 1
fi
test ! -f "$tmpdir/sam-expired-reject.env"
grep -q 'ERROR: this SAM.gov export link appears expired' "$tmpdir/sam-expired-reject.err"
grep -q 'Would update' "$tmpdir/sam-expired-reject.out"
grep -q 'token=REDACTED' "$tmpdir/sam-expired-reject.out"
if grep -q 'email-date-token' "$tmpdir/sam-expired-reject.out" "$tmpdir/sam-expired-reject.err"; then
  echo "Expired SAM export recorder leaked a token while rejecting stale input." >&2
  exit 1
fi
cat > "$tmpdir/sam-email-no-date.txt" <<'TXT'
Dear user,

Your file has been successfully generated and uploaded.

You can download it using the link below (valid for 60 minutes):

https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=no-date-token
TXT
set +e
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-email-no-date.txt" >"$tmpdir/sam-email-no-date-reject.out" 2>"$tmpdir/sam-email-no-date-reject.err"
no_date_email_exit="$?"
set -e
if [ "$no_date_email_exit" -ne 1 ]; then
  echo "Expected body-only SAM export recorder to fail closed without --assume-fresh, got $no_date_email_exit." >&2
  exit 1
fi
grep -q 'ERROR: no email Date header or --generated-at timestamp was found' "$tmpdir/sam-email-no-date-reject.err"
if grep -q 'no-date-token' "$tmpdir/sam-email-no-date-reject.out" "$tmpdir/sam-email-no-date-reject.err"; then
  echo "SAM export link no-date reject path leaked a token." >&2
  exit 1
fi
python3 scripts/record-sam-export-link.py \
  --dry-run \
  --assume-fresh \
  --env "$tmpdir/sam-link.env" \
  --input "$tmpdir/sam-email-no-date.txt" >"$tmpdir/sam-email-no-date.out"
grep -q 'SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE=recorded_at_fallback' "$tmpdir/sam-email-no-date.out"
grep -q 'WARNING: no email Date header or --generated-at timestamp was found' "$tmpdir/sam-email-no-date.out"
grep -q 'token=REDACTED' "$tmpdir/sam-email-no-date.out"
if grep -q 'no-date-token' "$tmpdir/sam-email-no-date.out"; then
  echo "SAM export link recorder leaked a no-date email token in dry-run output." >&2
  exit 1
fi

python3 scripts/normalize-calibration.py lda data/fixtures/normalized-lda-lobbying.csv "$tmpdir/lda.csv" >/dev/null
python3 scripts/normalize-calibration.py fec data/fixtures/normalized-fec-campaign-finance.csv "$tmpdir/fec.csv" >/dev/null
python3 scripts/normalize-calibration.py intermediary data/fixtures/normalized-intermediaries.csv "$tmpdir/intermediaries.csv" >/dev/null
python3 scripts/normalize-calibration.py usaspending-actions data/fixtures/normalized-usaspending-procurement-actions.csv "$tmpdir/usaspending-actions.csv" >/dev/null
python3 - "$tmpdir/lda.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 4, len(rows)
assert set(rows[0]) == {"client", "registrant", "issueDomain", "amount", "disclosureLag", "coveredOfficialShare"}
PY
python3 - "$tmpdir/fec.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 5, len(rows)
assert "sourceRecordId" in rows[0], rows[0]
assert "disclosureLag" in rows[0], rows[0]
PY
python3 - "$tmpdir/intermediaries.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 6, len(rows)
assert "donorDisclosure" in rows[0], rows[0]
PY
python3 - "$tmpdir/usaspending-actions.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 5, len(rows)
assert rows[1]["modificationNumber"] == "P00001", rows[1]
assert rows[1]["exPostModification"] == "true", rows[1]
PY
REGINFO_EO_MEETINGS_SOURCE_HTML=data/fixtures/source-native/reginfo-eo-meetings-results.html \
REGINFO_EO_MEETINGS_DETAIL_HTML=data/fixtures/source-native/reginfo-eo-meeting-detail.html \
REGINFO_EO_MEETINGS_MAX_ROWS=1 \
REGINFO_EO_MEETINGS_DETAIL_LIMIT=1 \
python3 scripts/fetch-source-data.py oira-meetings --output "$tmpdir/oira-meetings.csv" >/dev/null
python3 - "$tmpdir/oira-meetings.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 1, len(rows)
row = rows[0]
assert row["meetingId"] == "1456873", row
assert row["rin"] == "0906-ZA23", row
assert row["requestorClient"] == "RWC-340B", row
assert row["detailFetched"] == "True", row
assert row["clientDisclosure"] == "True", row
PY

printf 'client,amount\nA,1\n' > "$tmpdir/bad-lda.csv"
if python3 scripts/normalize-calibration.py lda "$tmpdir/bad-lda.csv" "$tmpdir/out.csv" >"$tmpdir/bad.out" 2>"$tmpdir/bad.err"; then
  echo "Expected missing-column normalization failure." >&2
  exit 1
fi
if ! grep -q "missing required fields" "$tmpdir/bad.err"; then
  echo "Missing-column failure did not explain the schema problem." >&2
  cat "$tmpdir/bad.err" >&2
  exit 1
fi

python3 scripts/generate-paper-tables.py --output "$tmpdir/tables" >/dev/null
python3 scripts/generate-interaction-figures.py --skip-pdf-conversion --output "$tmpdir/figures/interaction_tradeoffs.tex" >/dev/null
python3 scripts/extract-source-moments.py --output "$tmpdir/reports" >/dev/null
test -s "$tmpdir/tables/mechanism_comparison.tex"
test -s "$tmpdir/tables/campaign_snapshot.tex"
test -s "$tmpdir/tables/full_campaign_appendix.tex"
test -s "$tmpdir/tables/distortion_decomposition.tex"
test -s "$tmpdir/tables/sensitivity_snapshot.tex"
test -s "$tmpdir/tables/apparent_failure_ranking.tex"
test -s "$tmpdir/tables/substitution_warning_ranking.tex"
test -s "$tmpdir/tables/validation_gap_snapshot.tex"
test -s "$tmpdir/tables/ablation_snapshot.tex"
test -s "$tmpdir/tables/portfolio_snapshot.tex"
test -s "$tmpdir/figures/interaction_tradeoffs.tex"
test -s "$tmpdir/figures/model_architecture.tex"
test -s "$tmpdir/figures/substitution_warning_map.tex"
test -s "$tmpdir/figures/Figure_1_model_architecture.svg"
test -s "$tmpdir/figures/Figure_3_interaction_tradeoffs.svg"
test -s "$tmpdir/figures/Figure_5_substitution_warning_map.svg"
test -s "$tmpdir/reports/source-moments.csv"
grep -q "Generated by scripts/generate-paper-tables.py" "$tmpdir/tables/campaign_snapshot.tex"
grep -q "Generated by scripts/generate-interaction-figures.py" "$tmpdir/figures/interaction_tradeoffs.tex"
grep -q "Figure_1_model_architecture.pdf" "$tmpdir/figures/model_architecture.tex"
grep -q "Figure_3_interaction_tradeoffs.pdf" "$tmpdir/figures/interaction_tradeoffs.tex"
grep -q "Figure_5_substitution_warning_map.pdf" "$tmpdir/figures/substitution_warning_map.tex"
grep -q "tab:first-campaign" "$tmpdir/tables/campaign_snapshot.tex"
grep -q "tab:full-campaign-appendix" "$tmpdir/tables/full_campaign_appendix.tex"
grep -q "tab:distortion-decomposition" "$tmpdir/tables/distortion_decomposition.tex"
grep -q "tab:mechanism-comparison" "$tmpdir/tables/mechanism_comparison.tex"
grep -q "tab:sensitivity" "$tmpdir/tables/sensitivity_snapshot.tex"
grep -q "tab:apparent-failures" "$tmpdir/tables/apparent_failure_ranking.tex"
grep -q "tab:substitution-warnings" "$tmpdir/tables/substitution_warning_ranking.tex"
grep -q "tab:validation-gaps" "$tmpdir/tables/validation_gap_snapshot.tex"
grep -q "tab:ablation" "$tmpdir/tables/ablation_snapshot.tex"
grep -q "tab:portfolio" "$tmpdir/tables/portfolio_snapshot.tex"
grep -q "lobbyingClientTop1Share" "$tmpdir/reports/source-moments.csv"
grep -q "outsideSpendingSourceShare" "$tmpdir/reports/source-moments.csv"
grep -q "publicFinancingRows" "$tmpdir/reports/source-moments.csv"
grep -q "procurementRecipientTop3Share" "$tmpdir/reports/source-moments.csv"
grep -q "procurementActionRows" "$tmpdir/reports/source-moments.csv"
grep -q "procurementBridgeAgencyCount" "$tmpdir/reports/source-moments.csv"
grep -q "procurementAmountWeightedSingleBidShare" "$tmpdir/reports/source-moments.csv"
grep -q "procurementInitialAwardShare" "$tmpdir/reports/source-moments.csv"
grep -q "procurementActionModificationRows" "$tmpdir/reports/source-moments.csv"
grep -q "procurementLimitedCompetitionShare" "$tmpdir/reports/source-moments.csv"
grep -q "revolvingDoorFormerOfficialShare" "$tmpdir/reports/source-moments.csv"
grep -q "intermediaryPoliticalSpendShare" "$tmpdir/reports/source-moments.csv"
grep -q "oiraMeetingRows" "$tmpdir/reports/source-moments.csv"
python3 scripts/audit-source-panels.py --source-moments "$tmpdir/reports/source-moments.csv" --output "$tmpdir/reports" >/dev/null
test -s "$tmpdir/reports/source-panel-inventory.csv"
grep -q "Direct dark money" "$tmpdir/reports/source-panel-inventory.md"
grep -q "OIRA EO 12866 meeting logs" "$tmpdir/reports/source-panel-inventory.md"
grep -q "Fixture scaffold?" "$tmpdir/reports/source-panel-inventory.md"
python3 scripts/audit-source-capabilities.py --reports "$tmpdir/reports" --snapshot data/snapshots/2024-env >/dev/null
test -s "$tmpdir/reports/source-capability-audit.csv"
grep -q "snapshotQuality" "$tmpdir/reports/source-capability-audit.csv"
grep -q "sam-contract-awards-action-history" "$tmpdir/reports/source-capability-audit.csv"
grep -q "current access window" "$tmpdir/reports/source-capability-audit.csv"
if grep -q "SAM.gov quota blocked until 2026-Jun-20" "$tmpdir/reports/source-capability-audit.csv"; then
  echo "Source capability audit retained raw elapsed SAM quota wording." >&2
  exit 1
fi
python3 scripts/audit-procurement-denominator.py --reports "$tmpdir/reports" --snapshot data/snapshots/2024-env >/dev/null
test -s "$tmpdir/reports/procurement-denominator-audit.csv"
test -s "$tmpdir/reports/procurement-denominator-audit.md"
grep -q "promotionReadiness" "$tmpdir/reports/procurement-denominator-audit.csv"
grep -q "dateSpanDisplay" "$tmpdir/reports/procurement-denominator-audit.csv"
grep -q "sam-contract-awards" "$tmpdir/reports/procurement-denominator-audit.csv"
grep -q "promotion readiness" "$tmpdir/reports/procurement-denominator-audit.md"
grep -q "quota response recorded reset time" "$tmpdir/reports/procurement-denominator-audit.csv"
if grep -q "SAM.gov quota blocked until 2026-Jun-20" "$tmpdir/reports/procurement-denominator-audit.csv"; then
  echo "Procurement denominator audit retained raw elapsed SAM quota wording." >&2
  exit 1
fi
python3 scripts/classify-validation-misses.py --validation reports/validation-summary.csv --source-moments "$tmpdir/reports/source-moments.csv" --output "$tmpdir/reports" >/dev/null
python3 scripts/write-procurement-refresh-readiness.py --reports "$tmpdir/reports" --snapshot data/snapshots/2024-env >/dev/null
test -s "$tmpdir/reports/procurement-refresh-readiness.csv"
test -s "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "Procurement Refresh Readiness" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "archived USAspending bulk diagnostics" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "Do not promote partial SAM payloads" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "calibrated policy-simulation claims remain outside scope" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "SAM_CONTRACT_AWARDS_EXTRACT_MODE=1" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "SAM_CONTRACT_AWARDS_OFFSET_STARTS" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "timeSource=recorded_at_fallback" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "request a fresh export email" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "recorded SAM.gov reset time" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "quota response recorded reset time" "$tmpdir/reports/procurement-refresh-readiness.md"
grep -q "has elapsed" "$tmpdir/reports/procurement-refresh-readiness.md"
if grep -q "Wait until 2026-Jun-20 00:00:00+0000 UTC before rerunning SAM" "$tmpdir/reports/procurement-refresh-readiness.md"; then
  echo "Procurement refresh readiness retained a stale June 20 SAM wait instruction." >&2
  exit 1
fi
if grep -q "when it has elapsed" "$tmpdir/reports/procurement-refresh-readiness.md"; then
  echo "Procurement refresh readiness retained an open-ended SAM reset wait instruction." >&2
  exit 1
fi
if grep -q "SAM.gov quota blocked until 2026-Jun-20" "$tmpdir/reports/procurement-refresh-readiness.md"; then
  echo "Procurement refresh readiness retained raw elapsed SAM quota wording." >&2
  exit 1
fi

mkdir -p "$tmpdir/source-root/data/calibration/first-wave"
python3 scripts/write-first-wave-source-product-templates.py --root "$tmpdir/source-root" >/dev/null
test -s "$tmpdir/source-root/docs/source-product-templates/first-wave/README.md"
test -s "$tmpdir/source-root/docs/source-product-templates/first-wave/manifest.csv"
test -s "$tmpdir/source-root/docs/source-product-templates/first-wave/substitution-reform-shocks.csv"
test -s "$tmpdir/source-root/docs/source-product-templates/first-wave/meeting-log-channel-note.md"
grep -q "Do not treat these templates as evidence" "$tmpdir/source-root/docs/source-product-templates/first-wave/README.md"
grep -q "cannot satisfy the production source-product audit" "$tmpdir/source-root/docs/source-product-templates/first-wave/manifest.md"
test ! -f "$tmpdir/source-root/data/calibration/first-wave/comment-body-corpus.csv"
python3 - "$tmpdir/source-root/docs/source-product-templates/first-wave/substitution-reform-shocks.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.reader(source))
assert len(rows) == 1, rows
assert rows[0][:3] == ["reformEventId", "eventName", "jurisdiction"], rows[0]
PY
cat > "$tmpdir/source-root/data/calibration/first-wave/substitution-reform-shocks.csv" <<'CSV'
reformEventId,eventName,jurisdiction,policyDomain,reformType,eventDate,treatmentStartDate,affectedActorRule,affectedIssueRule,comparisonRule,sourceUrl,sourceExtractedAt
shock-1,Example disclosure rule,Example State,environment,disclosure,2024-01-01,2024-02-01,covered registrants,ENV issues,matched unaffected actors,https://example.test/reform,2026-06-15
CSV
python3 scripts/audit-first-wave-source-products.py --root "$tmpdir/source-root" --reports "$tmpdir/reports" >/dev/null
test -s "$tmpdir/reports/first-wave-source-products.csv"
test -s "$tmpdir/reports/first-wave-source-products.md"
grep -q "substitution-reform-shocks" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "templatePath" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "substitution-reform-shocks,.*schema_ready" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "sam-fpds-action-history-crosswalk,.*missing_required" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "schema/acquisition gate" "$tmpdir/reports/first-wave-source-products.md"
grep -q "docs/source-product-templates/first-wave/substitution-reform-shocks.csv" "$tmpdir/reports/first-wave-source-products.md"
grep -q "SAM/FPDS action-history export or keyed pull" "$tmpdir/reports/first-wave-source-products.md"
grep -q "canonical actor identifier table" "$tmpdir/reports/first-wave-source-products.md"

mkdir -p "$tmpdir/manual-root/data/calibration/first-wave" "$tmpdir/manual-reports"
cat > "$tmpdir/manual-reports/first-wave-source-products.csv" <<'CSV'
targetKey,productKey,productLabel,priority,expectedPath,productStatus,observedRows,minimumRows,manualReviewChecklist,claimBoundary
substitution-elasticity,actor-issue-time-spine,canonical actor-issue-time spine across at least three venues,P1,data/calibration/first-wave/actor-issue-time-spine.csv,candidate_unreviewed,2,100,Verify actors and issues before removing candidate markers.,Required before visible-channel drops can be compared with movement into alternate venues.
CSV
cat > "$tmpdir/manual-reports/first-wave-source-readiness.csv" <<'CSV'
targetKey,sourceProductGate,blockingIssue
substitution-elasticity,candidate_only_blocked,Candidate actor-issue-time files are not manually adjudicated.
CSV
cat > "$tmpdir/manual-root/data/calibration/first-wave/actor-issue-time-spine.csv" <<'CSV'
canonicalActorId,issueCode,periodStart,periodEnd,venue,activityType,activityMeasure,activityAmount,sourceSystem,sourceRecordId,exposureGroup,reformEventId,candidateOnly,candidateStatus,linkageEvidenceClass,reviewPriority,reviewPriorityScore,reviewRiskFlags,notes
cand-1,issue-1,2024-01-01,2024-06-30,venue-a,source,1,1,system-a,row-1,treated,shock-1,true,candidate_unreviewed_not_estimation_ready,shared-source-identifier-overlap,P1-manual-review,0.9,name-only-cross-venue,candidate-only row
cand-2,issue-1,2024-07-01,2024-12-31,venue-b,source,1,1,system-b,row-2,comparison,shock-1,true,candidate_unreviewed_not_estimation_ready,cross-venue-name-overlap,P2-manual-review,0.7,issue-crosswalk-unreviewed,candidate-only row
CSV
python3 scripts/write-first-wave-manual-adjudication-plan.py --root "$tmpdir/manual-root" --reports "$tmpdir/manual-reports" >/dev/null
test -s "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
test -s "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.md"
grep -q "actor-issue-time-spine,.*manual_review_required" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
grep -q "rowShortfall" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
grep -q "firstReviewBatchRows" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
grep -q "row1: canonicalActorId=cand-1" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
grep -q "P1-manual-review=1; P2-manual-review=1" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.csv"
grep -q "Candidate-only products are manual-review queues, not evidence" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.md"
grep -q "First Review Batch" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.md"
grep -q "first-review batch lists candidate row identifiers" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.md"
grep -q "make first-wave-source-products first-wave-source-readiness first-wave-manual-adjudication-plan candidate-source-leakage-audit paper-artifacts-check" "$tmpdir/manual-reports/first-wave-manual-adjudication-plan.md"

cat > "$tmpdir/source-root/data/calibration/first-wave/substitution-reform-shocks.csv" <<'CSV'
reformEventId,eventName,jurisdiction,policyDomain,reformType,eventDate,treatmentStartDate,affectedActorRule,affectedIssueRule,comparisonRule,sourceUrl,sourceExtractedAt
shock-1,TODO,Example State,environment,disclosure,not-a-date,2024-02-01,covered registrants,ENV issues,matched unaffected actors,not-a-url,not-a-date
CSV
python3 scripts/audit-first-wave-source-products.py --root "$tmpdir/source-root" --reports "$tmpdir/reports" >/dev/null
grep -q "qualityIssueCount" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "qualityIssueExamples" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "substitution-reform-shocks,.*schema_quality_issues" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "Products with field-level quality issues" "$tmpdir/reports/first-wave-source-products.md"
grep -q "Field Quality Notes" "$tmpdir/reports/first-wave-source-products.md"
grep -q 'line 2 `eventName`: missing or placeholder value `TODO`' "$tmpdir/reports/first-wave-source-products.md"

mkdir -p "$tmpdir/gao-root/data/calibration/first-wave"
python3 scripts/write-first-wave-source-product-templates.py --root "$tmpdir/gao-root" >/dev/null
cat > "$tmpdir/gao-root/data/calibration/first-wave/gao-protest-overlay.csv" <<'CSV'
protestId,piid,uei,agency,filedDate,decisionDate,outcome,issueCodes,sourceUrl,docketNumber,protesterName,awardeeName,notes
B-424306,not_found_public_gao_page,not_found_public_gao_page,Department of the Air Force,,2026-06-03,denied,technical evaluation; price tradeoff,https://www.gao.gov/products/b-424306,B-424306,DarkStar Intelligence LLC,Starlo Training Solutions LLC,source page reviewed; vendor linkage only
CSV
python3 scripts/audit-first-wave-source-products.py --root "$tmpdir/gao-root" --reports "$tmpdir/reports" >/dev/null
grep -q "gao-protest-overlay,.*partial_schema_quality_issues" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "filed-date coverage below 1.00 (0.00)" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "no PIID or UEI award identifiers present; overlay remains vendor-only" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "Observed rows 1 are also below minimum 25" "$tmpdir/reports/first-wave-source-products.csv"

{
  echo "protestId,piid,uei,agency,filedDate,decisionDate,outcome,issueCodes,sourceUrl,docketNumber,protesterName,awardeeName,notes"
  i=1
  while [ "$i" -le 25 ]; do
    printf 'B-REVIEW-%02d,not_found_public_gao_page,not_found_public_gao_page,Department of Example,2026-01-%02d,2026-02-%02d,denied,technical evaluation; best value,https://www.gao.gov/products/b-review-%02d,B-REVIEW-%02d,Reviewed Protester %02d,Reviewed Awardee %02d,source page reviewed; vendor linkage only\n' "$i" "$i" "$i" "$i" "$i" "$i" "$i"
    i=$((i + 1))
  done
} > "$tmpdir/gao-root/data/calibration/first-wave/gao-protest-overlay.csv"
python3 scripts/audit-first-wave-source-products.py --root "$tmpdir/gao-root" --reports "$tmpdir/reports" >/dev/null
grep -q "gao-protest-overlay,.*schema_quality_issues" "$tmpdir/reports/first-wave-source-products.csv"
grep -q "no PIID or UEI award identifiers present; overlay remains vendor-only" "$tmpdir/reports/first-wave-source-products.csv"

{
  echo "protestId,piid,uei,agency,filedDate,decisionDate,outcome,issueCodes,sourceUrl,docketNumber,protesterName,awardeeName,notes"
  i=1
  while [ "$i" -le 25 ]; do
    printf 'B-LINKED-%02d,PIID%05d,UEI%09d,Department of Example,2026-01-%02d,2026-02-%02d,denied,technical evaluation; best value,https://www.gao.gov/products/b-linked-%02d,B-LINKED-%02d,Linked Protester %02d,Linked Awardee %02d,source page plus award linkage reviewed\n' "$i" "$i" "$i" "$i" "$i" "$i" "$i" "$i" "$i"
    i=$((i + 1))
  done
} > "$tmpdir/gao-root/data/calibration/first-wave/gao-protest-overlay.csv"
python3 scripts/audit-first-wave-source-products.py --root "$tmpdir/gao-root" --reports "$tmpdir/reports" >/dev/null
grep -q "gao-protest-overlay,.*schema_ready" "$tmpdir/reports/first-wave-source-products.csv"

cat > "$tmpdir/sam-export.csv" <<'CSV'
contractId.piid,modification_number,recipientName,contractingDepartmentName,contractingSubtierName,awardOrIDVTypeName,Federal Action Obligation,Recipient UEI,actionDate,extentCompetedName,numberOfOffers,typeOfContractPricingName
68HERH24C0004,0,MANUAL EXPORT CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,1250000,EXPORTUEI1234,2024-01-15,FULL AND OPEN COMPETITION,5,FIRM FIXED PRICE
68HERH24C0004,P00004,MANUAL EXPORT CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,250000,EXPORTUEI1234,2024-09-15,FULL AND OPEN COMPETITION,5,FIRM FIXED PRICE
CSV
python3 scripts/audit-sam-contract-awards-export.py \
  --input "$tmpdir/sam-export.csv" \
  --reports "$tmpdir/reports" \
  --min-rows 2 \
  --min-awards 1 \
  --min-agencies 1 \
  --min-date-span-days 0 \
  --min-piid-share 1.0 \
  --min-uei-share 1.0 \
  --min-action-date-share 1.0 \
  --min-competition-share 1.0 >/dev/null
test -s "$tmpdir/reports/sam-contract-awards-export-audit.csv"
test -s "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "SAM Contract Awards Export Audit" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "promotion-readiness,candidate" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "Modified action share" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "Export Shape Diagnostics" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "Next Export Specification" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "Required field families" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "SAM_CONTRACT_AWARDS_LIVE_URL" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "REPLACE_WITH_API_KEY" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "raw-action-date-candidate-share" "$tmpdir/reports/sam-contract-awards-export-audit.csv"

python3 - "$tmpdir/reports/sam-contract-awards-export-audit.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    items = {row["item"]: row for row in csv.DictReader(source)}
assert "export-link-freshness" not in items, items
PY

python3 - "$tmpdir/reports/sam-contract-awards-export-audit.csv" "$tmpdir/sam-export.csv" <<'PY'
import importlib.util
import os
from pathlib import Path
import sys

audit_csv = Path(sys.argv[1])
configured_export = Path(sys.argv[2])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.SAM_EXPORT_AUDIT_CSV = audit_csv
os.environ["SAM_CONTRACT_AWARDS_LIVE_CSV"] = str(configured_export)
try:
    row = module.sam_export_audit_row()
finally:
    os.environ.pop("SAM_CONTRACT_AWARDS_LIVE_CSV", None)
assert row["status"] == "ready", row
assert "sourceRows=2" in row["evidence"], row
assert "auditRows=" in row["evidence"], row
assert "rows=18" not in row["evidence"], row
PY

python3 - <<'PY'
import gzip
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "fetch_source_data",
    Path("scripts/fetch-source-data.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

csv_text = """contractId.piid,modification_number,recipientName,contractingDepartmentName,contractingSubtierName,awardOrIDVTypeName,Federal Action Obligation,Recipient UEI,actionDate,extentCompetedName,numberOfOffers,typeOfContractPricingName
68HERH24C0007,P00002,ASYNC EXPORT CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,125000,ASYNCUEI1234,2024-06-01,FULL AND OPEN COMPETITION,4,FIRM FIXED PRICE
"""

def fake_download(_url, target):
    target.write_bytes(gzip.compress(csv_text.encode("utf-8")))
    return target

module.download_sam_contract_awards_export_url = fake_download
records = module.sam_contract_awards_extract_records({"token": "fixture"}, "fixture-key", "json")
assert len(records) == 1, records
assert records[0]["piid"] == "68HERH24C0007", records
assert records[0]["modificationNumber"] == "P00002", records
PY

cat > "$tmpdir/sam-solicitation-only-export.csv" <<'CSV'
contractId.piid,modification_number,recipientName,contractingDepartmentName,contractingSubtierName,awardOrIDVTypeName,Recipient UEI,solicitationDate,extentCompetedName,numberOfOffers,typeOfContractPricingName
68HERH24C0004,0,MANUAL EXPORT CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,EXPORTUEI1234,2024-01-15,FULL AND OPEN COMPETITION,5,FIRM FIXED PRICE
68HERH24C0005,0,SECOND MANUAL EXPORT CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,EXPORTUEI5678,2024-09-15,FULL AND OPEN COMPETITION,3,FIRM FIXED PRICE
CSV
if python3 scripts/audit-sam-contract-awards-export.py \
  --input "$tmpdir/sam-solicitation-only-export.csv" \
  --reports "$tmpdir/reports" \
  --min-rows 2 \
  --min-awards 1 \
  --min-agencies 1 \
  --min-date-span-days 0 \
  --min-piid-share 1.0 \
  --min-uei-share 1.0 \
  --min-action-date-share 1.0 \
  --min-competition-share 1.0 >/dev/null; then
  echo "Expected solicitation-only SAM export audit to block promotion." >&2
  exit 1
fi
grep -q "promotion-readiness,blocked" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "raw-solicitation-date-share,diagnostic,1.0000" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "use an awards/action-history export surface" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "no recognized obligation/amount field" "$tmpdir/reports/sam-contract-awards-export-audit.md"

python3 - "$tmpdir/reports/sam-contract-awards-export-audit.csv" "$tmpdir/sam-solicitation-only-export.csv" <<'PY'
import importlib.util
import os
from pathlib import Path
import sys

audit_csv = Path(sys.argv[1])
configured_export = Path(sys.argv[2])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.SAM_EXPORT_AUDIT_CSV = audit_csv
os.environ["SAM_CONTRACT_AWARDS_LIVE_CSV"] = str(configured_export)
try:
    row = module.sam_export_audit_row()
finally:
    os.environ.pop("SAM_CONTRACT_AWARDS_LIVE_CSV", None)
assert row["status"] == "blocked", row
assert "hardBlockers=signed-fy2024+action-date-coverage" in row["evidence"], row
assert "rawActionDate=0.0000" in row["evidence"], row
assert "rawSolicitationDate=1.0000" in row["evidence"], row
assert "rawAmount=0.0000" in row["evidence"], row
assert "Do not promote this SAM export" in row["nextAction"], row
assert "action-history export" in row["nextAction"], row
PY

python3 - "$tmpdir/reports" <<'PY'
import argparse
import csv
import importlib.util
import os
from pathlib import Path
import sys

reports = Path(sys.argv[1])
audit_path = Path("scripts/audit-sam-contract-awards-export.py")
audit_spec = importlib.util.spec_from_file_location("sam_export_audit", audit_path)
audit = importlib.util.module_from_spec(audit_spec)
audit_spec.loader.exec_module(audit)

message = (
    "GET https://api.sam.gov/contract-awards/v1/download?api_key=REDACTED&token=example "
    "failed with HTTP 429: {\"code\":\"900804\",\"message\":\"Message throttled out\","
    "\"description\":\"You have exceeded your quota .\","
    "\"nextAccessTime\":\"2026-Jun-20 00:00:00+0000 UTC\"}"
)
freshness = {
    "status": "fresh",
    "evidence": (
        "generatedAt=2026-06-19T11:12:53Z; expiresAt=2026-06-19T12:12:53Z; "
        "ttlMinutes=60; recordedAt=2026-06-19T11:12:53Z; timeSource=test"
    ),
    "generatedAt": "2026-06-19T11:12:53Z",
    "expiresAt": "2026-06-19T12:12:53Z",
    "recordedAt": "2026-06-19T11:12:53Z",
    "timeSource": "test",
    "ttlMinutes": "60",
}
rows = audit.download_failure_rows(message, freshness)
items = {row["item"]: row for row in rows}
assert items["export-link-freshness"]["status"] == "ready", items
assert items["export-link-freshness"]["value"] == freshness["evidence"], items
assert items["export-link-retry-window"]["notes"] == freshness["evidence"], items
audit.write_csv(reports / "sam-contract-awards-export-audit.csv", rows)
audit.write_download_failure_markdown(
    reports / "sam-contract-awards-export-audit.md",
    rows,
    argparse.Namespace(url="https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=example"),
    message,
    freshness,
)

check_path = Path("scripts/write-external-finalization-checklist.py")
check_spec = importlib.util.spec_from_file_location("external_checklist", check_path)
checklist = importlib.util.module_from_spec(check_spec)
check_spec.loader.exec_module(checklist)
checklist.SAM_EXPORT_AUDIT_CSV = reports / "sam-contract-awards-export-audit.csv"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL"] = "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=example"
os.environ["SAM_API_KEY"] = "fixture-private-key"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT"] = "2026-06-19T11:12:53Z"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT"] = "2026-06-19T12:12:53Z"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES"] = "60"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_RECORDED_AT"] = "2026-06-19T11:12:53Z"
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE"] = "test"
try:
    row = checklist.sam_export_audit_row()
    assert row["status"] == "manual_required", row
    assert "promotion=quota_blocked" in row["evidence"], row
    assert "auditRows=5" in row["evidence"], row

    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT"] = "2026-06-19T11:59:00Z"
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT"] = "2026-06-19T12:59:00Z"
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_RECORDED_AT"] = "2026-06-19T11:59:00Z"
    row = checklist.sam_export_audit_row()
    assert row["status"] == "manual_required", row
    assert "staleAudit=present" in row["evidence"], row
    assert "auditLinkFreshness=mismatch" in row["evidence"], row

    os.environ["SAM_CONTRACT_AWARDS_LIVE_CSV"] = str(reports / "active-export.csv")
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL"] = ""
    row = checklist.sam_export_audit_row()
finally:
    for name in [
        "SAM_CONTRACT_AWARDS_LIVE_CSV",
        "SAM_CONTRACT_AWARDS_LIVE_URL",
        "SAM_API_KEY",
        "SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT",
        "SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT",
        "SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES",
        "SAM_CONTRACT_AWARDS_LIVE_URL_RECORDED_AT",
        "SAM_CONTRACT_AWARDS_LIVE_URL_TIME_SOURCE",
    ]:
        os.environ.pop(name, None)
assert row["status"] == "manual_required", row
assert "staleAudit=present" in row["evidence"], row
assert "currentInput=csv" in row["evidence"], row
assert "auditInput=url" in row["evidence"], row
PY

cat > "$tmpdir/sam-wrapper-blocked-export.csv" <<'CSV'
contractId.piid,modification_number,recipientName,contractingDepartmentName,contractingSubtierName,awardOrIDVTypeName,Federal Action Obligation,Recipient UEI,actionDate,extentCompetedName,numberOfOffers,typeOfContractPricingName
68HERH24C9999,0,WRAPPER BLOCKED CONTRACTOR,ENVIRONMENTAL PROTECTION AGENCY,EPA OFFICE,DEFINITIVE CONTRACT,1250000,WRAPUEI1234,2024-01-15,FULL AND OPEN COMPETITION,5,FIRM FIXED PRICE
CSV
set +e
SAM_CONTRACT_AWARDS_LIVE_CSV="$tmpdir/sam-wrapper-blocked-export.csv" \
SAM_CONTRACT_AWARDS_LIVE_URL= \
SAM_CONTRACT_AWARDS_ALLOW_DIAGNOSTIC_PROMOTION=0 \
./scripts/refresh-sam-procurement-panel.sh --mode manual-export --no-artifacts >"$tmpdir/sam-wrapper.out" 2>&1
wrapper_exit="$?"
set -e
if [ "$wrapper_exit" -ne 65 ]; then
  echo "Expected guarded SAM refresh wrapper to reject a blocked export with exit 65, got $wrapper_exit." >&2
  cat "$tmpdir/sam-wrapper.out" >&2
  exit 1
fi
grep -q "Not promoting into the live snapshot" "$tmpdir/sam-wrapper.out"
grep -q "promotion-readiness,blocked" reports/sam-contract-awards-export-audit.csv
rm -f reports/sam-contract-awards-export-audit.csv reports/sam-contract-awards-export-audit.md

python3 - "$tmpdir/reports" <<'PY'
import argparse
import importlib.util
from pathlib import Path
import sys

reports = Path(sys.argv[1])
path = Path("scripts/audit-sam-contract-awards-export.py")
spec = importlib.util.spec_from_file_location("sam_export_audit", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
message = (
    'GET https://api.sam.gov/contract-awards/v1/download?api_key=REDACTED&token=example '
    'failed with HTTP 429: {"code":"900804","message":"Message throttled out",'
    '"description":"You have exceeded your quota .","nextAccessTime":"2026-Jun-16 00:00:00+0000 UTC"}'
)
freshness = {
    "status": "unknown",
    "evidence": "generatedAt=missing; expiresAt=missing; ttlMinutes=60",
    "generatedAt": "",
    "expiresAt": "",
    "ttlMinutes": "60",
}
rows = module.download_failure_rows(message, freshness)
items = {row["item"]: row for row in rows}
assert items["promotion-readiness"]["status"] == "quota_blocked", items
assert items["export-link-freshness"]["status"] == "manual_required", items
assert items["download-status"]["value"] == "HTTP 429", items
assert "2026-Jun-16 00:00:00+0000 UTC" in items["next-access-time"]["value"], items
module.write_csv(reports / "sam-contract-awards-export-audit.csv", rows)
module.write_download_failure_markdown(
    reports / "sam-contract-awards-export-audit.md",
    rows,
    argparse.Namespace(url="https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=example"),
    message,
    freshness,
)
PY
grep -q "promotion-readiness,quota_blocked" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "next-access-time,manual_required,2026-Jun-16 00:00:00+0000 UTC" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "api_key=REDACTED" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "token=REDACTED" "$tmpdir/reports/sam-contract-awards-export-audit.md"
if grep -q "token=example" "$tmpdir/reports/sam-contract-awards-export-audit.md"; then
  echo "SAM export audit report leaked an emailed download token." >&2
  exit 1
fi
grep -q "request a fresh export email" "$tmpdir/reports/sam-contract-awards-export-audit.md"

python3 - "$tmpdir/reports/sam-contract-awards-preflight.csv" <<'PY'
import csv
import importlib.util
import os
from pathlib import Path
import sys

preflight_csv = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.SAM_PREFLIGHT_CSV = preflight_csv
old_finalization_date = os.environ.get("LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE")
old_sam_live_url = os.environ.get("SAM_CONTRACT_AWARDS_LIVE_URL")
os.environ["LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE"] = "2026-06-15"

row = module.sam_preflight_row()
assert row["status"] == "manual_required", row
assert "preflight=missing" in row["evidence"], row

preflight_csv.parent.mkdir(parents=True, exist_ok=True)
with preflight_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(
        target,
        fieldnames=["source", "status", "rows", "nextAccessTime", "notes"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerow({
        "source": "sam-contract-awards",
        "status": "quota_blocked",
        "rows": "0",
        "nextAccessTime": "2026-Jun-16 00:00:00+0000 UTC",
        "notes": "SAM.gov quota blocked until 2026-Jun-16 00:00:00+0000 UTC; api_key=REDACTED",
    })
row = module.sam_preflight_row()
assert row["status"] == "manual_required", row
assert "status=quota_blocked" in row["evidence"], row
assert "2026-Jun-16 00:00:00+0000 UTC" in row["evidence"], row
assert "Wait until 2026-Jun-16 00:00:00+0000 UTC" in row["nextAction"], row
os.environ["LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE"] = "2026-06-27"
row = module.sam_preflight_row()
assert row["status"] == "manual_required", row
assert "quotaResetState=elapsed" in row["evidence"], row
assert "rerun make sam-contract-awards-preflight now" in row["nextAction"], row
os.environ["LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE"] = "2026-06-15"

with preflight_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(
        target,
        fieldnames=["source", "status", "rows", "nextAccessTime", "notes"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerow({
        "source": "sam-contract-awards",
        "status": "ok",
        "rows": "1",
        "nextAccessTime": "",
        "notes": "preflight agency=EPA; normalized rows returned=1",
    })
row = module.sam_preflight_row()
assert row["status"] == "ready", row
assert "rows=1" in row["evidence"], row
assert "representative settings" in row["nextAction"], row

live_status_csv = preflight_csv.parent / "live-run-status.csv"
module.SNAPSHOT_LIVE_STATUS_CSV = live_status_csv
row = module.sam_snapshot_refresh_row()
assert row["status"] == "manual_required", row
assert "snapshot live-run status=missing" in row["evidence"], row

with live_status_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(
        target,
        fieldnames=["source", "status", "notes"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerow({
        "source": "sam-contract-awards",
        "status": "quota_blocked",
        "notes": "SAM.gov quota blocked until 2026-Jun-16 00:00:00+0000 UTC; mode=1; fallback=USAspending action rows",
    })
row = module.sam_snapshot_refresh_row()
assert row["status"] == "manual_required", row
assert "status=quota_blocked" in row["evidence"], row
assert "nextAccessTime=2026-Jun-16 00:00:00+0000 UTC" in row["evidence"], row
assert "Wait until 2026-Jun-16 00:00:00+0000 UTC" in row["nextAction"], row
os.environ["LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE"] = "2026-06-27"
row = module.sam_snapshot_refresh_row()
assert row["status"] == "manual_required", row
assert "quotaResetState=elapsed" in row["evidence"], row
assert "rerun make sam-procurement-refresh now" in row["nextAction"], row

export_audit_csv = preflight_csv.parent / "sam-contract-awards-export-audit.csv"
module.SAM_EXPORT_AUDIT_CSV = export_audit_csv
os.environ["SAM_CONTRACT_AWARDS_LIVE_URL"] = "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=fixture"
with export_audit_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(
        target,
        fieldnames=["item", "status", "value", "threshold", "notes", "nextAction"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerow({
        "item": "promotion-readiness",
        "status": "manual_required",
        "value": "SAM.gov emailed export URL appears expired",
        "threshold": "fresh SAM.gov download URL",
        "notes": "No SAM/FPDS rows were promoted into the frozen snapshot.",
        "nextAction": "Request a fresh SAM.gov export email, record it with make sam-contract-awards-record-export-link, then rerun the audit.",
    })
row = module.sam_snapshot_refresh_row()
assert row["status"] == "manual_required", row
assert "latestExportAudit=manual_required" in row["evidence"], row
assert "exportIssue=SAM.gov emailed export URL appears expired" in row["evidence"], row
assert "Request a fresh SAM.gov export email" in row["nextAction"], row

with live_status_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(
        target,
        fieldnames=["source", "status", "notes"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerow({
        "source": "sam-contract-awards",
        "status": "ok",
        "notes": "normalized SAM.gov Contract Awards rows written",
    })
row = module.sam_snapshot_refresh_row()
assert row["status"] == "ready", row
assert "status=ok" in row["evidence"], row
if old_finalization_date is None:
    os.environ.pop("LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE", None)
else:
    os.environ["LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE"] = old_finalization_date
if old_sam_live_url is None:
    os.environ.pop("SAM_CONTRACT_AWARDS_LIVE_URL", None)
else:
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL"] = old_sam_live_url
PY

extract_dry_run="$(SAM_PROCUREMENT_REFRESH_MODE=extract ./scripts/refresh-sam-procurement-panel.sh --dry-run --no-artifacts)"
printf '%s\n' "$extract_dry_run" | grep -q "sam-contract-awards-preflight-extract"
printf '%s\n' "$extract_dry_run" | grep -q "SAM_CONTRACT_AWARDS_EXTRACT_MODE=1"

offset_dry_run="$(SAM_PROCUREMENT_REFRESH_MODE=offset ./scripts/refresh-sam-procurement-panel.sh --dry-run --no-artifacts)"
printf '%s\n' "$offset_dry_run" | grep -q "sam-contract-awards-preflight-offset"
printf '%s\n' "$offset_dry_run" | grep -q "SAM_CONTRACT_AWARDS_EXTRACT_MODE=0"

python3 - "$tmpdir/reports/sam-contract-awards-export-audit-for-input.csv" <<'PY'
import csv
import importlib.util
import os
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
audit_csv = Path(sys.argv[1])
module.SAM_EXPORT_AUDIT_CSV = audit_csv

keys = [
    "SAM_CONTRACT_AWARDS_LIVE_URL",
    "SAM_API_KEY",
    "SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT",
    "SAM_CONTRACT_AWARDS_LIVE_URL_EXPIRES_AT",
    "SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES",
]
saved = {key: os.environ.get(key) for key in keys}
try:
    if audit_csv.exists():
        audit_csv.unlink()
    for key in keys:
        os.environ.pop(key, None)
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL"] = "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=fixture"
    os.environ["SAM_API_KEY"] = "fixture-key"
    row = module.sam_export_input_row()
    assert row["status"] == "manual_required", row
    assert "linkFreshness=unknown" in row["evidence"], row
    assert "keyResolution=runtime_substituted" in row["evidence"], row
    assert "token=REDACTED" in row["evidence"], row
    assert "fixture" not in row["evidence"], row
    assert "make sam-contract-awards-record-export-link" in row["nextAction"], row

    os.environ.pop("SAM_API_KEY", None)
    row = module.sam_export_input_row()
    assert row["status"] == "manual_required", row
    assert "keyResolution=missing_key" in row["evidence"], row
    assert "Set SAM_API_KEY" in row["nextAction"], row
    os.environ["SAM_API_KEY"] = "fixture-key"

    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT"] = "2099-01-01T00:00:00Z"
    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES"] = "60"
    row = module.sam_export_input_row()
    assert row["status"] == "ready", row
    assert "linkFreshness=fresh" in row["evidence"], row
    assert "keyResolution=runtime_substituted" in row["evidence"], row
    assert "expiresAt=2099-01-01T01:00:00Z" in row["evidence"], row

    audit_csv.parent.mkdir(parents=True, exist_ok=True)
    with audit_csv.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(
            target,
            fieldnames=["item", "status", "value", "threshold", "notes", "nextAction"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerow({
            "item": "export-link-retry-window",
            "status": "manual_required",
            "value": "quota reset occurs after emailed token expiry",
            "threshold": "SAM reset before expiresAt",
            "notes": "generatedAt=2099-01-01T00:00:00Z; expiresAt=2099-01-01T01:00:00Z; ttlMinutes=60; recordedAt=missing; timeSource=missing",
            "nextAction": "Request a fresh SAM.gov export email after the quota reset and update SAM_CONTRACT_AWARDS_LIVE_URL metadata.",
        })
    row = module.sam_export_input_row()
    assert row["status"] == "manual_required", row
    assert "retryWindow=missed" in row["evidence"], row
    assert "Wait for the SAM.gov quota reset" in row["nextAction"], row

    audit_csv.unlink()

    os.environ["SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT"] = "2000-01-01T00:00:00Z"
    row = module.sam_export_input_row()
    assert row["status"] == "manual_required", row
    assert "linkFreshness=expired" in row["evidence"], row
    assert "make sam-contract-awards-record-export-link" in row["nextAction"], row
finally:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
PY

set +e
SAM_CONTRACT_AWARDS_LIVE_URL_GENERATED_AT=2000-01-01T00:00:00Z \
SAM_CONTRACT_AWARDS_LIVE_URL_VALID_MINUTES=60 \
python3 scripts/audit-sam-contract-awards-export.py \
  --url "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=expired-fixture" \
  --reports "$tmpdir/reports" >/dev/null
expired_audit_exit="$?"
set -e
if [ "$expired_audit_exit" -ne 1 ]; then
  echo "Expected expired SAM export URL audit to fail closed with exit 1, got $expired_audit_exit." >&2
  exit 1
fi
grep -q "promotion-readiness,manual_required,SAM.gov emailed export URL appears expired" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "export-link-freshness,manual_required,generatedAt=2000-01-01T00:00:00Z; expiresAt=2000-01-01T01:00:00Z; ttlMinutes=60; recordedAt=missing; timeSource=missing" "$tmpdir/reports/sam-contract-awards-export-audit.csv"
grep -q "Link freshness: .expired." "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "api_key=REDACTED" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "token=REDACTED" "$tmpdir/reports/sam-contract-awards-export-audit.md"
grep -q "make sam-contract-awards-record-export-link < sam-email.txt" "$tmpdir/reports/sam-contract-awards-export-audit.md"
if grep -q "expired-fixture" "$tmpdir/reports/sam-contract-awards-export-audit.md"; then
  echo "Expired SAM export audit report leaked an emailed download token." >&2
  exit 1
fi

python3 scripts/probe-gao-protest-feed.py \
  --input data/fixtures/source-native/gao-legal-products-feed.xml \
  --recent-page-input data/fixtures/source-native/gao-recent-bid-protests.html \
  --output-prefix "$tmpdir/gao-protest-feed-preflight" \
  --overlay-candidate-output "$tmpdir/gao-overlay-candidates.csv" \
  --strict >/dev/null
test -s "$tmpdir/gao-protest-feed-preflight.csv"
test -s "$tmpdir/gao-protest-feed-preflight.md"
test -s "$tmpdir/gao-overlay-candidates.csv"
python3 - "$tmpdir/gao-protest-feed-preflight.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 3, len(rows)
likely = [row for row in rows if row["likelyBidProtest"] == "true"]
assert len(likely) == 2, likely
first = rows[0]
assert first["protestId"] == "B-424306", first
assert first["agencyHint"] == "Department of the Air Force", first
assert first["outcomeHint"] == "denied", first
assert first["linkageStatus"] == "candidate_unreviewed", first
assert "candidate-only GAO protest discovery row" in first["notes"], first
assert "does not clear the gao-protest-overlay source-product gate" in first["notes"], first
assert rows[1]["outcomeHint"] == "dismissed", rows[1]
PY
python3 - "$tmpdir/gao-overlay-candidates.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 2, rows
first = rows[0]
assert first["protestId"] == "B-424306", first
assert first["piid"] == "candidate_unreviewed", first
assert first["uei"] == "candidate_unreviewed", first
assert first["agency"] == "Department of the Air Force", first
assert first["filedDate"] == "candidate_unreviewed", first
assert first["decisionDate"] == "candidate_unreviewed", first
assert "feedPublishedAt=2026-06-17" in first["notes"], first
assert first["outcome"] == "denied", first
assert first["candidateOnly"] == "true", first
assert first["candidateStatus"] == "candidate_unreviewed_not_estimation_ready", first
assert "candidate-only procurement source-surface worklist" in first["notes"], first
assert "does not clear first-wave source-product, procurement-modification, or causal-calibration gates" in first["notes"], first
assert "manualReviewNeeds=piid_or_uei_linkage" in first["notes"], first
assert not any(row["protestId"] == "B-333111" for row in rows), rows
assert rows[1]["outcome"] == "dismissed", rows[1]
PY
grep -q "GAO Protest Feed Preflight" "$tmpdir/gao-protest-feed-preflight.md"
grep -q 'Likely bid-protest rows: `2`' "$tmpdir/gao-protest-feed-preflight.md"
grep -q 'Outcome hints from recent page: `2`' "$tmpdir/gao-protest-feed-preflight.md"
grep -q "denied" "$tmpdir/gao-protest-feed-preflight.md"
grep -q "does not clear the procurement calibration gate" "$tmpdir/gao-protest-feed-preflight.md"
grep -q "data/calibration/first-wave/gao-protest-overlay.csv" "$tmpdir/gao-protest-feed-preflight.md"

python3 - "$tmpdir/gao-protest-feed-preflight.csv" "$tmpdir/gao-protest-feed-preflight.md" "$tmpdir/missing-gao.csv" "$tmpdir/missing-gao.md" <<'PY'
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.GAO_PROTEST_PREFLIGHT_CSV = Path(sys.argv[1])
module.GAO_PROTEST_PREFLIGHT_MD = Path(sys.argv[2])
row = module.gao_protest_preflight_row()
assert row["status"] == "ready", row
assert "rows=3" in row["evidence"], row
assert "likelyBidProtests=2" in row["evidence"], row
assert "candidateOnly=3" in row["evidence"], row
assert "data/calibration/first-wave/gao-protest-overlay.csv" in row["nextAction"], row
assert "clears no source-evidence gate" in row["nextAction"], row

module.GAO_PROTEST_PREFLIGHT_CSV = Path(sys.argv[3])
module.GAO_PROTEST_PREFLIGHT_MD = Path(sys.argv[4])
row = module.gao_protest_preflight_row()
assert row["status"] == "manual_required", row
assert "preflight=missing" in row["evidence"], row
assert "make gao-protest-feed-preflight" in row["nextAction"], row
PY

python3 - "$tmpdir/sam-retry-window-audit.md" <<'PY'
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location(
    "sam_export_audit",
    Path("scripts/audit-sam-contract-awards-export.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
message = 'GET https://api.sam.gov/contract-awards/v1/download?api_key=REDACTED&token=REDACTED failed with HTTP 429: {"code":"900804","message":"Message throttled out","description":"You have exceeded your quota .You can access API after 2026-Jun-19 00:00:00+0000 UTC","nextAccessTime":"2026-Jun-19 00:00:00+0000 UTC"}'
freshness = {
    "status": "fresh",
    "evidence": "generatedAt=2026-06-18T08:43:05Z; expiresAt=2026-06-18T09:43:05Z; ttlMinutes=60",
    "generatedAt": "2026-06-18T08:43:05Z",
    "expiresAt": "2026-06-18T09:43:05Z",
    "ttlMinutes": "60",
}
rows = module.download_failure_rows(message, freshness)
by_item = {row["item"]: row for row in rows}
assert by_item["promotion-readiness"]["status"] == "quota_blocked", rows
assert "request a fresh emailed export" in by_item["promotion-readiness"]["nextAction"], rows
assert by_item["export-link-retry-window"]["status"] == "manual_required", rows
assert "expiresAt=2026-06-18T09:43:05Z" in by_item["export-link-retry-window"]["notes"], rows
module.write_download_failure_markdown(
    Path(sys.argv[1]),
    rows,
    type("Args", (), {
        "url": "https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=fixture-token"
    })(),
    message,
    freshness,
)
PY
grep -q "Link retry window: .missed; SAM reset occurs after the emailed token expiry." "$tmpdir/sam-retry-window-audit.md"
grep -q "Link freshness at audit time: .fresh." "$tmpdir/sam-retry-window-audit.md"
if grep -q "fixture-token" "$tmpdir/sam-retry-window-audit.md"; then
  echo "Retry-window SAM export audit report leaked an emailed download token." >&2
  exit 1
fi

python3 - "$tmpdir/reports/github-ci-status-audit.csv" <<'PY'
import csv
import importlib.util
from pathlib import Path
import sys

ci_csv = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.GITHUB_CI_STATUS_CSV = ci_csv
ready_release = {"status": "ready", "evidence": "test release tag points at HEAD"}

row = module.github_ci_status_row(ready_release)
assert row["status"] == "manual_required", row
assert "post-release CI audit=missing" in row["evidence"], row

ci_csv.parent.mkdir(parents=True, exist_ok=True)
fields = [
    "gate",
    "status",
    "workflow",
    "branchOrTag",
    "headSha",
    "runId",
    "runStatus",
    "conclusion",
    "url",
    "evidence",
    "nextAction",
]
with ci_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(target, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerow({
        "gate": "release-tag-target",
        "status": "ready",
        "workflow": "local-git",
        "branchOrTag": "paper-publication-readiness-2026-06-18-r167",
        "headSha": "abc123",
        "runId": "",
        "runStatus": "completed",
        "conclusion": "success",
        "url": "",
        "evidence": "tag points at current HEAD",
        "nextAction": "Keep the release tag on the exact commit used for the paper bundle.",
    })
    writer.writerow({
        "gate": "main-ci",
        "status": "ready",
        "workflow": "CI",
        "branchOrTag": "main",
        "headSha": "abc123",
        "runId": "111",
        "runStatus": "completed",
        "conclusion": "success",
        "url": "https://github.example/run/111",
        "evidence": "workflow=CI",
        "nextAction": "Retain this CI evidence with the release and DOI handoff records.",
    })
    writer.writerow({
        "gate": "release-tag-ci",
        "status": "ready",
        "workflow": "CI",
        "branchOrTag": "paper-publication-readiness-2026-06-18-r167",
        "headSha": "abc123",
        "runId": "112",
        "runStatus": "completed",
        "conclusion": "success",
        "url": "https://github.example/run/112",
        "evidence": "workflow=CI",
        "nextAction": "Retain this CI evidence with the release and DOI handoff records.",
    })
row = module.github_ci_status_row(ready_release)
assert row["status"] == "ready", row
assert "ready=3" in row["evidence"], row
assert "main=completed/success" in row["evidence"], row
assert "tag=completed/success" in row["evidence"], row

with ci_csv.open("w", newline="", encoding="utf-8") as target:
    writer = csv.DictWriter(target, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerow({
        "gate": "release-tag-target",
        "status": "ready",
        "workflow": "local-git",
        "branchOrTag": "paper-publication-readiness-2026-06-18-r167",
        "headSha": "abc123",
        "runId": "",
        "runStatus": "completed",
        "conclusion": "success",
        "url": "",
        "evidence": "tag points at current HEAD",
        "nextAction": "Keep the release tag on the exact commit used for the paper bundle.",
    })
    writer.writerow({
        "gate": "main-ci",
        "status": "blocked",
        "workflow": "CI",
        "branchOrTag": "main",
        "headSha": "abc123",
        "runId": "113",
        "runStatus": "completed",
        "conclusion": "failure",
        "url": "https://github.example/run/113",
        "evidence": "workflow=CI",
        "nextAction": "Inspect the failed GitHub Actions run and fix the repository before final submission.",
    })
row = module.github_ci_status_row(ready_release)
assert row["status"] == "blocked", row
assert "blocked=1" in row["evidence"], row
assert "main=completed/failure" in row["evidence"], row
PY

mkdir -p "$tmpdir/doi-repo/paper/sections" "$tmpdir/doi-repo/reports"
cat > "$tmpdir/doi-repo/CITATION.cff" <<'YAML'
cff-version: 1.2.0
title: "Lobby Capture Simulator"
version: "paper-publication-readiness-2026-06-18-r167"
repository-code: "https://github.com/Jacoba1100254352/lobby-capture-simulator"
url: "https://github.com/Jacoba1100254352/lobby-capture-simulator/releases/tag/paper-publication-readiness-2026-06-18-r167"
license: MIT
preferred-citation:
  type: article
  title: "Strategic Channel Substitution in Regulatory Capture"
YAML
cat > "$tmpdir/doi-repo/.zenodo.json" <<'JSON'
{
  "title": "Lobby Capture Simulator",
  "upload_type": "software",
  "related_identifiers": [
    {
      "identifier": "https://github.com/Jacoba1100254352/lobby-capture-simulator/releases/tag/paper-publication-readiness-2026-06-18-r167",
      "relation": "isIdenticalTo",
      "resource_type": "software"
    },
    {
      "identifier": "https://doi.org/10.5281/zenodo.7654321",
      "relation": "isIdenticalTo",
      "resource_type": "software"
    }
  ]
}
JSON
cat > "$tmpdir/doi-repo/paper/sections/submission-declarations.tex" <<'TEX'
\submissionsection{Data and Code Availability}
The simulator source is publicly maintained at \url{https://github.com/Jacoba1100254352/lobby-capture-simulator}. The code is released under the MIT License, and this review bundle is associated with \href{https://github.com/Jacoba1100254352/lobby-capture-simulator/releases/tag/paper-publication-readiness-2026-06-18-r167}{release r167}. Report manifests record seed and runtime provenance.
TEX
cat > "$tmpdir/doi-repo/reports/final-human-readthrough.md" <<'MD'
# Final Human Scholarly Read-Through

status: pending
signed-off-by:
signed-off-date:
reviewed-release: paper-publication-readiness-2026-06-18-r167
reviewed-commit:
doi-archive:
MD
python3 - "$tmpdir/doi-repo" <<'PY'
import importlib.util
import os
from pathlib import Path
import sys

root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.CITATION = root / "CITATION.cff"
module.ZENODO = root / ".zenodo.json"
module.DECLARATIONS = root / "paper" / "sections" / "submission-declarations.tex"
module.FINAL_READTHROUGH = root / "reports" / "final-human-readthrough.md"
os.environ["ARCHIVE_DOI"] = "https://doi.org/10.5281/zenodo.1234567"
try:
    row = module.doi_record_row()
finally:
    os.environ.pop("ARCHIVE_DOI", None)
assert row["status"] == "blocked", row
assert "configuredDOI=10.5281/zenodo.1234567" in row["evidence"], row
assert "recordedDOI=10.5281/zenodo.7654321" in row["evidence"], row
assert "make record-doi-archive" in row["nextAction"], row
PY
python3 scripts/record-doi-archive.py --root "$tmpdir/doi-repo" --doi "https://doi.org/10.5281/zenodo.1234567" >/dev/null
grep -q 'doi: "10.5281/zenodo.1234567"' "$tmpdir/doi-repo/CITATION.cff"
grep -q '"doi": "10.5281/zenodo.1234567"' "$tmpdir/doi-repo/.zenodo.json"
grep -q '"identifier": "https://doi.org/10.5281/zenodo.1234567"' "$tmpdir/doi-repo/.zenodo.json"
if grep -q '10.5281/zenodo.7654321' "$tmpdir/doi-repo/.zenodo.json"; then
  echo "old DOI identifier was retained after DOI refresh" >&2
  exit 1
fi
grep -q 'DOI archive for this review bundle is \\href{https://doi.org/10.5281/zenodo.1234567}{10.5281/zenodo.1234567}' "$tmpdir/doi-repo/paper/sections/submission-declarations.tex"
grep -q '^doi-archive: https://doi.org/10.5281/zenodo.1234567$' "$tmpdir/doi-repo/reports/final-human-readthrough.md"
grep -q '^status: pending$' "$tmpdir/doi-repo/reports/final-human-readthrough.md"
python3 - "$tmpdir/doi-repo" <<'PY'
import importlib.util
import os
from pathlib import Path
import sys

root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location(
    "external_checklist",
    Path("scripts/write-external-finalization-checklist.py"),
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.CITATION = root / "CITATION.cff"
module.ZENODO = root / ".zenodo.json"
module.DECLARATIONS = root / "paper" / "sections" / "submission-declarations.tex"
module.FINAL_READTHROUGH = root / "reports" / "final-human-readthrough.md"
os.environ["ARCHIVE_DOI"] = "10.5281/zenodo.1234567"
try:
    row = module.doi_record_row()
finally:
    os.environ.pop("ARCHIVE_DOI", None)
assert row["status"] == "ready", row
assert "DOI=present: 10.5281/zenodo.1234567" in row["evidence"], row
assert "configuredDOI=10.5281/zenodo.1234567" in row["evidence"], row
PY

python3 <<'PY'
import importlib.util
import os
from pathlib import Path

def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, Path(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

prepare = load("prepare_zenodo", "scripts/prepare-zenodo-deposit.py")
external = load("external_checklist", "scripts/write-external-finalization-checklist.py")
keys = [
    "ZENODO_ACCESS_TOKEN",
    "ZENODO_API_TOKEN",
    "ZENODO_TOKEN",
    "ZENODO_SANDBOX_TOKEN",
    "ZENODO_PRODUCTION_TOKEN",
    "ZENODO_API_BASE",
    "ZENODO_USE_PRODUCTION",
]
old = {key: os.environ.get(key) for key in keys}
try:
    for key in keys:
        os.environ.pop(key, None)
    os.environ["ZENODO_API_BASE"] = "https://sandbox.zenodo.org/api"
    os.environ["ZENODO_SANDBOX_TOKEN"] = "sandbox-token"
    assert prepare.zenodo_token() == ("ZENODO_SANDBOX_TOKEN", "sandbox-token")
    assert external.zenodo_token_status() == ("ZENODO_SANDBOX_TOKEN", True)

    os.environ.pop("ZENODO_SANDBOX_TOKEN", None)
    os.environ["ZENODO_TOKEN"] = "generic-token"
    assert prepare.zenodo_token() == ("ZENODO_TOKEN", "generic-token")
    assert external.zenodo_token_status() == ("ZENODO_TOKEN", True)

    os.environ["ZENODO_API_BASE"] = "https://zenodo.org/api"
    os.environ["ZENODO_PRODUCTION_TOKEN"] = "production-token"
    assert prepare.zenodo_token() == ("ZENODO_PRODUCTION_TOKEN", "production-token")
    assert external.zenodo_token_status() == ("ZENODO_PRODUCTION_TOKEN", True)
finally:
    for key in keys:
        if old[key] is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = old[key]
PY

mkdir -p "$tmpdir/readthrough-repo/reports"
cat > "$tmpdir/readthrough-repo/CITATION.cff" <<'YAML'
cff-version: 1.2.0
title: Lobby Capture Simulator
version: "paper-publication-readiness-2026-06-18-r167"
date-released: "2026-06-18"
YAML
cp reports/final-human-readthrough.md "$tmpdir/readthrough-repo/reports/final-human-readthrough.md"
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough.md" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
for key, value in {
    "status": "pending",
    "signed-off-by": "",
    "signed-off-date": "",
    "reviewed-release": "paper-publication-readiness-2026-06-18-r167",
    "reviewed-commit": "",
    "doi-archive": "",
}.items():
    text = re.sub(rf"(?m)^{re.escape(key)}:.*$", f"{key}: {value}", text)
if "## Scholarly Read-Through Checklist" in text:
    head, tail = text.split("## Scholarly Read-Through Checklist", 1)
    if "## Reviewer Notes" in tail:
        checklist, notes = tail.split("## Reviewer Notes", 1)
        checklist = checklist.replace("- [x] ", "- [ ] ")
        text = head + "## Scholarly Read-Through Checklist" + checklist + "## Reviewer Notes" + notes
path.write_text(text, encoding="utf-8")
PY
python3 scripts/audit-final-human-readthrough.py --root "$tmpdir/readthrough-repo" >/dev/null
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough-audit.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = {row["item"]: row for row in csv.DictReader(source)}
overall = rows["overall-final-human-readthrough"]
assert overall["status"] == "manual_required", overall
assert "blocked=0" in overall["evidence"], overall
assert rows["live-author-page-checklist-01"]["status"] == "ready", rows["live-author-page-checklist-01"]
assert rows["scholarly-readthrough-checklist-01"]["status"] == "manual_required", rows["scholarly-readthrough-checklist-01"]
PY
cat > "$tmpdir/readthrough-repo/CITATION.cff" <<'YAML'
cff-version: 1.2.0
title: Lobby Capture Simulator
version: "paper-publication-readiness-2026-06-19-r168"
date-released: "2026-06-19"
YAML
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough.md" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
for key, value in {
    "reviewed-release": "paper-publication-readiness-2026-06-19-r168",
    "author-guidelines-checked-date": "2026-06-18",
}.items():
    text = re.sub(rf"(?m)^{re.escape(key)}:.*$", f"{key}: {value}", text)
path.write_text(text, encoding="utf-8")
PY
python3 scripts/audit-final-human-readthrough.py --root "$tmpdir/readthrough-repo" >/dev/null
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough-audit.csv" "$tmpdir/readthrough-repo" <<'PY'
import csv
import importlib.util
import sys
from pathlib import Path

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = {row["item"]: row for row in csv.DictReader(source)}
checked_date = rows["author-guidelines-checked-date"]
overall = rows["overall-final-human-readthrough"]
assert checked_date["status"] == "manual_required", checked_date
assert "stale=yes" in checked_date["evidence"], checked_date
assert "releaseFreshness=stale" in checked_date["evidence"], checked_date
assert "sameDayFinalization=external_checklist" in checked_date["evidence"], checked_date
assert "same-day final-submission freshness" in checked_date["nextAction"], checked_date
assert overall["status"] == "manual_required", overall
assert "blocked=0" in overall["evidence"], overall

root = Path(sys.argv[2])
for module_name, module_path in [
    ("reggov_guidelines", "scripts/audit-reggov-guidelines-readiness.py"),
    ("submission_readiness", "scripts/audit-submission-readiness.py"),
]:
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.CITATION_CFF = root / "CITATION.cff"
    module.FINAL_HUMAN_READTHROUGH = root / "reports" / "final-human-readthrough.md"
    state = module.live_author_page_refresh_state()
    assert state["ready"] is False, (module_name, state)
    assert "stale=yes" in state["evidence"], (module_name, state)
PY
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough.md" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
text = re.sub(
    r"(?m)^author-guidelines-checked-date:.*$",
    "author-guidelines-checked-date: 2026-06-19",
    text,
)
path.write_text(text, encoding="utf-8")
PY
python3 scripts/audit-final-human-readthrough.py --root "$tmpdir/readthrough-repo" >/dev/null
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough-audit.csv" "$tmpdir/readthrough-repo" <<'PY'
import csv
import importlib.util
import sys
from pathlib import Path

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = {row["item"]: row for row in csv.DictReader(source)}
checked_date = rows["author-guidelines-checked-date"]
assert checked_date["status"] == "ready", checked_date
assert "stale=no" in checked_date["evidence"], checked_date
assert "releaseFreshness=ready" in checked_date["evidence"], checked_date
assert "sameDayFinalization=external_checklist" in checked_date["evidence"], checked_date
assert "same-day final-submission freshness" in checked_date["nextAction"], checked_date

root = Path(sys.argv[2])
for module_name, module_path in [
    ("reggov_guidelines", "scripts/audit-reggov-guidelines-readiness.py"),
    ("submission_readiness", "scripts/audit-submission-readiness.py"),
]:
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.CITATION_CFF = root / "CITATION.cff"
    module.FINAL_HUMAN_READTHROUGH = root / "reports" / "final-human-readthrough.md"
    state = module.live_author_page_refresh_state()
    assert state["ready"] is True, (module_name, state)
    assert "stale=no" in state["evidence"], (module_name, state)
PY
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough.md" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
replacements = {
    "status": "complete",
    "signed-off-by": "Test Reviewer",
    "signed-off-date": "2026-06-18",
    "reviewed-commit": "abcdef1234567890",
    "doi-archive": "https://doi.org/10.5281/zenodo.1234567",
}
for key, value in replacements.items():
    text = re.sub(rf"(?m)^{re.escape(key)}:.*$", f"{key}: {value}", text)
text = text.replace("- [ ] ", "- [x] ")
path.write_text(text, encoding="utf-8")
PY
python3 scripts/audit-final-human-readthrough.py --root "$tmpdir/readthrough-repo" >/dev/null
python3 - "$tmpdir/readthrough-repo/reports/final-human-readthrough-audit.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = {row["item"]: row for row in csv.DictReader(source)}
overall = rows["overall-final-human-readthrough"]
assert overall["status"] == "ready", overall
assert "checkedChecklistItems=17/17" in overall["evidence"], overall
assert rows["doi-archive"]["status"] == "ready", rows["doi-archive"]
PY

python3 scripts/test-source-fetchers.py

printf 'GET https://api.sam.gov/contract-awards/v1/search?api_key=REDACTED failed with HTTP 429: {"code":"900804","message":"Message throttled out","description":"You have exceeded your quota .","nextAccessTime":"2026-Jun-13 00:00:00+0000 UTC"}\n' > "$tmpdir/sam-quota.log"
python3 scripts/classify-source-failure.py sam-contract-awards "$tmpdir/sam-quota.log" --context "mode=0" --fallback-note "fallback=USAspending action rows" > "$tmpdir/sam-quota-status.csv"
python3 - "$tmpdir/sam-quota-status.csv" <<'PY'
import csv
import sys
with open(sys.argv[1], newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source, fieldnames=["source", "status", "notes"]))
assert rows[0]["source"] == "sam-contract-awards", rows[0]
assert rows[0]["status"] == "quota_blocked", rows[0]
assert "2026-Jun-13 00:00:00+0000 UTC" in rows[0]["notes"], rows[0]
assert "fallback=USAspending action rows" in rows[0]["notes"], rows[0]
PY

echo "Normalizer and table-generator tests passed."
