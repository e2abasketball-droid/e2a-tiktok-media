#!/bin/bash
# E2AL-055 validators (from template/): engine motion/ball (validate.py), press-break FIBA (validate_pb.py), inbounder
# FIBA rules (validate_inb.py, new), diamond (validate_press.py), 2-2-1 (validate_press221.py), man / screens
# (validate_man.py), generic tactical checks (test-play.mts), ball audits, spacing.
P=${@:-tactical/plays/e2al55-*.json}
mkdir -p /tmp/e2al55/qc
python3 learn/lib/validate.py $P --json /tmp/e2al55/qc/validate.json | tail -1
python3 learn/lib/validate_pb.py $P --json /tmp/e2al55/qc/validate_pb.json | tail -1
python3 learn/lib/validate_inb.py $P --json /tmp/e2al55/qc/validate_inb.json | tail -1
python3 learn/lib/validate_press.py $(ls $P | xargs grep -l '"1-2-1-1"') --json /tmp/e2al55/qc/validate_press.json | tail -1
python3 learn/lib/validate_press221.py $(ls $P | xargs grep -l '"2-2-1"') --json /tmp/e2al55/qc/validate_press221.json | tail -1
python3 learn/lib/validate_man.py $(ls $P | xargs grep -l 'man-to-man full court') --json /tmp/e2al55/qc/validate_man.json | tail -1
npx tsx scripts/test-play.mts $P --report /tmp/e2al55/qc/test-play.json | tail -1
python3 learn/tools/ballhandling_audit.py $P --json /tmp/e2al55/qc/ballhandling.json | tail -1
npx tsx learn/tools/ball_contact_audit.mts $P --json /tmp/e2al55/qc/contact.json | tail -1
npx tsx learn/tools/ballgrip_audit.mts $P --json /tmp/e2al55/qc/ballgrip.json | tail -1
python3 learn/tools/spacing_audit.py $P --json /tmp/e2al55/qc/spacing.json | tail -1
