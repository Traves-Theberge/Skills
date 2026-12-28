# Log

## 2026-12-27

* **Mistake**: Reading "it's all yours" as leave to use the owner's mouse and keyboard. They only meant that the work could go on. **Fix**: the screen method needs a clear yes to "may I take your mouse now?". While the background connection is off, wait.
* **Mistake**: Driving Chrome with `orca computer` on Windows. Most clicks brought Chrome to the front, and the owner's typing landed in the prompt box, on Scheduled too, where Enter creates a task. **Fix**: `chrome-devtools` with `--autoConnect`, in an own background tab.
* **Mistake**: Working in a tab the owner was using. They moved to another page in the middle of a step. **Fix**: open an own tab, and use only its ID.
* **Mistake**: Clicking an entry while its menu was still sliding in. The Google Drive picker opened instead of Create images. **Fix**: read until two readings agree, find by label, then check the result.
* **Mistake**: Taking `ok` for proof. Expanding "More tools" reported success, but the picture showed the submenu shut. **Fix**: read the page again after every action.
* **Mistake**: Looking for the prompt box as "any edit field". An open file window has such fields too, one for each file name. **Fix**: name the box, and never use the file window.
* **Mistake**: Looking for the model button on Images. It isn't there while Create images is on. **Fix**: each page has its own list of controls.
* **Mistake**: Printing the whole page. It starts with the titles of the owner's chats. **Fix**: leave the sidebar out.
* **Creation**: First map of the pages and menus.
