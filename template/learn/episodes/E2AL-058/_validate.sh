#!/bin/bash
# E2AL-058 validators (from template/): engine motion/ball (validate.py), the 2-1-2 3/4 press rules (validate_press212.py),
# generic tactical checks (test-play.mts), ball audits, spacing.
P=${@:-tactical/plays/e2al58-*.json}
mkdir -p /tmp/e2al58/qc
python3 learn/lib/validate.py $P --json /tmp/e2al58/qc/validate.json | tail -1
python3 learn/lib/validate_press212.py $P --json /tmp/e2al58/qc/validate_press212.json | tail -1
npx tsx scripts/test-play.mts $P --report /tmp/e2al58/qc/test-play.json | tail -1
python3 learn/tools/ballhandling_audit.py $P --json /tmp/e2al58/qc/ballhandling.json | tail -1
npx tsx learn/tools/ball_contact_audit.mts $P --json /tmp/e2al58/qc/contact.json | tail -1
npx tsx learn/tools/ballgrip_audit.mts $P --json /tmp/e2al58/qc/ballgrip.json | tail -1
python3 learn/tools/spacing_audit.py $P --json /tmp/e2al58/qc/spacing.json | tail -1
