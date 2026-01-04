# HydXS Integration Technical Notes

## Profile Tool Architecture

### Data Flow

1. **Profile Drawing**: User draws a line on the map using ProfiletoolMapToolRenderer
2. **Data Collection**: `ProfileToolCore.updateProfil()` (profiletool_core.py:155)
   - Collects points from the drawn line
   - Calls DataReaderTool to extract elevation data from raster/vector layers
   - Stores data in `self.profiles` list
3. **Plot Update**: `ProfileToolCore.plotProfil()` (profiletool_core.py:214)
   - Applies profile function (height, slope%, etc) via profilers
   - Sets `profile["plot_x"]` and `profile["plot_y"]` for each layer (line 247)
   - Calls PlottingTool.attachCurves() to render the plot

### Key Data Structures

**self.profiles**: List of dictionaries, one per layer
```python
{
    "layer": QgsMapLayer,
    "band": int,
    "l": [...],        # distance along profile
    "z": [...],        # elevation values
    "x": [...],        # map x coordinates
    "y": [...],        # map y coordinates
    "plot_x": [...],   # x values for plotting (distance)
    "plot_y": [...]    # y values for plotting (elevation, slope%, etc)
}
```

**self.pointstoDraw**: List of [x, y] coordinates for the drawn line

### Plotting Library

Profile Tool uses **PyQtGraph** by default (also supports Matplotlib)

Key PyQtGraph items:
- `InfiniteLine`: For drawing horizontal/vertical lines (used for cursor crosshairs)
- `plot()`: For drawing data curves
- `addItem()`: For adding custom plot items

### Integration Points

#### 1. Data Extraction (profiletool_core.py:246-247)
After this line, `profile["plot_x"]` and `profile["plot_y"]` contain distance and elevation data:
```python
for profile in self.profiles:
    profile["plot_x"], profile["plot_y"] = profile_func(profile)
```

**Integration**: Extract first profile's data and pass to HydXS as list of (distance, elevation) tuples.

#### 2. Bankfull Detection Trigger (profiletool_core.py:~248)
**Integration**: Call HydXS wrapper here, store result in `self.bankfull_result`

#### 3. Plot Markers (plottingtool.py:250-252)
After `attachCurves()` call in plotProfil()
**Integration**: Add method to PlottingTool to draw bankfull markers using InfiniteLine items

#### 4. Clear Plot Data (plottingtool.py:264)
The `clearData()` method removes all plot items
**Integration**: Ensure bankfull markers are removed here too

## HydXS API

From HydXS README (teardown branch):

```python
from HydXS import detect_bankfull

# Input: list of (x, y) tuples
points = [(distance, elevation), ...]

# Returns tuple
left_dist, right_dist, _, bankfull_elev, n_channels, _, spar = detect_bankfull(
    points=points,
    n_steps=200,         # default
    min_depth=0.2,       # default (meters)
    allow_multichannel=False,
    create_plot=False
)
```

**Return values**:
- `left_dist`: Distance to left bank
- `right_dist`: Distance to right bank
- `bankfull_elev`: Elevation of bankfull
- `n_channels`: Number of channels detected

**Error Handling**: Wrapper must catch ALL exceptions (HydXS has high failure rate on non-ideal profiles)

## Implementation Plan

1. **Create tools/hydxs_integration.py**
   - Import HydXS detect_bankfull
   - Wrapper function: `analyse_profile(points) -> dict | None`
   - Comprehensive try/except, return None on any failure
   - Log failures at DEBUG level

2. **Modify ProfileToolCore (profiletool_core.py)**
   - Add `self.bankfull_result = None` in __init__
   - In plotProfil(), after line 247, call HydXS wrapper
   - Store result in `self.bankfull_result`

3. **Modify PlottingTool (plottingtool.py)**
   - Add `drawBankfullMarkers(wdg, bankfull_result, library)` method
   - Use InfiniteLine for horizontal line at bankfull_elev
   - Use InfiniteLine for vertical lines at left_dist and right_dist
   - Call from ProfileToolCore.plotProfil() after attachCurves()

4. **UI Elements (ptdockwidget.py - to be analyzed)**
   - Add checkbox to enable/disable HydXS
   - Add label to display bankfull info

## Files to Modify

- `tools/hydxs_integration.py` - NEW
- `tools/profiletool_core.py` - MODIFY
- `tools/plottingtool.py` - MODIFY
- `ui/ptdockwidget.py` - MODIFY (for UI controls)

## Testing Notes

- Many profiles will fail detection (expected, not an error)
- UI must handle None result gracefully
- Markers should appear/disappear smoothly as profiles change
