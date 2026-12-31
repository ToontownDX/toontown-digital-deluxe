# MazeGameGlobals.py: contains maze game stuff
# used by both AI and client

from panda3d.core import ConfigVariableBool
from toontown.toonbase import ToontownGlobals

ENDLESS_GAME = ConfigVariableBool('endless-diving-game', False).getValue()
NUM_SPAWNERS = 6
GAME_DURATION = 60.

CollideMask = ToontownGlobals.CatchGameBitmask
