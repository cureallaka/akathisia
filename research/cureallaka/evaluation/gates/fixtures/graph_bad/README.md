# graph_bad — deliberately invalid fixtures

Every file here violates something specific. `../../test_gate0.sh` runs Gate 0 against this vault
and asserts each rule in `../expected_bad.txt` still fires.

**Do not fix these files.** They are broken on purpose. If a rule here starts passing, either the
validator regressed or the schema changed — both need a deliberate decision, not a quiet edit.

Adding a rule to Gate 0 means adding a fixture here and a matching line in `expected_bad.txt`.
