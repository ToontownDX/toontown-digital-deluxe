from datetime import tzinfo, datetime, timedelta

class ToontownTimeZone(tzinfo):
    """A class representing the Toontown time zone. Handles standard time
    and daylight savings time calculations for given time zone string"""

    DST_BEGIN = datetime(1, 3, 8, 2) # second sunday of march
    DST_END = datetime(1, 11, 1, 1) # first sunday of november

    def __init__(self, serverTimeZoneString: str):
        serverTimeZoneInfo = serverTimeZoneString.split('/')
        self.standardName = serverTimeZoneInfo[0]
        self.dstName = serverTimeZoneInfo[1]
        self.offset = int(serverTimeZoneInfo[2])

    @staticmethod
    def forwardToSunday(dt):
        """Move the given date forward to the next Sunday."""
        daysToGo = 6 - dt.weekday()
        if daysToGo:
            dt += timedelta(daysToGo)
        return dt

    def dst(self, dt):
        """Return the daylight savings time offset for the given date."""
        beginning = self.forwardToSunday(self.DST_BEGIN.replace(year = dt.year))
        ending = self.forwardToSunday(self.DST_END.replace(year = dt.year))
        if beginning <= dt.replace(tzinfo = None) < ending:
            return timedelta(hours = 1)
        else:
            return timedelta(0)

    def utcoffset(self, dt):
        """Return the UTC offset for the given date, including daylight savings."""
        offset = timedelta(hours = self.offset)
        offset += self.dst(dt)
        return offset

    def tzname(self, dt):
        """Return the time zone abbreviation for the given date."""
        if self.dst(dt):
            return self.dstName
        else:
            return self.standardName
