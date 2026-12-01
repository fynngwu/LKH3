# Knowledge dependency graph

Maintained by the Lead from the `Dependencies` field of each knowledge record.
An edge `A -> B` means record A depends on record B (or on an external result,
shown as `A -> [EXT: citation]`).

## Node index

| ID | type | route | one-line statement | status |
|---|---|---|---|---|
| — | — | — | (populated as records appear) | — |

## Edges

```
(empty at programme start; labs append records and cite IDs)
```

## How to keep this usable

* Every record's Dependencies section must list IDs it genuinely uses, not vague
  references.
* The Lead rebuilds this file periodically from the record files with
  `tsp/mathtools`-independent grep (concatenate Dependencies sections). Labs do
  not edit this file; they maintain their records.
