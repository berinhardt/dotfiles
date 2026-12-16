# Niri desktop

Vocabulary for the niri and waybar configuration in this repo. Niri's own manual is authoritative for behaviour; this file fixes the words we use for it.

## Language

**Screen**:
A display that niri drives. Each screen has its own independent strip of workspaces and its own focused window. Niri calls this an *output* in its IPC and configuration.
_Avoid_: Monitor, display

**Workspace**:
A vertical slot on one screen holding a horizontal row of columns. Created on demand, destroyed once empty and unfocused, and numbered by its position on its screen.
_Avoid_: Desktop, tag, virtual desktop

**Column**:
A vertical stack of windows on one workspace. It is the unit of horizontal movement: moving a column moves every window in it.
_Avoid_: Tile, pane

**Window**:
A single application surface. A column can hold several windows, either split vertically or shown as tabs.
_Avoid_: App, client

**Stacked windows**:
The windows of one column, taken together as the axis that `Mod+J` / `Mod+K` moves through.
_Avoid_: Group, tab group

**Stacked column**:
A column holding more than one window. `Mod+Shift+H` / `Mod+Shift+L` moves a
whole column, but expels just the focused window out of a stacked one.
_Avoid_: Group, tab group

**Occupied workspace**:
A workspace holding at least one window.

**Focused workspace**:
The workspace on the focused screen that has keyboard focus. It can be empty.

**Trailing empty workspace**:
The empty workspace that always exists after the last occupied workspace on each screen.

**Workspace pill**:
The bar's button for one workspace.
_Avoid_: Workspace button, indicator

**Truthful pill**:
A pill that exists only for a workspace that holds at least one window or is the active workspace on its screen. Its number is its position among the pills shown, which equals niri's workspace index.
