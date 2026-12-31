# Change Log

## 2026-12-30

* **Change**: Implementation Notes are required on features, bugs and tasks: where to start, how to check, what not to change. A fresh agent then built a feature from the issue alone.
* **Change**: `load` writes the present text of an issue or pull request as a draft.
* **Mistake**: `similar` found nothing for "filter", while an issue said "search". **Fix**: try other words for the same thing, and read the last titles.
* **Mistake**: "Given that file" lost its meaning when the criterion was copied into the pull request. **Fix**: each criterion stands alone.

## 2026-12-29

* **Mistake**: One place in the bug scaffold didn't begin with a capital, so nobody noticed when it stayed open. **Fix**: a test looks at every place of every scaffold.
* **Mistake**: The pull request template for people had its criterion ticked already, and didn't say what is optional. **Fix**: `scaffold` unticks it and says so.
* **Mistake**: `labels` was run without `--rename`. The old and the new label then stood side by side, and one can't become the other any more. **Fix**: it says so, and the guide says to use it the first time.
* **Mistake**: "If it needs 'and', make two", while the owner had asked for one. **Fix**: propose it. The owner decides.
