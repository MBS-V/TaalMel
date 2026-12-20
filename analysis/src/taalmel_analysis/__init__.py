"""TaalMel analysis engine: pose comparison, timing and adaptive choreography.

Pure Python + NumPy/SciPy/librosa. No AWS, no network, no frontend.
Owner: Bhavagna.
"""

__version__ = "0.1.0"

from .adapt import propose_adaptation, splice_reference  # noqa: F401
from .compare import analyze  # noqa: F401
from .library import load_library  # noqa: F401
