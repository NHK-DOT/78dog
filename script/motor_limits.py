"""Output-shaft motor limits used by the MuJoCo joint torque controllers."""

import numpy as np


IM6014_BRAKE_PEAK = 34.4
IM6014_DRIVE_PEAK = 31.7
BUS_VOLTAGE = 48.0
IM6014_REFERENCE_VOLTAGE = 60.0
IM6014_REFERENCE_SPEED = 54.2
IM6014_NO_LOAD_SPEED = IM6014_REFERENCE_SPEED * BUS_VOLTAGE / IM6014_REFERENCE_VOLTAGE

# Digitized motor-side points (N m, rpm) on Unitree's blue RSpeed trace.
# Map both endpoints onto the marketed output-shaft values at 60 V, 25 C.
# At the same current, approximate the lost voltage headroom by a speed offset.
# Below the last loaded point (~25 rad/s at 48 V), assume a current-limited plateau.
_FOC_TORQUE = np.array([2.61, 2.50, 2.25, 2.00, 1.75, 1.50, 1.25, 1.00, 0.75, 0.50, 0.25, 0.0])
_FOC_RPM = np.array([4400, 4501, 4722, 4950, 5179, 5416, 5645, 5865, 6077, 6280, 6458, 6620])
_DRIVE_TORQUE = IM6014_DRIVE_PEAK * _FOC_TORQUE / _FOC_TORQUE[0]
_DRIVE_SPEED = IM6014_REFERENCE_SPEED * _FOC_RPM / _FOC_RPM[-1] - (IM6014_REFERENCE_SPEED - IM6014_NO_LOAD_SPEED)


def limit_im6014(request, speed):
    drive_limit = np.interp(np.abs(speed), _DRIVE_SPEED, _DRIVE_TORQUE)
    # Only the peak braking torque is published. At rest use the drive limit.
    limit = np.where(request * speed < 0, IM6014_BRAKE_PEAK, drive_limit)
    return np.clip(request, -limit, limit)


# DM-H55 manual Fig. 3 (48 V). Extend the final measured slope from
# 8.5 N m at 791 rpm to the specified 9 N m peak at about 758 rpm.
H55_PEAK = 9.0
_H55_SPEED = np.array([758, 791, 824, 879, 929, 976, 1018, 1038, 1094, 1130, 1155, 1185]) * np.pi / 30
_H55_TORQUE = np.array([H55_PEAK, 8.5, 8, 7, 6, 5, 4, 3.5, 2, 1, 0.3, 0])


def limit_h55(request, speed):
    drive_limit = np.interp(np.abs(speed), _H55_SPEED, _H55_TORQUE)
    limit = np.where(request * speed < 0, H55_PEAK, drive_limit)
    return np.clip(request, -limit, limit)
