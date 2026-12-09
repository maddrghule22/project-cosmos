# Dataset Manager Design (`dataset_service.py`)

Supports uploading `.csv`, `.json`, `.parquet`, and `.npy` files (`<= 25 MB`) as well as one-click synthetic presets (`A02_polynomial`, `O03_oscillator`). Every imported dataset is stored on the filesystem (`storage/datasets/`), hashed with SHA-256, and inspected for row/column counts, missingness, and numeric summary statistics without mutating raw observations.
