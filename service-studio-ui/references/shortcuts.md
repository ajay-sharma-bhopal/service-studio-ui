# Keyboard shortcuts (Service Studio 11, Windows): only what the MCP can't do

Source: the official list, [Service Studio shortcuts](https://success.outsystems.com/documentation/11/building_apps/service_studio_shortcuts/) (Ctrl+Shift+K in Service Studio). Everything else on it has an MCP or Model API way: open (`openModule`), merge (`omlMerge`), refresh references (`omlRefreshReferences`), remove unused dependencies, find usages (`getReferrers`), rename, search, publish. Use those, not keys.

**When keys work.** Keys only reach the window that has focus; `ss_bg.py` can't send them (Ctrl+F4 was tried). Use windows-mcp `Shortcut` with Service Studio in front (`references/windows-mcp.md`), say first that you are about to use the keyboard, and check on a picture that the right window and tab are in front: every key acts on the active tab.

| Keys | Does | Without keys |
|---|---|---|
| Ctrl+F4 | Closes the active module tab, also one the MCP didn't open. Unsaved changes: Service Studio asks Save / Don't Save / Cancel | `ss_bg.py closetab --window H <module>` |
| Ctrl+Tab / Ctrl+Shift+Tab | Next / previous tab | `ss_bg.py tabs --window H <index>` |
| Ctrl+Q | Opens Manage Dependencies (adding a dependency has no MCP way) | Plug icon on the toolbar |
| Ctrl+Enter / Esc | Main button / closes the open dialog | `click` the button, `ss_bg.py close` |
| Ctrl+1 / 2 / 3 / 4 | Processes / Interface / Logic / Data tab, to show the user something | Click the tab |
| Ctrl+Period | Selects the open element in the elements tree | |
| Alt+Left / Alt+Right | Back / forward between opened elements | |

**Never:** F5 and Shift+F5 (1-Click Publish skips the project's checks, rule 7), F6 / F7 (debug).
