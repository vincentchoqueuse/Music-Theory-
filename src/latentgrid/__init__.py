"""latentgrid: music as latent structures projected onto discrete cyclic grids."""

from .grid import Projection, bjorklund, even_latent, maximally_even, project, quantize, wrap
from .pattern import (EvenFit, as_pattern, complement, dft, evenness, fit_even, from_onsets,
                      intervals, is_rotation, metric_weights, necklace, onsets, reflect, rotate,
                      rotation_offset, rotations, swap_distance, syncopation, to_string)

__all__ = [
    "Projection", "bjorklund", "even_latent", "maximally_even", "project", "quantize", "wrap",
    "EvenFit", "as_pattern", "complement", "dft", "evenness", "fit_even", "from_onsets",
    "intervals", "is_rotation", "metric_weights", "necklace", "onsets", "reflect", "rotate",
    "rotation_offset", "rotations", "swap_distance", "syncopation", "to_string",
]
__version__ = "0.1.0"
