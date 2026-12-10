#!/bin/bash
# E2AL-049 validators (from template/): engine motion/ball (validate.py), press-break FIBA (validate_pb.py), the E2AL-045
# 1-3-1 3/4 press rules (validate_press131.py), generic tactical checks (test-play.mts), ball audits, spacing.
P=${@:-tactical/plays/e2al49-*.json}
mkdir -p /tmp/e2al49/qc
python3 learn/lib/validate.py $P --json /tmp/e2al49/qc/validate.json | tail -1
python3 learn/lib/validate_pb.py $P --json /tmp/e2al49/qc/validate_pb.json | tail -1
python3 learn/lib/validate_press131.py $P --json /tmp/e2al49/qc/validate_press131.json | tail -1
npx tsx scripts/test-play.mts $P --report /tmp/e2al49/qc/test-play.json | tail -1
python3 learn/tools/ballhandling_audit.py $P --json /tmp/e2al49/qc/ballhandling.json | tail -1
npx tsx learn/tools/ball_contact_audit.mts $P --json /tmp/e2al49/qc/contact.json | tail -1
npx tsx learn/tools/ballgrip_audit.mts $P --json /tmp/e2al49/qc/ballgrip.json | tail -1
python3 learn/tools/spacing_audit.py $P --json /tmp/e2al49/qc/spacing.json | tail -1
