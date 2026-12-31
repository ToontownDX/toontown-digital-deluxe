
import os
import time
# Import DIRECT files
from direct.showbase.EventManagerGlobal import *
from panda3d.core import ConfigVariableBool

from otp.launcher.LauncherBase import LauncherBase
from toontown.toonbase import TTLocalizer

# Redirect Python output and err to the same file

class QuickLauncher(LauncherBase):
    GameName = 'Toontown'
    Localizer = TTLocalizer

    def __init__(self):
        print("Running: ToontownQuickLauncher")

        # Used to pass to server for authentication
        self.toontownBlueKey = "TOONTOWN_BLUE"

        LauncherBase.__init__(self)
        self.useTTSpecificLogin = ConfigVariableBool('tt-specific-login', False).getValue()
        # Used to pass to server for authentication
        if self.useTTSpecificLogin :
            self.toontownPlayTokenKey = "LOGIN_TOKEN"
        else:
            self.toontownPlayTokenKey = "PLAYTOKEN"
        print(("useTTSpecificLogin=%s" % self.useTTSpecificLogin))
        self.contentDir = '/'

        # Before you go further, let's parse the acct parameters
        self.secretNeedsParentPasswordKey = False
        self.chatEligibleKey = True

        # This will cause the game to start immediately
        self.showPhase = -1
        self.maybeStartGame()

        self.mainLoop()

    def getValue(self, key, default=None):
        return os.environ.get(key, default)

    def setValue(self, key, value):
        os.environ[key] = str(value)

    def getTestServerFlag(self):
        return self.getValue('IS_TEST_SERVER', 0)

    def getGameServer(self):
        return self.getValue('GAME_SERVER', '')

    def getLogFileName(self):
        return 'data/client_logs/toontown'

    #============================================================
    # Interface of launcher to the rest of the game
    #============================================================

    def getBlue(self):
        """
        Get the blue out of the registry and return it.  The blue is
        not saved; if this method is called a second time it will
        return None.
        """
        blue = self.getValue(self.toontownBlueKey)
        # Immediately clear out the blue so it will be more
        # difficult for a hacker to pull it out of the registry.
        self.setValue(self.toontownBlueKey, "")

        if blue == "NO BLUE":
            blue = None
        return blue

    def getPlayToken(self):
        """
        Get the PlayToken and return it.  The PlayToken is not saved;
        if this method is called a second time it will return None.
        """
        playToken = self.getValue(self.toontownPlayTokenKey)
        # Reset the PlayToken value so it will be more difficult for a
        # hacker to pull it out of the environment block.
        self.setValue(self.toontownPlayTokenKey, "")

        if playToken == "NO PLAYTOKEN":
            playToken = None
        return playToken

    #============================================================
    #   Registry functions
    #============================================================

    def setRegistry(self, name, value):
        return

    def getRegistry(self, name, missingValue = None):
        self.notify.info("getRegistry %s" % ((name, missingValue),))
        self.notify.info("checking env" % os.environ)

        if (missingValue == None):
            missingValue = ""
        value = os.environ.get(name, missingValue)
        try:
            value = int(value)
        except:
            pass
        return value

    #============================================================
    # Download functions
    #============================================================

    def getNeedPwForSecretKey(self):
        if self.useTTSpecificLogin:
            # ok we don't get web account params,
            # this value should have been set from the login response
            self.notify.info("getNeedPwForSecretKey using tt-specific-login")
            try:
                if base.cr.chatChatCodeCreationRule == 'PARENT':
                    return True
                else:
                    return False
            except:
                return True
        else:
            return self.secretNeedsParentPasswordKey

    def getParentPasswordSet(self):
        """
        Get the parent password set key
        """
        if self.useTTSpecificLogin:
            # ok we don't get web account params,
            # this value should have been set from the login response
            self.notify.info("getParentPasswordSet using tt-specific-login")
            try:
                if base.cr.isPaid():
                    return True
                else:
                    return False
            except:
                # when game is starting up, this may return an incorrect value
                return False
        else:
            return self.chatEligibleKey


    #============================================================
    #  Launcher startup
    #============================================================

    def startGame(self):
        self.newTaskManager()
        eventMgr.restart()
        from toontown.toonbase import ToontownStart
