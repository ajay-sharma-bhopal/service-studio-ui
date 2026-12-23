# Keyboard shortcuts (Service Studio 11, Windows)

Source: the official list, [Service Studio shortcuts](https://success.outsystems.com/documentation/11/building_apps/service_studio_shortcuts/). In Service Studio, Ctrl+Shift+K shows it.

**When keys work.** Keys only reach the window that has focus. `ss_bg.py` sends window messages, and those don't deliver keys (Ctrl+F4 was tried). So use keys only through windows-mcp `Shortcut`, with Service Studio in front (`references/windows-mcp.md`). Say first that you are about to use the keyboard. Before any key, check on a picture that the right window and the right tab are in front: every key acts on the active tab. In the background, use the script command or the MCP tool from the table instead.

## Useful for automation

| Keys | Does | Background way (no keys) |
|---|---|---|
| Ctrl+F4 | Closes the active module tab. With unsaved changes it asks Save / Don't Save / Cancel first | `ss_bg.py closetab --window H <module>`, or MCP `closeModule` for a tab you opened |
| Ctrl+Tab / Ctrl+Shift+Tab | Next / previous tab | `ss_bg.py tabs --window H <index>` |
| Ctrl+Shift+T | Reopens the last closed tab | MCP `openModule` |
| Ctrl+O | Open from Environment | MCP `searchApps` + `openModule` |
| Ctrl+Q | Manage Dependencies | Plug icon on the toolbar (`click`) |
| Ctrl+R | Refresh all, inside Manage Dependencies (elsewhere it is Find and Replace) | MCP `omlRefreshReferences` |
| Ctrl+Shift+D | Remove unused references | Model API `eSpace.RemoveUnusedDependencies()` |
| Ctrl+M | Compare and merge with the published version | MCP `omlMerge` |
| Ctrl+S | Save | Saved by merge and publish |
| Ctrl+1 / 2 / 3 / 4 | Processes / Interface / Logic / Data tab | Click the tab |
| F12 / Ctrl+F12 | Find usages in this module / in all modules | MCP `getReferrers` |
| Ctrl+F | Search | MCP reads |
| Ctrl+Enter / Esc | Main button / close the open dialog | `click` the button / `ss_bg.py close` |
| F2 | Rename the selected element | Model API |
| Alt+Left / Alt+Right | Back / forward | |

## Never

- **F5 and Shift+F5 (1-Click Publish)**: they skip the project's checks (rule 7). Publish only with the deploy script or `omlPublish`.
- F6 / F7 (debug) and Ctrl+D, Ctrl+H, Ctrl+Up: the same keys mean different things in different editors.
