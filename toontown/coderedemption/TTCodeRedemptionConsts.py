from enum import IntEnum
from panda3d.core import ConfigVariableInt

DefaultDbName = 'tt_code_redemption'

class RedeemErrors(IntEnum):
    Success = 0
    CodeDoesntExist = 1
    CodeIsExpired = 2
    CodeAlreadyRedeemed = 3
    AwardCouldntBeGiven = 4
    TooManyAttempts = 5
    SystemUnavailable = 6


# for ~code response
RedeemErrorStrings = {
    RedeemErrors.Success: 'Success',
    RedeemErrors.CodeDoesntExist: 'Invalid code',
    RedeemErrors.CodeIsExpired: 'Code is expired',
    RedeemErrors.CodeAlreadyRedeemed: 'Code has already been redeemed',
    RedeemErrors.AwardCouldntBeGiven: 'Award could not be given',
    RedeemErrors.TooManyAttempts: 'Too many attempts, code ignored',
    RedeemErrors.SystemUnavailable: 'Code redemption is currently unavailable',
    }

assert len(RedeemErrorStrings) == len(RedeemErrors)

MaxCustomCodeLen = ConfigVariableInt('tt-max-custom-code-len', 16).getValue()
