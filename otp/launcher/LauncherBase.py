
##################################################
#                                                #
# OTP Python Game Launcher Base Class            #
#                                                #
##################################################

import sys
import os
import time
import builtins

# Import PANDA files
from panda3d.core import ConfigVariableBool, ConfigVariableString, HTTPClient, Filename, Notify, MultiplexStream, TrueClock

# Import DIRECT files
from direct.showbase.DirectObject import DirectObject
from direct.task.MiniTask import MiniTaskManager
from direct.directnotify.DirectNotifyGlobal import *

# Redirect Python output and err to the same file
class LogAndOutput:
    def __init__(self, orig, log):
        self.orig = orig
        self.log = log
        self.console = False

    def write(self, str):
        self.log.write(str)
        self.log.flush()

        if self.console:
            self.orig.write(str)
            self.orig.flush()

    def flush(self):
        self.log.flush()
        self.orig.flush()

class LauncherBase(DirectObject):
    # override and redefine
    GameName = 'game'

    # What is the name of the game log file?
    GameLogFilenameKey = "GAMELOG_FILENAME"
    # Used to tell flash when the window finally opens
    PandaWindowOpenKey = "PANDA_WINDOW_OPEN"
    # Used to tell browser panda exit status (0 means everything normal)
    PandaErrorCodeKey = "PANDA_ERROR_CODE"
    # Used to keep track of whether or not this is a new installation
    NewInstallationKey = "IS_NEW_INSTALLATION"
    # Used to keep track of the last login name that was entered
    LastLoginKey = "LAST_LOGIN"
    # Used to keep track of the fact that a user has logged in
    UserLoggedInKey = "USER_LOGGED_IN"
    # Used to keep track of the fact that a paid user has logged in
    PaidUserLoggedInKey = "PAID_USER_LOGGED_IN"
    # Referrer code
    ReferrerKey = "REFERRER_CODE"
    # Period timer seconds remaining
    PeriodTimeRemainingKey = "PERIOD_TIME_REMAINING"
    # Period name
    PeriodNameKey = "PERIOD_NAME"
    # Period name
    SwidKey = "SWID"
    # The DISL Token
    DISLTokenKey = "DISLTOKEN"

    def __init__(self):
        self.started = False

        # This line is to ensure that Python is running in opt mode -OO.
        if __debug__:
            print("WARNING: Client should run Python optimized -OO")

        self.taskMgrStarted = False

        # Setup the log files
        # We want C++ and Python to both go to the same log so they
        # will be interlaced properly.

        self.pandaErrorCode = 0

        # match log format specified in installerBase.cxx,
        # want this fmt so log files can be sorted oldest first based on name,
        # and so old open handles to logs don't prevent game from starting
        ltime = time.localtime()
        logSuffix = "%02d%02d%02d_%02d%02d%02d" % (ltime[0]-2000,ltime[1],ltime[2],ltime[3],ltime[4],ltime[5])
        logPrefix = self.getLogFileName() + '-'
        logfile = logPrefix + logSuffix + '.log'

        # old game log deletion now managed by activeX control
        ## Delete old log files so they do not clog up the disk
        ##if os.path.exists(logfile):
        ##    os.remove(logfile)

        # Open the new one for appending
        # Make sure you use 'a' mode (appending) because both Python and
        # Panda open this same filename to write to. Append mode has the nice
        # property of seeking to the end of the output stream before actually
        # writing to the file. 'w' mode does not do this, so you will see Panda
        # output and Python output not interlaced properly.
        log = open(logfile, 'a')

        logOut = LogAndOutput(sys.__stdout__, log)
        logErr = LogAndOutput(sys.__stderr__, log)
        sys.stdout = logOut
        sys.stderr = logErr

        # Write to the log
        print("\n\nStarting %s..." % self.GameName)
        print(("Current time: " + time.asctime(time.localtime(time.time()))
               + " " + time.tzname[0]))
        print("sys.path = ", sys.path)
        print("sys.argv = ", sys.argv)
        print("os.environ = ", os.environ)

        # We'll need a MiniTaskManager to manage our download tasks
        # before we've downloaded enough to start the real one.
        self.miniTaskMgr = MiniTaskManager()

        self.setServerVersion(ConfigVariableString("server-version", "no_version_set").getValue())

        # Give Panda the same log we use
        self.nout = MultiplexStream()
        Notify.ptr().setOstreamPtr(self.nout, 0)
        self.nout.addFile(Filename(logfile))

        if ConfigVariableBool('console-output', False).getValue():
            # Dupe output to the console (stderr, stdout) only if a
            # developer has asked us to via the prc file.
            self.nout.addStandardOutput()
            sys.stdout.console = True
            sys.stderr.console = True

        # create a DirectNotify category for the Launcher
        self.notify = directNotify.newCategory("Launcher")

        # The launcher needs a reliable clock for various reasons
        self.clock = TrueClock.getGlobalPtr()

        # This prefix is also prepended to screenshot filenames.
        self.logPrefix = logPrefix

        # Is this the test server?
        self.testServerFlag = self.getTestServerFlag()
        self.notify.info("isTestServer: %s" % (self.testServerFlag))

        self.gameServer = self.getGameServer()
        self.notify.info("Game Server %s" % (self.gameServer))

        self.goUserName = ""

        self.lastLauncherMsg = None

        # set the gamelog filename in the registry
        self.setRegistry(self.GameLogFilenameKey, logfile)

        # Phase at which we may open a 3d window and start the show
        self.showPhase = 3.5

        self.currentPhase = 4

        # Make sure we were able to run Configrc.  Check the server
        # version as a flag for this.
        if self.getServerVersion() == 'no_version_set':
            self.setPandaErrorCode(10)
            self.notify.info("Aborting, Configrc did not run!")
            sys.exit()

        self.launcherMessage(self.Localizer.LauncherStartingMessage)

        # Every download uses this HTTPClient.
        self.http = HTTPClient()

        # Start in the foreground
        self.foreground()

    def getTime(self):
        return self.clock.getShortTime()

    def isDummy(self):
        # Is this the DummyLauncher? No
        return 0


    #============================================================
    #   Priority functions
    #============================================================

    def background(self):
        # Make the launcher operate in the background
        self.notify.info('background: Launcher now operating in background')
        self.backgrounded = 1

    def foreground(self):
        # Make the launcher operate in the foreground
        self.notify.info('foreground: Launcher now operating in foreground')
        self.backgrounded = 0

    #============================================================
    #   Registry functions
    #============================================================

    def setRegistry(self, key, value):
        self.notify.info('DEPRECATED setRegistry: %s = %s' % (key, value))
        return

    def getRegistry(self, key):
        self.notify.info('DEPRECATED getRegistry: %s' % (key))
        return None

    #============================================================
    #  Main flow control of Launcher
    #============================================================

    def maybeStartGame(self):
        """
        This function gets called whenever the Launcher determines it has
        finished updating everything that was previously downloaded, and
        either has hit a phase it has not completed, or is completely done.
        Here, we decide if we are in a high enough phase to start the game
        and if we are, throw the event that kicks everything off.
        Note: you will get this event multiple times, so you probably
        want to acceptOnce
        """
        if (not self.started and self.currentPhase >= self.showPhase):
            self.started = True
            self.notify.info("maybeStartGame: starting game")
            self.launcherMessage(self.Localizer.LauncherStartingGame)
            # Go into the background now since Panda will be fired up shortly
            self.background()
            # Put ourselves in the global dict
            builtins.launcher = self
            # Start the show
            self.startGame()
            self.cleanup()

    def _runTaskManager(self):
        """ Runs the task manager main loop.  This means running the
        mini task manager initially, until we have started the main
        task manager, and then it runs the main task manager
        instead. """

        if(not self.taskMgrStarted):
            self.miniTaskMgr.run()
            self.notify.info("Switching task managers.")
        taskMgr.run()

    def _stepMiniTaskManager(self, task):
        """ This task is queued up on the main task manager to run the
        mini task manager, until it has no more tasks.  This is used
        to transition from the mini task manager to the main task
        manager. """

        self.miniTaskMgr.step()
        if self.miniTaskMgr.taskList:
            return task.cont
        self.notify.info("Stopping mini task manager.")
        self.miniTaskMgr = None
        return task.done

    def newTaskManager(self):
        """ A derived class should call this, for instance in
        startGame, as soon as the main task manager can be safely
        created. """
        self.taskMgrStarted = True
        if self.miniTaskMgr.running:
            self.miniTaskMgr.stop()

        from direct.task.TaskManagerGlobal import taskMgr
        taskMgr.remove('miniTaskManager')
        taskMgr.add(self._stepMiniTaskManager, 'miniTaskManager')

    def mainLoop(self):
        # Put the whole show in a try..except block, so we can catch Python
        # exceptions and set the appropriate error code.
        try:
            self._runTaskManager()

        except SystemExit:
            # Presumably the window has already been shut down here, but shut
            # it down again for good measure.
            if hasattr(__builtin__, "base"):
                base.destroy()

            self.notify.info("Normal exit.")
            raise

        except:
            # Some unexpected Python exception; this is error code 12 for the
            # installer.
            self.setPandaErrorCode(12)
            self.notify.warning("Handling Python exception.")

            if hasattr(__builtin__, "base") and \
               getattr(base, "cr", None):
                # Tell the AI (if we have one) why we're going down.
                if base.cr.timeManager:
                    from otp.otpbase import OTPGlobals
                    base.cr.timeManager.setDisconnectReason(OTPGlobals.DisconnectPythonError)
                    base.cr.timeManager.setExceptionInfo()

                # Tell the server we're gone too.
                base.cr.sendDisconnect()

            if hasattr(__builtin__, "base"):
                # Clean up showbase correctly.
                base.destroy()

            self.notify.info("Exception exit.\n")
            import traceback
            traceback.print_exc()
            sys.exit()

    def isDownloadComplete(self):
        return True

    #============================================================
    #  Patching functions
    #============================================================

    def launcherMessage(self, msg):
        """
        Display a message on the flash movie
        """
        if msg != self.lastLauncherMsg:
            self.lastLauncherMsg = msg
            self.notify.info(msg)

    #============================================================
    # Interface of launcher to the rest of the game
    #============================================================

    def isTestServer(self):
        return self.testServerFlag

    def recordPeriodTimeRemaining(self, secondsRemaining):
        self.setValue(self.PeriodTimeRemainingKey, int(secondsRemaining))

    def recordPeriodName(self, periodName):
        self.setValue(self.PeriodNameKey, periodName)

    def recordSwid(self, swid):
        self.setValue(self.SwidKey, swid)

    def getGoUserName(self):
        return self.goUserName

    def setGoUserName(self, userName):
        self.goUserName = userName

    def setPandaWindowOpen(self):
        """
        Call this when the window is finally opened so
        flash knows it can exit
        """
        self.setValue(self.PandaWindowOpenKey, 1)

    def setPandaErrorCode(self, code):
        """
        Set the exit code of panda. 0 means everything ok
        """
        self.notify.info("setting panda error code to %s" % (code))
        self.pandaErrorCode = code

    def getPandaErrorCode(self):
        return self.pandaErrorCode

    def setDisconnectDetailsNormal(self):
        self.notify.info("Setting Disconnect Details normal")
        self.disconnectCode = 0
        self.disconnectMsg = 'normal'

    def setDisconnectDetails(self, newCode, newMsg):
        self.notify.info("New Disconnect Details: %s - %s " % (newCode,newMsg))
        self.disconnectCode = newCode
        self.disconnectMsg = newMsg

    def setServerVersion(self, version):
        """
        Set the server version.
        """
        self.ServerVersion = version

    def getServerVersion(self):
        return self.ServerVersion

    def getIsNewInstallation(self):
        """
        is this a new installation?
        """
        result = self.getValue(self.NewInstallationKey, 1)
        result = ConfigVariableBool("new-installation", result).getValue()
        return result

    def setIsNotNewInstallation(self):
        """
        Set that this is no longer a new installation
        (has created account or logged in)
        """
        self.setValue(self.NewInstallationKey, 0)

    def getLastLogin(self):
        """
        Get the last login
        """
        return self.getValue(self.LastLoginKey, '')

    def setLastLogin(self, login):
        """
        Set a new 'last login'
        """
        self.setValue(self.LastLoginKey, login)

    def setUserLoggedIn(self):
        """
        Set that a user has logged in.
        """
        self.setValue(self.UserLoggedInKey, '1')  # since these are flags they should really be 1, not '1'

    def setPaidUserLoggedIn(self):
        """
        Set that a paid user has logged in
        """
        self.setValue(self.PaidUserLoggedInKey, '1') # since these are flags they should really be 1, not '1'

    def getReferrerCode(self):
        """
        Get the referrer code
        """
        return self.getValue(self.ReferrerKey, None)

    def getPhaseComplete(self, phase):
        return True

    def getPercentPhaseComplete(self, phase):
        return 100

    #============================================================
    # Functions for controlling the bandwidth
    #============================================================

    def MakeNTFSFilesGlobalWriteable(self, pathToSet = None ):
        if not self.WIN32:
            return
        import win32api

        if(pathToSet == None):
            pathToSet = self.getInstallDir()
        else:
            # make sure both phase_4.mf and phase_4.mf.pz are changed, if they exist
            pathToSet = pathToSet.cStr() + "*"

        DrivePath = pathToSet[0:3]   # assumes INSTALL_DIR and file paths starts with 'DRIVE:\'

        try:
            volname, volsernum, maxfilenamlen, sysflags, filesystemtype = win32api.GetVolumeInformation(DrivePath)
        except:
            return

        # if NTFS, run cacls to change the entire TT dir tree to Everyone:F
        if(self.win32con_FILE_PERSISTENT_ACLS & sysflags):
            self.notify.info('NTFS detected, making files global writeable\n')
            win32dir = win32api.GetWindowsDirectory()
            cmdLine = win32dir + "\\system32\\cacls.exe \"" + pathToSet  + "\" /T /E /C /G Everyone:F > nul"
            os.system(cmdLine)

    #============================================================
    #  Cleanup
    #============================================================

    def cleanup(self):
        self.notify.info('cleanup: cleaning up Launcher')
        self.ignoreAll()
        del self.clock
        del self.http

    def getBlue(self):
        # Games that potentially use a blue token should override
        return None

    def getPlayToken(self):
        # Games that potentially use a playtoken should override
        return None

    def getDISLToken(self):
        """
        Get the DISLToken out of the store and return it.  The
        DISLToken is not saved; if this method is called a second
        time it will return None.
        """
        DISLToken = self.getValue(self.DISLTokenKey)
        # Immediately clear out the DISLToken so it will be more
        # difficult for a hacker to play with it
        self.setValue(self.DISLTokenKey, "")
        if DISLToken == "NO DISLTOKEN":
            DISLToken = None
        return DISLToken
