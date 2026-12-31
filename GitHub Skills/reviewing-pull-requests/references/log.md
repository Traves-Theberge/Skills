# Change Log

## 2026-12-30

* **Change**: Each finding says "Blocking" or "Non-blocking", the summary says what blocks merging, and a question can stand on its line.
* **Mistake**: GitHub stores a reply in a thread as a review without a text. After the answers, the second review no longer knew what had changed. **Fix**: only reviews with a text count.
* **Mistake**: A finding that was fixed and came back would have been taken for the old one and not posted. **Fix**: each older finding gets a state with a proof.
* **Mistake**: "No Objections" passed with an unmet criterion, and a failed check of GitHub could be left out. **Fix**: the verdict has to fit, and the checks are filled in.

## 2026-12-29

* **Mistake**: A review was posted although a push had come in: the pull request shows it only some seconds later. **Fix**: the tool asks the branch as well.
* **Mistake**: GitHub lists linked issues only for the default branch, so the criteria were missing. **Fix**: the tool also reads "Closes #12" in the text.
* **Mistake**: A criterion could be left out without anybody noticing. **Fix**: they are filled in from the issue, and each needs a result.
* **Mistake**: The proof stayed in the file, and the author never saw that a finding had been run. **Fix**: it stands in the comment.
