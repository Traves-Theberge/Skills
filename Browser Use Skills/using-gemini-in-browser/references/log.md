# Change Log

## 2026-12-28

* **Mistake**: `result download` failed right after a 2688 x 1512 picture was finished. **Fix**: run only `result download` again. The picture is there; never send the prompt again.
* **Mistake**: Taking the newest file in Downloads for ours. The owner was downloading at the same moment, and their video was moved into the project under our name. It was put back. **Fix**: the tool compares the size of each new file with what the page handed over. If the page gives no size, it takes a new file only when it is the only one: look at the result. It copies now, and never moves: the original stays in Downloads.
* **Mistake**: Knowing only one wording of Gemini's own errors. "I'm having a hard time fulfilling your request" and "can't generate the image right now (no tool calls remaining)" passed for finished pictures. **Fix**: `result wait` knows them.
* **Mistake**: Reading an answer as soon as its buttons were there. The words came a moment later, and an error passed for a picture. **Fix**: `result wait` waits until the words stop changing.
* **Mistake**: `result wait` said OK, and then the tab was on Gemini's home page without the answer. **Fix**: it checks that the answer is still there. Note the chat's address once it has one: right after sending, it can still be `/image`.
* **Mistake**: One try at attaching a file. On a busy computer the menu shut itself first: "Failed to upload file". **Fix**: the tool opens the menu again and tries once more.
* **Mistake**: Typing into the first text box of a page. A document in the canvas is one too, and would have been overwritten. Seen before it happened. **Fix**: the tool never takes "Canvas editor" for the prompt box.
* **Mistake**: Taking the tools of the last selection for those of the new one. The request was lost. **Fix**: `canvas select` clears the old selection first.
* **Test**: A fresh agent changed one eye of a cat with marks, in one picture, by the instructions alone. It tripped over these: `mark file` asked for a tab, the last word of a note became its colour, the sample prompt named green for every case, the size changed, and there was no way to compare or to choose the file's name. **Fix**: all of them.
* **Mistake**: Pressing Share on a canvas to see its menu. It has none: the page was public at once. The link was deleted. **Fix**: the tool refuses every Share without `--public`, and only a request to share gives that.
* **Mistake**: Taking an answer for good because it was finished. It said "I seem to be encountering an error". **Fix**: `result wait` reports that.
* **Mistake**: Looking for ` modal` to find a question. Deleting a notebook asks in a `dialog` without it. The script moved on, and nothing was deleted. **Fix**: look for `dialog`, and check afterwards that the thing is gone.
* **Mistake**: One list of names for the prompt box. Canvas calls it "Let's write or build together", and a notebook calls the input menu "Upload & tools". **Fix**: the tool knows both.
* **Mistake**: Looking for Download below every answer. A song has its own menu, a canvas has Export, a report has neither. **Fix**: `result download` and `result report`.
* **Mistake**: Running commands in two tabs at the same moment to save time. Chrome takes one command at a time, and all of them became slower or failed. **Fix**: only the waiting can overlap.
* **Mistake**: `menu tree` said OK for a menu that had shut itself and showed nothing. **Fix**: an empty menu isn't proof.
* **Mistake**: Attaching a marked PNG of 6 MB. It wasn't there after 40 seconds. **Fix**: save marks as `.jpg`.
* **Mistake**: Looking for a sidebar button while the sidebar was collapsed. More navigation options, Notebooks and Filter don't exist then. **Fix**: the tool opens the sidebar when it can't find a button.
* **Mistake**: Noting that there is one picture editor. There are two, and the one with Sketch and Text was missed. **Correction**: a reload doesn't bring it back. **Fix**: `mark file`.
* **Mistake**: Pressing a second time when the answer was unclear. The first press had already deleted the object. **Fix**: the tool presses once, and says so when it isn't sure.
* **Mistake**: Taking the answer before for the new one, because both have the same buttons. **Fix**: count the answers before sending.
* **Mistake**: Using an object's exact name again. Gemini names the objects anew for each picture. **Fix**: use a word.
* **Mistake**: Looking for the tools editor's send button by name. It has none. A fresh agent got stuck there. **Fix**: `edit` finds it.
* **Mistake**: One prompt file for all tabs. Two jobs could mix. **Fix**: one for each `GEMINI_TAB`. Downloads still share one folder: don't download in two tabs at once.
* **Mistake**: Writing that Aspect ratio appears only after the first picture. A fresh agent saw it before. **Fix**: corrected in Images.
* **Mistake**: Pressing a button in a hidden tab. Chrome slows it down, and the press ended with "did not become interactive". **Fix**: the tool then presses it from inside the page.
* **Mistake**: Reading a page before its buttons were there. **Fix**: the tool waits up to 6 seconds for the control.

## 2026-12-27

* **Mistake**: Pressing the first "More options". It belonged to a chat in the sidebar, and its menu has Delete. **Fix**: search the page first, and never fall back to the sidebar for that name.
* **Mistake**: Looking for "Select" and hitting "Selected model". **Fix**: a whole name wins over the start of a name.
* **Mistake**: Trusting `fill` in the prompt box. It says "Successfully filled", but long texts are lost and old text stays. **Fix**: select everything, wait a moment, insert the text from inside the page, then compare all of it.
* **Mistake**: Taking a new chat for empty. An old draft appears in every new chat. **Fix**: `compose prompt` replaces the box, and `compose send` compares it again.
* **Mistake**: Pressing "Search chats" while mapping. It opens a window over the page, and everything after it fails. **Fix**: look for ` modal` in the snapshot, and close it.
* **Mistake**: Reading a menu as soon as it opens. Some entries come late, and landed in the wrong branch. **Fix**: wait until it stops growing.
* **Mistake**: Looking for a finished picture as "Expand image". The button later takes the picture's description as its name. **Fix**: use "Edit image".
* **Mistake**: Looking for "Download". It is an entry of Show more options. **Fix**: `result download`.
* **Mistake**: Writing down keyboard shortcuts from a list without its repeated keys. **Fix**: copy such lists whole.
* **Mistake**: Reading "it's all yours" as leave to use the owner's mouse and keyboard. They only meant that the work could go on. **Fix**: the screen method needs a clear yes to "may I take your mouse now?". While the background connection is off, wait.
* **Mistake**: Driving Chrome with `orca computer` on Windows. Most clicks brought Chrome to the front, and the owner's typing landed in the prompt box, on Scheduled too, where Enter creates a task. **Fix**: `chrome-devtools` with `--autoConnect`, in an own background tab.
* **Mistake**: Working in a tab the owner was using. They moved to another page in the middle of a step. **Fix**: open an own tab, and use only its ID.
* **Mistake**: Clicking an entry while its menu was still sliding in. The Google Drive picker opened instead of Create images. **Fix**: read until two readings agree, find by label, then check the result.
* **Mistake**: Taking `ok` for proof. Expanding "More tools" reported success, but the picture showed the submenu shut. **Fix**: read the page again after every action.
* **Mistake**: Looking for the prompt box as "any edit field". An open file window has such fields too, one for each file name. **Fix**: name the box, and never use the file window.
* **Mistake**: Writing that Images has no model button. The old method didn't see it. **Fix**: check with a fresh snapshot before noting that something is missing.
* **Mistake**: Printing the whole page. It starts with the titles of the owner's chats. **Fix**: leave the sidebar out.
* **Creation**: First map of the pages and menus.
