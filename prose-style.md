# Prose style

Every doc, code comment, docstring, and plan summary describes the system as it
is designed. Not how it got there, not what it replaced, not why the author
chose it over something else.

Applies to all prose in the repo: markdown, comments, docstrings, PR bodies,
plan files. A commit message describes a change by definition; the rule still
governs how its body is framed.

## The rule in three parts

**State, not history.** Describe what is true now. No past state, no correction
tone — even when the change is a correction of work from the same session.

**Constraint, not defence.** Give the reasoning a reader needs to do the task.
Leave out the argument for the decision against alternatives, and any
explanation of why the document is shaped the way it is.

**Short.** A comment is one or two lines. Reasoning that needs a paragraph
belongs in a doc, not in source.

## Phrasings that mean the rule is being broken

- "previously", "used to", "no longer", "now uses"
- "this fixes", "this prevents the bug where", "without this it would"
- "changed from X to Y", "was moved here", "renamed"
- "deliberately not included", "note that we chose", "the reason this is here"
- any sentence whose subject is the document — "this guide lists…", "these
  appear here only so that…", "ignore that"

## Examples

Write `// Bounded — this becomes a Mongo skip.`
Not five lines with example URLs and the collection sizes they would scan.

Write `// A page past the end is an empty slice.`
Not the range string it used to print.

Write `// The key is read per call, so one set after import is picked up.`
Not "fixes the old bug where the key was cached at import".

Write "SERP results are interchangeable, so this bounds the wait to ~20s per page."
Not "worst case here is 1 × 20s rather than the default 3 × 90s".

Write "Write to `char_target`."
Not "the hard caps are not published here because they sit far above the target
and would mislead".

Write "No hashtags and no closing call-to-action."
Not a paragraph on why this platform does not reward a follow ask.

## Why

These files are read by someone meeting the system for the first time.
Correction-tone language makes a settled design read as unstable, and spends the
reader's attention on a state that no longer exists. A long comment is skipped,
so the constraint it carries is lost.
