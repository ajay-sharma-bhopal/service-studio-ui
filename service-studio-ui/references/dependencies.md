# Add or remove a dependency (Manage Dependencies)

1. **Architecture check — before ticking anything.** Use the module name suffixes and the app layers you know (the servicestudio MCP can help) to check the direction of the reference:
- **OK:** End-User → Core (`_CS`, `_BL`, `_IS`, …) → Foundation/Library (`_Lib`, `_Th`, `_Pat`, Forge, `(System)`).
- **Stop and ask the user first** if the reference goes **upward** (a Core or Foundation module referencing an End-User module), **sideways** between two End-User modules, or would create a **cycle** (the producer already references the consumer, directly or through other modules).
- If you can't tell the layers apart from the names, say what you're unsure about and ask; don't guess.
2. Save open work first: end any MCP edit session on the module (merge it if it has changes).
3. Select the module's tab, check it with `listOpenModules`. Take a picture of the main window and `click` the plug icon in its toolbar. `windows` then shows the dialog's handle.
4. **One command per producer:** `ss_bg.py deps --window <dialog> --producer <Producer> --out steps.png <Element> <Element>…`. It waits for the lists (up to 90 s), ticks each element that matches exactly one row, leaves ticked ones alone and reports each result. For AbortTransaction, CommitTransaction or GetUserId the producer is `(System)`; never tick its `Role`.
5. **Read the names in `steps.png`.** The script counts rows, it can't read them.
6. Click **Apply** (575,626) after each producer, even when more follow. Cancel is at (768,626). Applying takes a few seconds. Then open the dialog again for the next producer.
7. **Check in the model** with an MCP probe. An entity that shows only its Id wasn't really ticked: tick the entity itself.

**Typing dropped characters** (the search box shows "Fu" or "Notiion", or `deps` says no module matches): read the picture, then `click` the producer's row in the left list and `type` only into the right search box.

**"More than one row matches":** a short name like `Project` also finds `Project_Write`. Take a `shot`, find the row of the element itself, `click` its box, take another picture.

- **Not found?** If the search shows nothing, report "<element> not found in <producer>, or it isn't public" and move on to the next element. Don't tick a similarly named element unless the user confirms it. Making the element public means editing the producer, which is out of scope unless the user asks.
- To remove a dependency, untick the element instead. Service Studio refuses to remove one that is still in use and lists the usages. Report that to the user rather than forcing it.
- Places are for the dialog at 826 x 660 (Service Studio 11.55). At another size `deps` stops: use `shot`, `type` and `click`.
- A partly ticked (–) parent folder is normal.
