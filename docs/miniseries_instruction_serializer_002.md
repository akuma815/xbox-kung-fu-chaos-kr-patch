# Instruction/lock serializer002

This reusable serializer copies caller-authored wording into a new draft and context package. It does not generate prose, change wording, approve terms, select a build or publish a primary checkpoint. Serializer001 and its LAM artifacts remain unchanged.

## Input contract

- A project-relative UTF-8 JSON file containing a `groups` array.
- Each group has exactly `group`, `instruction`, `lock` and `notes`.
- `instruction` and `lock` are nonempty strings; `notes` is an array of strings.
- Explicit `--groups` names must match the authored array order exactly. Choose 1 through 27 complete source groups. Duplicates, missing roles, added roles, unknown groups and duplicate JSON members fail.
- The batch name is `miniseries_<label>_instructions_<three-digit revision>`. Use a new revision whenever an output already exists.

Example for the six NINJA/CHOP groups, run from the project root after the authored file exists:

```powershell
python workspace/scripts/prepare_miniseries_instruction_batch_002.py workspace/text/translation/miniseries_ninja_chop_instructions_authored_001.json miniseries_ninja_chop_instructions_001 --groups NINJA_1 NINJA_2 NINJA_3 CHOP_1 CHOP_2 CHOP_3
```

Append `--validate-only` to calculate planned outputs without writing them. Append `--check-existing` to recompute and compare existing outputs without overwriting them.

The example creates:

- `workspace/text/translation/miniseries_ninja_chop_instructions_draft_001.json`
- `workspace/text/reports/miniseries_ninja_chop_instructions_001/context.json`
- `docs/miniseries_ninja_chop_instructions_draft_001.md`

## Preserved evidence and failure gates

The serializer pins the actual English extraction, full source miniseries context, manual combat evidence001, names002, level titles001 and miniseries titles002. It retains exact source wording, raw source ranges and hashes, full English groups, supporting language records, configuration references and bounded configuration/script/level/wave evidence. Manual evidence and candidate wordings are copied exactly, without adopting them as approved terminology.

Controls and their order, blank segments, Arabic numeric sequence, trailing spaces, UTF-16LE encoding and literal double-quote counts must match. NINJA_3 has eight legitimate internal literal double quotes. They are accepted as source content; adding or removing quotes fails. Quote-count preservation alone does not approve quotation placement or meaning.

The full primary table is composed and reparsed in memory, preserving keys, framing and unselected rows. No INF, JAM, ISO, font, canonical ledger or primary checkpoint is emitted. Runtime verification, build selection, human approval and release eligibility remain false.

Every output is created exclusively, read back and checked byte-for-byte. Inputs are rehashed before and after publication. No overwrite is allowed.

## Existing source limits

- The source ISO identity is inherited from the pinned source audit. This serializer verifies the bounded objects.txt member, not the whole ISO.
- Some groups explicitly have no wave-file link. Those nulls are preserved.
- LUCY_3 names the candidate level `warehouse_deleted_scene`, but the source audit has no corresponding bounded level block. This is recorded as an unresolved candidate instead of inventing a block or claiming runtime reachability.
- Layout, semantic decisions, glyph coverage, consumer capacity and runtime remain independent gates.

Tests use temporary exact-source identity fixtures, not newly authored translations. No identity fixture is published as a project draft.
