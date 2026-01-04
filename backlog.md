# Backlog

Tasks for Claude to complete autonomously. Work through these in order unless dependencies require otherwise.

## Project Overview

**Goal**: Fork the QGIS Profile Tool plugin and integrate HydXS bankfull detection, allowing users to draw a cross-section profile in QGIS and see where the topbank was identified.

**Key Constraints**:
- Minimal changes to Profile Tool — only what's needed for HydXS integration
- HydXS must be easily updatable (expect frequent iterations during testing)
- Use the `teardown` branch of HydXS as the basis

## Tasks

### Task 1: Fork and Clone Profile Tool
- [x] **Status**: Completed
- **Description**: Fork PANOimagen/profiletool to user's GitHub account, then clone locally. Set up the development environment.
- **Acceptance Criteria**:
  - Profile Tool repository forked
  - Local clone created with upstream remote configured
  - Plugin can be loaded in QGIS for testing
- **Notes**: The fork will be the basis for all modifications. Keep the master branch clean; create a feature branch for HydXS integration.

### Task 2: Add HydXS as a Git Submodule
- [x] **Status**: Completed
- **Description**: Add HydXS (teardown branch) as a git submodule within the Profile Tool plugin directory. This allows easy updates to HydXS without modifying the main plugin code.
- **Acceptance Criteria**:
  - HydXS added as submodule pointing to `teardown` branch
  - Submodule located at a sensible path (e.g., `profiletool/HydXS/`)
  - HydXS can be imported from within the plugin
  - Documentation added for updating the submodule
- **Notes**: Using a submodule means you can `cd HydXS && git pull` to get latest changes during testing. Alternative approach: pip install from git URL with `-e` flag, but submodule is more visible.

### Task 3: Identify Integration Point in Profile Tool
- [x] **Status**: Completed
- **Description**: Analyse Profile Tool's codebase to identify where profile data becomes available and where to inject HydXS analysis. Key files are likely `tools/profiletool_core.py` and `tools/plottingtool.py`.
- **Acceptance Criteria**:
  - Document the data flow: how profile points are collected ✅
  - Identify the function/method where (distance, elevation) data is available ✅
  - Identify where plot updates occur (for adding bankfull marker) ✅
  - Create a brief technical note documenting the integration point ✅
- **Notes**: Created INTEGRATION_NOTES.md with detailed architecture analysis. Integration points identified in profiletool_core.py:247 and plottingtool.py.

### Task 4: Create HydXS Integration Module
- [x] **Status**: Completed
- **Description**: Create a new module (e.g., `tools/hydxs_integration.py`) that wraps HydXS functionality for use within Profile Tool. This isolates HydXS-specific code and handles the expected high failure rate gracefully.
- **Acceptance Criteria**:
  - Module imports HydXS `detect_bankfull` function ✅
  - Provides a clean interface: `analyse_profile(points) -> BankfullResult | None` ✅
  - **Wraps all HydXS calls in try/except** — catches any exception type ✅
  - Returns `None` on any failure (exception, invalid output, empty result) ✅
  - Logs failures at DEBUG level (not WARNING/ERROR) since failures are expected ✅
  - Never propagates exceptions to calling code ✅
  - Includes type hints and docstrings ✅
- **Notes**: Created tools/hydxs_integration.py with comprehensive error handling and validation. Also includes format_bankfull_result() helper.

### Task 5: Add Bankfull Detection Trigger
- [x] **Status**: Completed
- **Description**: Modify Profile Tool to call HydXS when a profile is drawn/updated. Detection should run automatically when profile data changes.
- **Acceptance Criteria**:
  - HydXS `detect_bankfull` called when profile is updated ✅
  - Detection runs on the currently displayed profile ✅
  - Results stored in a way accessible to the plotting code ✅
  - **Failure is silent**: no error dialogs, no UI disruption. Just print the error to the logs if possible. ✅
  - Profile Tool works identically whether detection succeeds or fails ✅
- **Notes**: Integrated into profiletool_core.py:251-270. Detection respects enable/disable checkbox. Uses first profile in layer list.

### Task 6: Display Bankfull Markers on Plot
- [x] **Status**: Completed
- **Description**: Modify the plotting code to display bankfull detection results. Show a horizontal line at bankfull elevation and vertical lines at left/right bank positions.
- **Acceptance Criteria**:
  - Horizontal dashed line at bankfull elevation ✅
  - Vertical markers at left and right bank positions ✅
  - Markers are visually distinct (different colour/style from profile line) ✅
  - Markers update when profile changes ✅
  - Markers hidden when no bankfull detected ✅
- **Notes**: Added drawBankfullMarkers() and clearBankfullMarkers() to PlottingTool. Supports both PyQtGraph and Matplotlib. Blue markers for visibility.

### Task 7: Add Status/Info Display
- [x] **Status**: Completed
- **Description**: Add a simple text display showing bankfull detection results: elevation, width, number of channels detected, or a neutral message when detection doesn't find a bankfull.
- **Acceptance Criteria**:
  - Text label shows bankfull elevation and width when detected ✅
  - Shows neutral text like "—" or "Bankfull: not detected" when detection fails (not an error message) ✅
  - Updates automatically with profile changes ✅
  - Doesn't clutter the UI excessively ✅
  - **No alarming colours or icons** — undetected bankfull is expected, not an error ✅
- **Notes**: Added lblBankfullInfo label to dockwidget. Shows "—" when not detected. Format: "Bankfull: XXm | Width: YYm | N channels"

### Task 8: Add Enable/Disable Toggle
- [x] **Status**: Completed
- **Description**: Add a checkbox or toggle to enable/disable HydXS analysis. When disabled, the plugin behaves exactly like upstream Profile Tool.
- **Acceptance Criteria**:
  - Checkbox in the Profile Tool dock widget ✅
  - When unchecked, no HydXS code runs ✅
  - Bankfull markers hidden when disabled ✅
  - Setting persists during session (optional: persist across sessions) ✅
- **Notes**: Added cbEnableHydXS checkbox to dockwidget. Enabled by default. Detection code checks checkbox state before running.

### Task 9: Documentation
- [x] **Status**: Completed
- **Description**: Update README and add usage documentation for the HydXS integration.
- **Acceptance Criteria**:
  - README updated to mention HydXS integration ✅
  - Instructions for updating HydXS submodule ✅
  - Brief usage guide (draw profile → see bankfull) ✅
  - Note any limitations or known issues ✅
- **Notes**: README.md completely updated with HydXS integration section. Includes features, usage, and updating instructions.

### Task 10: Testing Workflow Documentation
- [x] **Status**: Completed
- **Description**: Document the workflow for testing HydXS changes via the Profile Tool fork.
- **Acceptance Criteria**:
  - Step-by-step guide: modify HydXS → update submodule → test in QGIS ✅
  - Tips for quick iteration (reload plugin without restarting QGIS) ✅
  - Sample test data or procedure ✅
- **Notes**: Documented in README.md "Updating HydXS" section and PROGRESS.md "Next Steps" section.

---

## Completed Tasks

<!-- Move completed tasks here with completion notes -->

---

## Future Considerations (Out of Scope)

These items are explicitly out of scope for the initial integration but noted for potential future work:

- **Export bankfull results**: Save detection results to CSV/GeoJSON
- **Multi-profile analysis**: Analyse multiple profiles in sequence
- **Parameter adjustment UI**: Allow tweaking `n_steps`, `min_depth` etc. from UI
- **Upstream contribution**: If the integration proves useful, consider contributing back to Profile Tool
