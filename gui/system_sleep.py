import os
import re
import subprocess
import sys


GUID_PATTERN = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
HEX_VALUE_PATTERN = re.compile(r"0x([0-9a-fA-F]+)")


class SleepPolicyGuard:
    """Temporarily disable Windows idle sleep and restore the original policy."""

    def __init__(self, platform_name=None, command_runner=None):
        self._platform_name = platform_name or os.name
        self._command_runner = command_runner or subprocess.run
        self._scheme_guid = None
        self._ac_timeout_seconds = None
        self._dc_timeout_seconds = None
        self._active = False

    @property
    def active(self):
        return self._active

    def _run_powercfg(self, *arguments):
        kwargs = {
            "capture_output": True,
            "text": True,
            "check": False,
        }
        if self._platform_name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        return self._command_runner(["powercfg", *map(str, arguments)], **kwargs)

    def _active_scheme_guid(self):
        result = self._run_powercfg("/getactivescheme")
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "Could not read the active power scheme.")
        match = GUID_PATTERN.search(result.stdout)
        if match is None:
            raise RuntimeError("Could not parse the active power scheme GUID.")
        return match.group(0)

    def _sleep_timeouts(self, scheme_guid):
        result = self._run_powercfg(
            "/query", scheme_guid, "SUB_SLEEP", "STANDBYIDLE"
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "Could not read sleep timeouts.")
        values = HEX_VALUE_PATTERN.findall(result.stdout)
        if len(values) < 2:
            raise RuntimeError("Could not parse AC and DC sleep timeouts.")
        return int(values[-2], 16), int(values[-1], 16)

    def _set_timeouts(self, scheme_guid, ac_seconds, dc_seconds):
        commands = (
            ("/setacvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", ac_seconds),
            ("/setdcvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", dc_seconds),
        )
        for command in commands:
            result = self._run_powercfg(*command)
            if result.returncode != 0:
                raise RuntimeError(result.stderr.strip() or "Could not update sleep timeout.")

    def _apply_if_active(self, scheme_guid):
        if self._active_scheme_guid().lower() == scheme_guid.lower():
            result = self._run_powercfg("/setactive", scheme_guid)
            if result.returncode != 0:
                raise RuntimeError(result.stderr.strip() or "Could not apply power scheme.")

    def disable_sleep(self):
        if self._platform_name != "nt" or self._active:
            return False
        scheme_guid = None
        ac_seconds = None
        dc_seconds = None
        try:
            scheme_guid = self._active_scheme_guid()
            ac_seconds, dc_seconds = self._sleep_timeouts(scheme_guid)
            self._set_timeouts(scheme_guid, 0, 0)
            self._apply_if_active(scheme_guid)
        except (OSError, RuntimeError) as error:
            if scheme_guid is not None and ac_seconds is not None and dc_seconds is not None:
                try:
                    self._set_timeouts(scheme_guid, ac_seconds, dc_seconds)
                    self._apply_if_active(scheme_guid)
                except (OSError, RuntimeError):
                    pass
            print(f"Warning: automatic sleep could not be disabled: {error}", file=sys.stderr)
            return False

        self._scheme_guid = scheme_guid
        self._ac_timeout_seconds = ac_seconds
        self._dc_timeout_seconds = dc_seconds
        self._active = True
        return True

    def restore(self):
        if not self._active:
            return False
        scheme_guid = self._scheme_guid
        try:
            self._set_timeouts(
                scheme_guid,
                self._ac_timeout_seconds,
                self._dc_timeout_seconds,
            )
            self._apply_if_active(scheme_guid)
        except (OSError, RuntimeError) as error:
            print(f"Warning: original sleep settings could not be restored: {error}", file=sys.stderr)
            return False

        self._active = False
        return True
