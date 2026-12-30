#!/usr/bin/env python3
import json
import subprocess

windows_by_id = {}
column_count_by_workspace_id = {}
auto_fill_tile_widths_by_window_id = {}


def tile_width(window):
    layout = window.get("layout") or {}
    return layout["tile_size"][0] if layout.get("tile_size") else None


def column_key(window):
    layout = window.get("layout") or {}
    position = layout.get("pos_in_scrolling_layout")
    return position[0] if position else ("unplaced", window["id"])


def tiled_windows_by_column(workspace_id):
    windows_by_column = {}
    for window in windows_by_id.values():
        if window["workspace_id"] == workspace_id and not window["is_floating"]:
            windows_by_column.setdefault(column_key(window), []).append(window)
    return windows_by_column


def set_window_width(window_id, width_text):
    subprocess.run(
        ["niri", "msg", "action", "set-window-width", "--id", str(window_id), width_text],
        check=False,
    )


def save_filled_tile_width(column_windows):
    for window in column_windows:
        auto_fill_tile_widths = auto_fill_tile_widths_by_window_id.get(window["id"])
        if (
            auto_fill_tile_widths
            and auto_fill_tile_widths["filled_width"] is None
            and tile_width(window) != auto_fill_tile_widths["width_before_fill"]
        ):
            auto_fill_tile_widths["filled_width"] = tile_width(window)


def is_still_at_filled_width(window):
    auto_fill_tile_widths = auto_fill_tile_widths_by_window_id.get(window["id"])
    if auto_fill_tile_widths is None:
        return False
    filled_width = auto_fill_tile_widths["filled_width"]
    return filled_width is None or tile_width(window) == filled_width


def reconcile_workspace(workspace_id, should_resize):
    if workspace_id is None:
        return
    windows_by_column = tiled_windows_by_column(workspace_id)
    column_count = len(windows_by_column)
    previous_column_count = column_count_by_workspace_id.get(workspace_id, 0)
    column_count_by_workspace_id[workspace_id] = column_count

    if column_count == 1 and column_count == previous_column_count:
        save_filled_tile_width(next(iter(windows_by_column.values())))
    if not should_resize or column_count == previous_column_count:
        return

    if column_count == 1:
        lone_column_windows = next(iter(windows_by_column.values()))
        set_window_width(lone_column_windows[0]["id"], "100%")
        for window in lone_column_windows:
            auto_fill_tile_widths_by_window_id[window["id"]] = {
                "width_before_fill": tile_width(window),
                "filled_width": None,
            }
    elif column_count >= 2:
        for column_windows in windows_by_column.values():
            windows_at_filled_width = [
                window for window in column_windows if is_still_at_filled_width(window)
            ]
            if windows_at_filled_width:
                set_window_width(windows_at_filled_width[0]["id"], "50%")
            for window in column_windows:
                auto_fill_tile_widths_by_window_id.pop(window["id"], None)


def reconcile_all_workspaces(should_resize):
    known_workspace_ids = set(column_count_by_workspace_id)
    current_workspace_ids = {window["workspace_id"] for window in windows_by_id.values()}
    for workspace_id in known_workspace_ids | current_workspace_ids:
        reconcile_workspace(workspace_id, should_resize)


event_stream = subprocess.Popen(
    ["niri", "msg", "--json", "event-stream"], stdout=subprocess.PIPE, text=True
)

for line in event_stream.stdout:
    event = json.loads(line)

    if "WindowsChanged" in event:
        windows_by_id = {w["id"]: w for w in event["WindowsChanged"]["windows"]}
        for window_id in set(auto_fill_tile_widths_by_window_id) - set(windows_by_id):
            del auto_fill_tile_widths_by_window_id[window_id]
        reconcile_all_workspaces(should_resize=False)

    elif "WindowOpenedOrChanged" in event:
        window = event["WindowOpenedOrChanged"]["window"]
        previous_window = windows_by_id.get(window["id"])
        windows_by_id[window["id"]] = window
        if previous_window:
            reconcile_workspace(previous_window["workspace_id"], should_resize=True)
        reconcile_workspace(window["workspace_id"], should_resize=True)

    elif "WindowLayoutsChanged" in event:
        for window_id, layout in event["WindowLayoutsChanged"]["changes"]:
            if window_id in windows_by_id:
                windows_by_id[window_id]["layout"] = layout
        reconcile_all_workspaces(should_resize=True)

    elif "WindowClosed" in event:
        closed_window = windows_by_id.pop(event["WindowClosed"]["id"], None)
        auto_fill_tile_widths_by_window_id.pop(event["WindowClosed"]["id"], None)
        if closed_window:
            reconcile_workspace(closed_window["workspace_id"], should_resize=True)

raise SystemExit(f"niri event-stream ended with code {event_stream.wait()}")
