# Create a new application or module (consent required)

Use `ss_bg.py` (`shot`, `click`, `type`) for these steps. The background way works for every step here (seen on 11.55): take a picture after each one, and fall back to `windows-mcp.md` when a step gets stuck.

Creating an application or module adds it to the shared environment, where everyone can see it. Removing it again means deleting it in Service Center, so it isn't easily undone. That's why this flow needs **explicit consent for the exact details**, every time.

**Consent gate (do this before any Create click):**
1. Collect the details. Ask for anything missing; don't invent names.
   - **New application:** name, application type (Reactive Web App, Phone App, Tablet App or Service), and template/theme if the user cares. Description and icon are optional.
   - **New module:** the application it goes into, module name, and module type (Reactive Web App, Blank, Service, Library, Extension, …).
2. **Check the name is free.** Search both with the MCP (`searchApps`). If it already exists, stop and tell the user. Don't create a near-duplicate.
3. **Check the naming convention.** If the name doesn't fit the layer the user describes (for example a Core module without `_CS`/`_BL`, or a Library without `_Lib`), point it out and suggest a name, but use whatever the user decides.
4. **Show a summary and ask for a yes**, for example: "Create module **Foo_CS** (type: Service) in application **Foo**, on <environment>? (yes/no)". Only an explicit yes to that summary counts. A general "go ahead" from earlier in the conversation, or consent for a different name or type, does not. If the user changes any detail, ask again.

**Create a new application** (only after a yes):
1. On the environment tab, click the **New Application** tile, the first tile in the application grid. The dialog opens blank and takes a few seconds to fill in.
2. **"How do you want to start?"** Click **From scratch** (or **From an app** if the user asked for a ready-made app), then **Next** at the bottom right.
3. **"What are you building?"** Click the type card (Reactive Web App, Tablet App, Phone App; scroll for External Web Portal, Plugin, Service), then **Next**.
4. **"Fill in your app's basic info"**: type the **Name** (`clear: true`), plus Description and color/icon only if the user gave them. Service Studio 11.55 has no separate template step here. Check the name on a picture.
5. Click **Create App**. The dialog greys out for 5–15 s. **Creating the app registers it on the server right away**, so it's in the environment from this point.
6. The application page opens, showing the app name with Edit / Delete / Download buttons and a **Modules** form already prefilled: Module name = the app name, type = the app's type. If the user wants that first module, check both fields against the approved summary and continue with **Create a new module** at step 3. The module was part of the same consent only if your summary listed it. If not, click **Cancel** on the form.

**Create a new module** (only after a yes):
1. Open the target application's page: on the environment tab, search for the application in "Search Applications…" and click its tile. Check on a picture that it's the right application.
2. Click **Add Module** (or **Create Module** if the application is empty).
3. Enter the module **name** (`clear: true`) and choose the module **type**. Check both on a picture against the summary the user approved. If anything differs, fix it before going on.
4. Click **Create Module**, then take a screenshot. The first click sometimes only focuses the form (the name field loses its highlight but nothing else happens). If no new tab has appeared after about 5 s, click once more. Never click more than twice, and check the tab strip first so you don't create a duplicate.
5. It's done when a new tab titled `* <Module> (<App>)` opens with **1-Click Publish** at the top. A new Reactive module shows MainFlow, Common and Layouts, plus OutSystemsUI, Charts and Maps references.
6. **The new module isn't on the server yet.** The `*` means it exists only in this Service Studio session until its first publish; only the application is already on the server. Say this in the report.
7. **Don't publish.** Publishing the new module is a separate decision (rule 7 in `SKILL.md`), which needs its own consent. If the user doesn't want the module, close the tab and pick **Don't Save** (only when they say so). The empty application then stays on the server until someone deletes it.

Labels on these screens can differ slightly between Service Studio versions. If a button isn't where this flow says, find it on a picture by its label. If you can't, stop and describe what you see; don't click around guessing.

**Traps seen on 11.55:**
- A window holds 12 module tabs. When it is full, a new module opens in **another** Service Studio window, where someone else may be working. Count the tabs first and ask the user which one may close.
- The module list of an application reloads several seconds after you return to it. Wait for it before a click, or the click opens a listed module.
- Long text in a multi-line field can be cut off. Set long descriptions through the MCP.
- **Move a module to another application** (needs consent like a new one): the arrow button on its row of the application page. Its key and its consumers stay the same.
