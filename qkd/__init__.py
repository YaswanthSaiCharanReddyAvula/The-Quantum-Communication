"""
Quantum Key Distribution (QKD) Module

This module provides implementations of quantum key distribution protocols,
including BB84, along with visualization and analysis tools.
"""

from .bb84 import BB84Protocol
from .visualization import QKDVisualizer

__version__ = "1.0.0"
__author__ = "QKD Simulator Team"

__all__ = ["BB84Protocol", "QKDVisualizer"]
