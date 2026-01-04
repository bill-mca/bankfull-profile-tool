# -*- coding: utf-8 -*-
"""
HydXS Integration Module

This module provides a safe wrapper around HydXS bankfull detection for use
within the Profile Tool plugin. It isolates HydXS-specific code and handles
the expected high failure rate gracefully.

Bankfull detection failures are common and expected for many cross-sections
that don't have a clear bankfull signal. This wrapper ensures Profile Tool
continues working smoothly regardless of HydXS behaviour.
"""

import logging
import os
import sys
from typing import List, Tuple, Optional, Dict

# Configure logging
logger = logging.getLogger(__name__)

# Add HydXS directory to Python path if not already present
_hydxs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'HydXS')
if os.path.exists(_hydxs_dir) and _hydxs_dir not in sys.path:
    sys.path.insert(0, _hydxs_dir)
    print(f"HydXS: Added {_hydxs_dir} to Python path")


def analyse_profile(
    points: List[Tuple[float, float]],
    n_steps: int = 200,
    min_depth: float = 0.2,
    allow_multichannel: bool = False
) -> Optional[Dict]:
    """Analyse a profile for bankfull boundaries using HydXS.

    This function wraps HydXS detect_bankfull with comprehensive error handling.
    Failures are expected and normal for many profiles.

    Args:
        points: List of (distance, elevation) tuples representing the profile.
                Distance should be cumulative along the cross-section.
                Example: [(0.0, 53.5), (1.4, 53.6), (2.8, 53.7), ...]
        n_steps: Number of vertical steps for hydraulic depth calculation (default: 200)
        min_depth: Minimum hydraulic depth threshold in meters (default: 0.2)
        allow_multichannel: Whether to allow multi-channel detection (default: False)

    Returns:
        Dictionary with bankfull detection results if successful:
        {
            'left_bank_dist': float,      # Distance to left bank (m)
            'right_bank_dist': float,     # Distance to right bank (m)
            'bankfull_elevation': float,  # Bankfull elevation (m)
            'n_channels': int,            # Number of channels detected
            'width': float                # Bankfull width (right - left)
        }
        Returns None if detection fails for any reason (no bankfull signal,
        invalid data, HydXS exception, etc.)

    Notes:
        - Many profiles will not have a detectable bankfull signal - this is normal
        - Failures are logged at DEBUG level, not WARNING/ERROR
        - This function never raises exceptions - all errors are caught and logged
        - Profile Tool should treat None result as a normal state, not an error
    """
    # Validate input
    if not points or len(points) < 3:
        logger.warning("HydXS: Not enough points (need at least 3, got %d)", len(points))
        print(f"HydXS: Not enough points for analysis (got {len(points)}, need at least 3)")
        return None

    print(f"HydXS: Attempting bankfull detection on {len(points)} points...")

    try:
        # Import HydXS here to avoid import errors if HydXS has issues
        print(f"HydXS: sys.path includes: {_hydxs_dir}")
        print(f"HydXS: HydXS directory exists: {os.path.exists(_hydxs_dir)}")
        print(f"HydXS: HydXS/__init__.py exists: {os.path.exists(os.path.join(_hydxs_dir, 'HydXS', '__init__.py'))}")

        from HydXS import detect_bankfull
        print("HydXS: Successfully imported detect_bankfull")
    except ImportError as e:
        logger.warning("HydXS: Failed to import HydXS: %s", str(e))
        print(f"HydXS: IMPORT ERROR - {str(e)}")
        print(f"HydXS: Current sys.path: {sys.path[:5]}...")  # Show first 5 entries
        return None
    except Exception as e:
        logger.warning("HydXS: Unexpected error importing HydXS: %s", str(e))
        print(f"HydXS: UNEXPECTED IMPORT ERROR - {str(e)}")
        import traceback
        traceback.print_exc()
        return None

    try:
        # Call HydXS detect_bankfull
        # Returns: (left_dist, right_dist, _, bankfull_elev, n_channels, _, spar)
        result = detect_bankfull(
            points=points,
            n_steps=n_steps,
            min_depth=min_depth,
            allow_multichannel=allow_multichannel,
            create_plot=False
        )

        # Unpack result
        left_dist, right_dist, _, bankfull_elev, n_channels, _, _ = result
        print(f"HydXS: Raw result - left={left_dist}, right={right_dist}, elev={bankfull_elev}, channels={n_channels}")

        # Validate result values
        if left_dist is None or right_dist is None or bankfull_elev is None:
            logger.warning("HydXS: Returned None values (no bankfull detected)")
            print("HydXS: No bankfull detected (returned None values)")
            return None

        if not isinstance(left_dist, (int, float)) or not isinstance(right_dist, (int, float)):
            logger.warning("HydXS: Returned non-numeric values")
            print(f"HydXS: Invalid result types - left type={type(left_dist)}, right type={type(right_dist)}")
            return None

        if left_dist >= right_dist:
            logger.warning("HydXS: Invalid bank positions (left >= right)")
            print(f"HydXS: Invalid bank positions - left={left_dist} >= right={right_dist}")
            return None

        # Calculate width
        width = right_dist - left_dist

        # Build result dictionary
        bankfull_result = {
            'left_bank_dist': float(left_dist),
            'right_bank_dist': float(right_dist),
            'bankfull_elevation': float(bankfull_elev),
            'n_channels': int(n_channels) if n_channels is not None else 1,
            'width': float(width)
        }

        print(f"✓ HydXS: SUCCESS - Bankfull at {bankfull_elev:.2f}m, width {width:.2f}m, {bankfull_result['n_channels']} channels")
        logger.info(
            "HydXS: Success - Bankfull at %.2fm, width %.2fm, %d channels",
            bankfull_elev, width, bankfull_result['n_channels']
        )

        return bankfull_result

    except Exception as e:
        # Catch ALL exceptions from HydXS
        # This includes ValueError, TypeError, IndexError, numpy errors, etc.
        logger.warning("HydXS: Detection failed: %s: %s",
                    type(e).__name__, str(e))
        print(f"✗ HydXS: DETECTION FAILED - {type(e).__name__}: {str(e)}")
        return None


def format_bankfull_result(result: Optional[Dict]) -> str:
    """Format bankfull detection result for display.

    Args:
        result: Result dictionary from analyse_profile(), or None

    Returns:
        Formatted string for UI display
    """
    if result is None:
        return "—"

    elev = result['bankfull_elevation']
    width = result['width']
    n_channels = result['n_channels']

    if n_channels > 1:
        return f"Bankfull: {elev:.2f}m | Width: {width:.2f}m | {n_channels} channels"
    else:
        return f"Bankfull: {elev:.2f}m | Width: {width:.2f}m"
