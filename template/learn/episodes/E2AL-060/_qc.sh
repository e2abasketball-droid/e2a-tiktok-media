#!/bin/bash
# quick QC of E2AL-060 plays (from template/)
F=${@:-tactical/plays/e2al60-*.json}
echo "== man"; python3 learn/lib/validate_man.py $F | tail -12
echo "== exchange"; python3 learn/lib/validate_exchange.py $F | tail -12
echo "== ballhandling"; python3 learn/tools/ballhandling_audit.py $F 2>&1 | tail -6
echo "== spacing"; python3 learn/tools/spacing_audit.py $F 2>&1 | tail -6
echo "== contact"; npx tsx learn/tools/ball_contact_audit.mts $F 2>&1 | grep -E "CONTACT|INTERCEPT|total|plays" | tail -8
echo "== test-play"; npx tsx scripts/test-play.mts $F 2>&1 | grep -E "FAIL|pass" | tail -12
