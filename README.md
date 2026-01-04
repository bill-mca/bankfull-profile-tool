# Bankfull Profile Tool ![image](https://github.com/PANOimagen/profiletool/blob/master/icons/profileIcon.png?raw=true)

This tool plots profile lines from raster layers or point vector layer with elevation field.
Supports multiple lines as well as graph export to svg, pdf, png or csv file.
Supports 3D polyline export to dxf.

**This fork adds HydXS integration for automatic bankfull detection in river cross-sections.**

## HydXS Bankfull Detection

This fork integrates [HydXS](https://github.com/bill-mca/HydXS) (teardown branch) to automatically detect bankfull boundaries in river cross-section profiles. The integration is designed for iterative testing and development of the HydXS algorithm.

### Features

- **Automatic Detection**: Bankfull boundaries are automatically detected when you draw a profile
- **Visual Markers**: Blue horizontal line shows bankfull elevation, vertical lines mark left and right banks
- **Info Display**: Shows bankfull elevation, width, and number of channels detected
- **Enable/Disable**: Checkbox to toggle HydXS analysis on/off
- **Robust Error Handling**: Detection failures are expected and handled gracefully

### Usage

1. Load a DEM layer in QGIS
2. Draw a cross-section profile using the Profile Tool
3. If HydXS detects a bankfull signal, blue markers will appear on the plot
4. The bankfull info label shows: `Bankfull: [elevation]m | Width: [width]m`
5. If no bankfull is detected, the label shows `—` (this is normal, not an error)

**Note**: Many cross-sections will not have a detectable bankfull signal. This is expected behavior, not a failure. The tool continues to work normally whether detection succeeds or fails.

### Updating HydXS

HydXS is included as a git submodule. To update to the latest version:

```bash
cd HydXS
git pull origin teardown
cd ..
git add HydXS
git commit -m "Update HydXS submodule"
```

### Technical Details

- HydXS is located at `HydXS/` as a git submodule
- Detection uses the first profile layer in the layer list
- All HydXS exceptions are caught and logged at DEBUG level
- See `INTEGRATION_NOTES.md` for architecture details

## Original Profile Tool

**Authors:** Borys Jurgiel - Patrice Verchere - Etienne Tourigny - Javier Becerra

**Original maintainer:** PANOimagen S.L.

**email:** *javier@panoimagen.com*

Fork of etiennesky/profiletool QGis plugin. Adds support to select all
the features in a Layer and visualization of slope profile in addition to height profile.
This work has been partially funded by the C.A. La Rioja

**Profile Tool license:**

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 2 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
