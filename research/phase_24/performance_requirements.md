# Performance Requirements

Designed for CPU-first local execution on 16 GB RAM:
- Discovery runs execute asynchronously in background worker threads so the FastAPI event loop and React UI remain responsive.
- Large arrays and reports live on the filesystem (`storage/`) while SQLite stores compact metadata and metrics.
- `WeakFormODEDiscovery.simulate_trajectory` includes blow-up guarding (`|y| > 1e3`) and `max_step=0.5` to prevent solver stalls.
