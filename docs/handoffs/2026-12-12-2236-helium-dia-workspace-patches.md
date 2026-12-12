# Handoff: Helium power-browser (workspaces + Dia UI) quilt patches

Date: 2026-12-12 22:36. Project root: `F:\Apps\helium-windows-main` (NOT a git repo; `build\src` not checked out; `helium-chromium/` submodule empty).
Source of this handoff: Gemini/Antigravity swarm history in `C:\Users\Apprentas\OneDrive - aprentas.com\Desktop\handoff.txt` + swarm UI screenshot. This session did not verify file state; everything below is as reported by the swarm.

## Goal
Personal Windows-x64 Chromium browser forked from `imputnet/helium-windows` (Chromium 159.0.8154.58): Helium speed/no-Google + Shift-style isolated workspaces + Dia-inspired sidebar. No AI, no cloud sync, no cross-platform. Changes delivered as modular quilt patches in `patches/custom/`, listed in `patches/series`.

Extra requirements added later (user, in German, with two screenshots not available to the next session):
1. Open last closed tab (Ctrl+Shift+T / `IDC_RESTORE_TAB`).
2. Ctrl+T must open a centered floating search bar (Dia-style command palette) instead of a blank new tab. Dark card (#1E1F22, 1px subtle border, 12px radius), magnifier icon, "Search or enter address" textfield, live suggestions (open tabs/history/bookmarks, favicon + "Title - domain"). Enter opens URL/search in new tab in active workspace (using workspace StoragePartitionConfig); Esc/click-outside dismisses with no tab.
3. Sidebar folders: user can create multiple folders; tabs inside folders behave like pinned tabs and must be unpinned/detached from the folder before they can be closed (no close X, show unpin action).
4. Below pinned/folders: divider with "Clear" (down-arrow) button closing only unpinned, non-folder tabs in active workspace; "+ New Tab" row (triggers the centered search bar); reopen-last-closed action.
5. Include a concise design/UX audit of the Dia sidebar (spacing, contrast, folder hierarchy, unpin-before-close affordance, Split View compat) in the report.

## Status
Done (reported by swarm, verified by its verifier agent only by static checks; nothing compiled):
- `patches/custom/01-workspace-model.patch` (was 13 hunks, updated to 15 with folders/close-protection/restore/clear APIs).
- `patches/custom/02-workspace-isolation.patch` (was 8, updated to 10; folder/palette open paths set `storage_partition_config` only when workspace != `kDefaultWorkspaceId`).
- `patches/custom/03-workspace-hibernation.patch` (8 hunks, passed verification).
- `patches/custom/04-dia-ui-sidebar.patch` (22 hunks, ORIGINAL version: switcher + pinned apps rail + Ctrl+1..9; passed verification).
- `patches/series` lines 8-11 list custom/01..04 (all 9 entries resolve, no clash with 440 helium entries). Only 01..04 are in series.

Not done / in flight when swarm stalled (monitor flagged coordinator, ui-designer, verifier as "stuck"):
- 04 NOT yet updated for folders UI, folder-tab unpin affordance, Clear button, New Tab row, reopen-closed action, UX audit text.
- `05-dia-command-palette.patch` NOT written (Ctrl+T centered palette: `DiaCommandPaletteView`, `IDC_DIA_COMMAND_PALETTE` or rebind Ctrl+T in `accelerator_table.cc` / `browser_command_controller.cc`).
- 05 not in `patches/series`; updated 01/02 and new 04/05 need re-verification (hunk counts, LF endings, API accuracy).
- Nothing built. No `he setup` / `he build` run anywhere.

## Decisions
- Patches live in `patches/custom/`, prefixed 01..05, appended to `patches/series` after upstream-fixes + winsparkle updater patches. Do not edit helium-chromium patches.
- Workspace isolation via `content::StoragePartitionConfig`, `partition_domain = "workspace_" + id`; default workspace leaves `storage_partition_config` as `std::nullopt` (setting CreateDefault made `tab_util::GetSiteInstanceForNewTab` from brave/containers/core.patch take fixed-partition branch; verifier caught this).
- Hibernation uses `performance_manager::user_tuning::DiscardPage` with `DiscardEligibilityPolicy::CanDiscard` (matching helium `hibernate-tab-context-menu.patch`); skips audible tabs and IN_PROGRESS downloads.
- Sidebar built on helium `VerticalTabStripRegionView` + zen/frameless; Ctrl+1..9 = `IDC_SELECT_WORKSPACE_0..8` (40710..40718), accelerators registered in `AddedToWidget()` and unregistered via `UnregisterAccelerators(this)` in destructor.
- Agreed `WorkspaceService` API (`chrome/browser/ui/helium/workspace_service.h`, `WorkspaceService::From(BrowserWindowInterface*)`, GN dep `//chrome/browser/ui/helium:workspace_service`):
  - Types: `using WorkspaceId = std::string; kDefaultWorkspaceId = "default"; struct WorkspaceConfig {id,name,icon,SkColor color,pinned_app_urls, std::vector<WorkspaceFolder> folders}; struct WorkspaceFolder {id,name,bool is_expanded=true,std::vector<GURL> tab_urls}` (explicit copy/move ctors).
  - Core: `GetWorkspaces()`, `GetWorkspaceById()`, `GetActiveWorkspaceId()`, `SwitchWorkspace(id)`, `SwitchWorkspaceByIndex(size_t)`, `LaunchOrFocusPinnedApp(GURL)`, `GetWorkspaceIdForTab`, `IsTabInActiveWorkspace`, `GetTabsInWorkspace`; Observer: `OnActiveWorkspaceChanged(old,new)`, `OnWorkspacesChanged()`, `OnTabWorkspaceChanged(tab,old,new)`.
  - Folders: `std::string CreateFolder(ws,name)`, `RenameFolder`, `DeleteFolder`, `ToggleFolderExpanded`, `PinTabToFolder(tab, folder_id)`, `UnpinTabFromFolder(tab)`, `IsTabPinnedInFolder`, `GetFolderIdForTab`.
  - Nav/clear/restore: `OpenOrFocusUrlInActiveWorkspace(GURL)`, `OpenSearchOrUrlInActiveWorkspace(u16string)`, `ClearUnpinnedTabsInActiveWorkspace()`, `CanRestoreLastClosedTab()`, `RestoreLastClosedTab()`.
  - Close protection hooked in `TabStripModel::CloseWebContents` and `ExecuteCloseTabs` (stacked on helium `hibernate-on-close.patch`) via `IsTabFolderPinned`.
- Prefs: `prefs::kHeliumWorkspaces`, `prefs::kHeliumActiveWorkspaceId` registered in `chrome/browser/ui/tabs/tab_strip_prefs.cc`; `pref_names.h` hunk context must end at `kHeliumCenteredLocationBar` (after `kHeliumZenModeTopChromePinned`).
- Patches 01-03 do not touch `tab_view.cc` or `vertical_tab_strip_bottom_container.cc` (04/05 may).

## Dead ends
- Local build impossible right now: `helium-chromium/` empty, no `build\src`, no 7z/WinRAR, no quilt on PATH, no WSL distro. Plan was Hetzner CCX53 VM snapshot workflow for builds.
- `@@` hunk counts were wrong in 01/02/03 twice (hand-written); required recompute. Expect same risk with any hand-edited patch.
- `browser_command_controller.cc` context: helium `shortcuts.patch` already closes `case IDC_CTRL_S_SHORTCUT: {...break;}` with `}`; patch 04 must use that `}` as context, not add its own.

## Files
- `F:\Apps\helium-windows-main\patches\series` - merged series (lines 8-11 = custom patches).
- `F:\Apps\helium-windows-main\patches\custom\01..04-*.patch` - the work product.
- `F:\Apps\helium-windows-main\dev.py`, `dev.ps1`, `build.py`, `package.py` - `he setup` flow (dev.py:132-167), release build via `scripts/source.py:85-91`.
- `C:\Users\Apprentas\.gemini\antigravity\brain\f748423e-1a95-49b8-b916-eda21a344a4d\scratch\helium` - shallow clone of imputnet/helium (reference for helium patches: `patches/helium/ui/layout/{core,vertical,zen-mode,zen-mode-wiring}.patch`, `ui/split-view.patch`, `ui/pins-ui.patch`, `core/pins/*`, `core/hibernate-tab-context-menu.patch`, `core/lazy-session-restore.patch`). May not exist if scratch was cleaned.
- `C:\Users\Apprentas\OneDrive - aprentas.com\Desktop\handoff.txt` - original swarm transcript.

## Verification
Only static checks run so far (script by verifier, not saved): LF line endings, `@@ -a,b +c,d @@` counts match body, all `patches/series` entries resolve (via helium `utils/patches.py generate_patches_from_series`), no filename clash. Last known: 01..04 original passed; updated 01 (15 hunks) and 02 (10 hunks) reported clean by author but NOT independently re-verified. Real verification = `he setup` (applies via `q push -a`) then `he build` then `he run`, on Hetzner VM or local after submodule init.

## Next steps
1. Read current `patches/custom/01..04*.patch` and `patches/series` to confirm reported state (this session did not).
2. Update `04-dia-ui-sidebar.patch`: collapsible folder rows (icon, title, chevron, nested tabs), folder context menu (new/rename/delete, add/unpin tab), no close X on folder-pinned tabs (show unpin), divider + Clear button -> `ClearUnpinnedTabsInActiveWorkspace()`, "+ New Tab" row -> palette, reopen-last-closed -> `RestoreLastClosedTab()`; keep Split View compat. Recompute `@@` counts, LF only.
3. Write `05-dia-command-palette.patch` per requirement 2; add `custom/05-dia-command-palette.patch` to `patches/series` after 04.
4. Re-verify all 5 patches (hunk counts, context vs Chromium 159.0.8154.58 + helium patches, API names above).
5. Get a build environment (populate `helium-chromium/`, install 7-Zip + quilt, or Hetzner VM) and run `he setup` / `he build`; fix compile errors.
6. Deliver the Dia sidebar UX audit summary to the user.

## Open questions
- Build where: local Windows PC (476 GB free on F:, Python 3.14.2, Git 2.56, VS 18 Community present) or Hetzner VM per original plan?
- User screenshots (Dia search bar, folders sidebar) are not in the repo; ask user to re-share if exact visuals needed.

## Standing instructions
- User writes in German/English mix; wants no AI features, no cloud sync, Windows-x64 only.
- Work via quilt patches only; keep patches modular (01..05); do not touch helium-chromium patches.
- Caveman terse reply style active in this environment.
