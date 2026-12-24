# windows-mcp: the user's real mouse and keyboard

Only for a step where the background script is stuck, or when the MCP has no `openModule` / `closeModule` (contract below 3). Say that you are about to use the mouse, and stop if the user is using it.

## Setup

- The **windows-mcp** server registered in Claude Code. It provides the `mcp__windows-mcp__*` tools: Screenshot, Click, Type, Wait and so on. One way to install it:
  `pip install --user uv`, then `claude mcp add windows-mcp --scope user -- <path-to>\uvx.exe --python 3.13 windows-mcp serve --transport stdio --exclude-tools "PowerShell,Registry"`
  - **Keep the tool set small.** This skill only needs UI tools (Screenshot, Click, Type, Wait, Shortcut, App, DisplayInventory). Excluding PowerShell and Registry means a misread screen or a prompt injection can't run commands or change system settings. Exclude any other non-UI tools your windows-mcp version exposes (file or process tools, for example) too.

If the windows-mcp tools aren't available, say so and stop.

## Working with the screen

- **Find the monitor first.** Run `DisplayInventory` once, or check `local-setup.md` if it exists. Then take screenshots of only the display Service Studio is on (`Screenshot` with `display: [n]`). That's much faster than the whole desktop.
- **Scale coordinates.** Screenshots are often downscaled. The result reports a scale factor; multiply image coordinates by it before clicking.
- **Avoid full `Snapshot` with the UI tree.** It walks every open window (Word, browsers…) and often hits its element cap before reaching Service Studio. Use it only when a screenshot can't show you what you need.
- **Don't rely on `WaitFor text_exists`.** It doesn't see Service Studio's (Avalonia) dialog text reliably and times out even when the text is visible. Use `Wait` (2–10 s) followed by a `Screenshot` instead.
- **Focus.** If you paused to ask the user something, Service Studio may have lost focus, so your next click may only bring the window back to the front. Verify every important click on a screenshot.
- **Right tab first.** When more than one module is open, every module-level action (Ctrl+Q, publish, close) applies to the *active* tab. Before any of them, check on a screenshot that the active tab's title is the target module. If not, click that module's tab and check again.

## Open a module from the server (old MCP only)

1. Bring Service Studio to the front (`App` mode `switch`, name `Service Studio`) and take a screenshot.
2. **Already open?** If the module already has a tab in the tab strip, click that tab instead of opening it again, and say so in your report.
3. Open the **Open from Environment** dialog with **Ctrl+O**. This is the fastest route, and it works from any tab. If the shortcut doesn't respond, go to the environment tab (titled "<Environment> - <host>") and click **Search Modules**, the button at the bottom of the left panel under "Recent modules". The dialog shows "Getting modules information…" for a few seconds. **Always open from the server this way.** Don't click entries in the Recent modules list or open local .oml files, even when the module is listed there: the user wants the latest server version.
4. Type the name into the search box at the top of the dialog, using `clear: true`. The list filters **2–4 s after** you type, so wait before reading the results. An unfiltered A–Z list just means it hasn't caught up yet.
5. **Resolve informal names.** Users say things like "the foo go module". Match the name without spaces or case (`FooOnGo`). If several modules match (`_BL`, `_Sync`, `_Theme`, `_CS`, …), open the one with **no suffix**, which is usually the app's main/UI module. Tell the user which one you opened and list the siblings, so they can redirect you in one word. If nothing matches, say so and list the closest names; don't open a guess.
6. Double-click the row. A new tab opens and "Getting references from …" runs for about 15–30 s.
   - **Several modules at once:** Ctrl+click each row in the dialog, then click **Open**. Each opens in its own tab. Keep the total open modules within about 8–10.
7. It's done when the progress dialog is gone and the toolbar at the top center shows **1-Click Publish** or **Open in browser**. The status bar then shows "<Module> uploaded on <date> by <user>"; include that in your report.

## Close a module (old MCP only)

1. **Pick the right tab.** Find the module's tab in the tab strip at the top of the window. Check the title on a screenshot, especially when several modules are open or the names are similar (`Foo` vs `Foo_CS`). Only the user's named module gets closed.
2. Click the **×** on that tab. (Hover over the tab first if the × is hidden until hover.)
3. If there are unsaved changes (`*` in the tab title), a prompt appears with **Save** (saves a local .oml file, does not publish), **Don't Save** (discards), and **Keep Open**. Neither Save nor Don't Save publishes. If the user didn't say which they want, ask them. **Never pick Don't Save on your own**: it throws away work, including dependencies just added in Manage Dependencies.
4. If you asked the user, see **Focus** above: your next click may only re-focus the window, so the prompt disappears but the tab stays open. Take a screenshot. If the tab is still there, click × again and pick the option again.
5. It's done when the tab is gone and the environment tab (or another module tab) is showing.
6. **Closing several modules:** repeat steps 1 to 5 one tab at a time, checking each title. Don't use "close all" style options unless the user asked for all of them to close.

## Show something to the user

- To show the user something in the UI, use the search box: the magnifier icon at the top right, or Ctrl+F. Type the name and double-click the result.
