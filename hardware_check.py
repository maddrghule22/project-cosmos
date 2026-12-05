import platform
import sys
import numpy as np
import scipy
import sympy
import sklearn

print("PROJECT COSMOS HARDWARE CHECK")
print("=" * 40)
print("Python:", sys.version)
print("Platform:", platform.platform())
print("NumPy:", np.__version__)
print("SciPy:", scipy.__version__)
print("SymPy:", sympy.__version__)
print("Scikit-learn:", sklearn.__version__)

try:
    import torch
    print("PyTorch:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))
        print(
            "GPU memory:",
            round(torch.cuda.get_device_properties(0).total_memory / 1024**3, 2),
            "GB",
        )
except ImportError:
    print("PyTorch not installed")

try:
    import pysindy
    print("PySINDy: Available")
except ImportError as error:
    print("PySINDy error:", error)

try:
    import pysr
    print("PySR: Available")
except ImportError as error:
    print("PySR error:", error)

print("=" * 40)
print("Environment verification finished.")
