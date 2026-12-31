##########################################################################
# Module: KartShopGlobals.py
#   Store some needed stuff
# Date: 4/24/05
# Author: shaskell
##########################################################################

from enum import IntEnum

class KartShopGlobals:
    EVENTDICT = { 'guiDone' : 'guiDone',
                  'returnKart' : 'returnKart',
                  'buyKart' : 'buyAKart',
                  'buyAccessory' : 'buyAccessory'
                }
    KARTCLERK_TIMER = 180
    MAX_KART_ACC = 16

class KartErrorCode(IntEnum):
    success = 0
    eGeneric = 1
    eTickets = 2
    eBoardOver = 3
    eNoKart = 4
    eOccupied = 5
    eTrackClosed = 6
    eTooLate = 7
    eUnpaid = 8

# NOT KARTSHOP SPECIFIC BUT A GENERAL KART GLOBALS CLASS
class KartGlobals:
    ENTER_MOVIE = 1
    EXIT_MOVIE = 2
    COUNTDOWN_TIME = 30
    BOARDING_TIME = 10.0
    ENTER_RACE_TIME = 6.0

    # Kart Pad Locations
    FRONT_LEFT_SPOT = 0
    FRONT_RIGHT_SPOT = 1
    REAR_LEFT_SPOT = 2
    REAR_RIGHT_SPOT = 3

    PAD_GROUP_NUM = 4

    @staticmethod
    def getPadLocation( padId ):
        return (padId % KartGlobals.PAD_GROUP_NUM)
