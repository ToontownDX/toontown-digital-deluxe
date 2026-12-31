import time
from datetime import datetime, timedelta, tzinfo, UTC
from panda3d.core import ConfigVariableString
from direct.directnotify import DirectNotifyGlobal
from toontown.toonbase import TTLocalizer
from toontown.parties.ToontownTimeZone import ToontownTimeZone

class ToontownTimeManager:
    """
    A class to keep track of toontown time. Toontown time is essentially the server time,
    and matches the time zone and daylight savings changes.
    """
    notify = DirectNotifyGlobal.directNotify.newCategory('ToontownTimeManager')

    ClockFormat = '%I:%M:%S %p' # uses am or pm
    formatStr = "%Y-%m-%d %H:%M:%S"

    def __init__(self, serverTimeUponLogin=0, clientTimeUponLogin=0,
                 globalClockRealTimeUponLogin=0):
        """Construct ourself."""
        self.serverTimeZoneString = ConfigVariableString('server-timezone', TTLocalizer.TimeZone).getValue()
        self.serverTimeZone = ToontownTimeZone(self.serverTimeZoneString)
        self.updateLoginTimes(serverTimeUponLogin, clientTimeUponLogin,
                              globalClockRealTimeUponLogin)
        self.debugSecondsAdded = 0

    def updateLoginTimes(self, serverTimeUponLogin, clientTimeUponLogin,
                         globalClockRealTimeUponLogin):
        """Update our fields to the new data"""
        self.serverTimeUponLogin = serverTimeUponLogin
        self.clientTimeUponLogin = clientTimeUponLogin
        self.globalClockRealTimeUponLogin = globalClockRealTimeUponLogin
        self.serverDateTime = datetime.fromtimestamp(
            self.serverTimeUponLogin, self.serverTimeZone)

    def getCurServerDateTime(self):
        """Return the current datetime object of the server."""
        secondsPassed = globalClock.getRealTime() - self.globalClockRealTimeUponLogin + \
                        self.debugSecondsAdded
        curDateTime = self.serverDateTime + timedelta(seconds=secondsPassed)
        curDateTime = curDateTime.astimezone(self.serverTimeZone)
        return curDateTime

    def getCurServerDateTimeForComparison(self):
        """Return the current UNnormalized datetime object of the server"""
        secondsPassed = globalClock.getRealTime() - self.globalClockRealTimeUponLogin + self.debugSecondsAdded
        curDateTime = self.serverDateTime + timedelta(seconds=secondsPassed)
        curDateTime = curDateTime.replace(tzinfo=self.serverTimeZone)
        return curDateTime

    def getCurServerTimeStr(self):
        """Return a string representation of the current server time."""
        curDateTime = self.getCurServerDateTime()
        result = curDateTime.strftime(self.ClockFormat)
        if result[0] == '0':
            result = result[1:]
        return result

    def setDebugSecondsAdded(self, moreSeconds):
        """Add more seconds to simulate more time passing"""
        self.debugSecondsAdded = moreSeconds

    def debugTest(self):
        """Print debug function results testing dst."""
        startTime = datetime.today()
        serverTzInfo = self.serverTimeZone
        startTime = startTime.replace(tzinfo=serverTzInfo)
        self.notify.info("startTime = %s" % startTime)
        serverTime = self.getCurServerDateTime()
        self.notify.info("serverTime = %s" % serverTime)
        result = startTime <= serverTime
        self.notify.info("start < serverTime %s" % result)
        startTime1MinAgo = startTime + timedelta(minutes=-1)
        self.notify.info("startTime1MinAgo = %s" % startTime1MinAgo)
        result2 = startTime1MinAgo <= serverTime
        self.notify.info("startTime1MinAgo < serverTime %s" % result2)
        serverTimeForComparison = self.getCurServerDateTimeForComparison()
        self.notify.info("serverTimeForComparison = %s" % serverTimeForComparison)
        result3 = startTime1MinAgo <= serverTimeForComparison
        self.notify.info("startTime1MinAgo < serverTimeForComparison %s" % result3)

    def convertStrToToontownTime(self, dateStr):
        """Converts a date string and returns a last logged in time, any errors return current server time"""
        curDateTime = self.getCurServerDateTime()
        try:
            curDateTime = datetime.fromtimestamp(time.mktime(time.strptime(dateStr, self.formatStr)), self.serverTimeZone)
        except:
            self.notify.warning("error parsing date string=%s" % dateStr)
        result = curDateTime
        return result

    def convertUtcStrToToontownTime(self, dateStr):
        """Converts a utc date string and returns toontown time, any errors returns current server time."""
        curDateTime = self.getCurServerDateTime()
        try:
            timeTuple = time.strptime(dateStr, self.formatStr)
            utcDateTime = datetime(timeTuple[0], timeTuple[1], timeTuple[2], timeTuple[3], timeTuple[4], timeTuple[5], timeTuple[6], UTC())
            curDateTime = utcDateTime.astimezone(self.serverTimeZone)
        except:
            self.notify.warning("error parsing date string=%s" % dateStr)
        result = curDateTime
        return result
