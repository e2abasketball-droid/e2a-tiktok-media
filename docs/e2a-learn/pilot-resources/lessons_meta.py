# Optional schema-v2 fields (contract V004: age, positions, concepts) for the 11 lessons written before V004.
# Kept separate so the reviewed lesson data in pilots_data.py / lessons_batch2.py is not rewritten.
# Concept ids must exist in docs/e2a-learn/content/concepts.json (checked by content/content_build.py).
ALL = ['guards', 'wings', 'bigs']
META = {
 'E2AL-001': {'age': 'U14+', 'positions': ALL, 'concepts': ['zone-attack-principles', 'zone-2-3']},
 'E2AL-002': {'age': 'U14+', 'positions': ALL, 'concepts': ['zone-2-3', 'zone-defense-principles']},
 'E2AL-003': {'age': 'U16+', 'positions': ['guards', 'bigs', 'wings'], 'concepts': ['spain-pnr', 'pnr-offense-reads']},
 'E2AL-004': {'age': 'U16+', 'positions': ['guards', 'bigs'], 'concepts': ['pnr-coverages', 'low-man']},
 'E2AL-007': {'age': 'U12+', 'positions': ALL, 'concepts': ['spacing-drive-kick']},
 'E2AL-009': {'age': 'U14+', 'positions': ALL, 'concepts': ['help-rotation', 'low-man']},
 'E2AL-016': {'age': 'U12+', 'positions': ALL, 'concepts': ['closeouts']},
 'E2AL-020': {'age': 'U14+', 'positions': ['guards', 'wings'], 'concepts': ['attack-closeouts', 'closeouts']},
 'E2AL-034': {'age': 'U16+', 'positions': ['bigs', 'guards'], 'concepts': ['short-roll', 'pnr-offense-reads']},
 'E2AL-038': {'age': 'U14+', 'positions': ALL, 'concepts': ['transition-defense']},
 'E2AL-047': {'age': 'U14+', 'positions': ALL, 'concepts': ['dho', 'pnr-offense-reads']},
}
