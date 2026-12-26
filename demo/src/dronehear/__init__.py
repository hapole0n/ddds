"""dronehear: a teaching demo of acoustic drone detection on synthetic sound. It is not the code of DDDS."""

FS = 16_000  # sampling rate of everything in this package, Hz
SPEED_OF_SOUND = 343.0  # m/s, dry air at 20 degrees Celsius

__version__ = "1.0.0"
__all__ = ["FS", "SPEED_OF_SOUND", "__version__"]
