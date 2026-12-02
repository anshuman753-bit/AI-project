"""
Groundwater Level Prediction and Early Warning System
Source package for data preprocessing, model training, prediction, expert system, and visualization.
"""

import sys
import os

# Ensure project root is in sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

__version__ = "1.0.0"
