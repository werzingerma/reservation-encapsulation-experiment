from .base import Result, Train
from .defensive_copy import DefensiveCopy
from .direct import Direct
from .immutable_snapshot import Snapshot
from .readonly_view import Live

VARIANTS = {"A": Direct, "B": DefensiveCopy, "C": Live, "D": Snapshot}
__all__ = ["VARIANTS", "Result", "Train", "Direct", "DefensiveCopy", "Live", "Snapshot"]
