"""Partial differential equation (PDE) discovery via sparse regression."""

from .sparse_pde import PDE_LAWS, PDELawSpec, SparsePDEDiscovery, sample_pde_law

__all__ = ["PDE_LAWS", "PDELawSpec", "SparsePDEDiscovery", "sample_pde_law"]
