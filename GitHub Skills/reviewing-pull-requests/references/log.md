# Change Log

## 2026-12-29

* **Mistake**: A review was posted although a push had come in: the pull request shows it only some seconds later. **Fix**: the tool asks the branch as well.
* **Mistake**: GitHub lists linked issues only for the default branch, so the criteria were missing. **Fix**: the tool also reads "Closes #12" in the text.
* **Mistake**: A criterion could be left out without anybody noticing. **Fix**: they are filled in from the issue, and each needs a result.
* **Mistake**: The proof stayed in the file, and the author never saw that a finding had been run. **Fix**: it stands in the comment.
