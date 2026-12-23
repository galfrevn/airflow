from __future__ import annotations

import traceback
from dataclasses import dataclass

from tools.checks.firstrun import constants, inspection
from tools.checks.firstrun.following import Following
from tools.checks.firstrun.schema import Account, Finding, JourneyEnded, Permission

MICROPHONE = Permission("microphone", "permission.microphone.allow", "permission.microphone.state",
                        "kTCCServiceMicrophone", is_followed_by_question=False)
# Accessibility gives Input Monitoring too, so Input Monitoring goes first to have its own switch tried.
SETTINGS_PERMISSIONS = (
    Permission("input-monitoring", "permission.inputMonitoring.allow", "permission.inputMonitoring.state",
               "kTCCServiceListenEvent", is_followed_by_question=True),
    Permission("accessibility", "permission.accessibility.allow", "permission.accessibility.state",
               "kTCCServiceAccessibility", is_followed_by_question=False),
    Permission("screen-recording", "permission.screenRecording.settings", "permission.screenRecording.state",
               "kTCCServiceScreenCapture", is_followed_by_question=True),
)


@dataclass
class Journey(Following):
    administrator: Account | None = None

    def run(self) -> tuple[Finding, ...]:
        """Go through the first run as a person would and return what went wrong, in order."""
        try:
            self.go_through()
        except JourneyEnded as ending:
            self.report(str(ending))
            self.capture("end")
        except Exception as error:  # noqa: BLE001  whatever breaks the check itself is reported as its result
            traceback.print_exc()
            self.report(f"the check itself failed: {type(error).__name__}: {error}")

        return tuple(self.findings)

    def go_through(self) -> None:
        """Take every step of the first run."""
        self.open_first_time()
        self.allow_microphone()
        for permission in SETTINGS_PERMISSIONS:
            self.allow_in_settings(permission)
        self.wait_for_engine()
        self.ask_core()
        self.open_without_network()

    def open_first_time(self) -> None:
        """Open the installed app and wait for the welcome window."""
        self.begin("open")
        self.administrator = self.machine.add_administrator()
        self.before = self.screen.observe()
        self.machine.open_app()
        self.follow_new_copy("Airflow did not open")
        self.require(lambda: self.shows(MICROPHONE.button), constants.OPENING_WAIT_IN_SECONDS,
                     "the welcome window never asked for the microphone")
        self.check()

    def allow_microphone(self) -> None:
        """Press the button of the window and answer the question macOS asks."""
        self.begin("microphone")
        self.press(MICROPHONE.button)
        self.require(lambda: bool(self.screen.read(constants.QUESTION_PROCESS)), constants.ANSWER_WAIT_IN_SECONDS,
                     "macOS never asked about the microphone")
        self.capture("question")
        if not self.screen.press(constants.QUESTION_PROCESS, constants.ALLOW_BUTTONS):
            raise JourneyEnded("the question of macOS had no button to allow the microphone")

        self.check()
        self.expect_granted(MICROPHONE)

    def allow_in_settings(self, permission: Permission) -> None:
        """Turn on one of the switches of System Settings, leave them, and look for the window without opening it."""
        self.begin(permission.name)
        if self.reaches_switch(permission):
            self.turn_on(permission)
            self.expect_granted(permission)
            self.check(inspection.describe_absence if permission.is_followed_by_question
                       else inspection.describe_window)
        else:
            self.notes.append(f"{self.step}: macOS already allowed it with an earlier permission")

        self.machine.close_settings()
        self.check()
        if inspection.describe_absence(self.screen.observe()):
            self.machine.open_app()

    def reaches_switch(self, permission: Permission) -> bool:
        """Go to the switch of a permission, unless macOS already gave it."""
        if self.shows(permission.granted):
            return False

        if not self.gets_answer(permission):
            self.notes.append(f"{self.step}: the first press of the button showed nothing")
            if not self.gets_answer(permission):
                raise JourneyEnded("System Settings did not open")

        return not self.shows(permission.granted)

    def gets_answer(self, permission: Permission) -> bool:
        """Press the button of a permission and tell whether System Settings opened or macOS gave it."""
        self.press(permission.button)

        return self.waits_until(lambda: self.opens_settings() or self.shows(permission.granted),
                                constants.ANSWER_WAIT_IN_SECONDS)

    def opens_settings(self) -> bool:
        """Accept the question that leads to System Settings when macOS shows it, and tell whether they are open."""
        self.screen.press(constants.SETTINGS_QUESTION_PROCESS, constants.SETTINGS_QUESTION_BUTTONS)

        return constants.SETTINGS_PROCESS in self.screen.observe().window_owners

    def turn_on(self, permission: Permission) -> None:
        """Press the switch, or write the permission when this Mac does not let the switch move."""
        if any(self.moves_switch(permission) for _ in range(constants.SWITCH_ATTEMPTS)):
            return

        self.notes.append(f"{self.step}: the switch did not move, so the permission was written in the database")
        self.machine.allow(permission.service)
        if permission.is_followed_by_question:
            self.quit_and_wait()
            self.machine.open_app()
            self.follow_new_copy("Airflow did not open again")

    def moves_switch(self, permission: Permission) -> bool:
        """Press the switch once, sign when asked, and tell whether the app got the permission."""
        if not self.waits_until(lambda: self.screen.press(constants.SETTINGS_PROCESS, (constants.SETTINGS_SWITCH,)),
                                constants.OPENING_WAIT_IN_SECONDS):
            self.report("System Settings did not list Airflow")
            return False
        if self.waits_until(self.asks_for_password, constants.QUESTION_WAIT_IN_SECONDS):
            self.sign_change()
        self.capture("switch")

        return self.waits_until(lambda: self.accepts_reopening() or self.shows(permission.granted),
                                constants.ANSWER_WAIT_IN_SECONDS)

    def sign_change(self) -> None:
        """Sign as the administrator of this run in the question of System Settings."""
        if self.administrator is None:
            return

        self.screen.sign(constants.SETTINGS_PROCESS, self.administrator)
        self.capture("password")
        self.screen.press(constants.SETTINGS_PROCESS, constants.SIGN_BUTTONS)

    def asks_for_password(self) -> bool:
        """Tell whether System Settings shows its password question."""
        names = {element.text for element in self.screen.read(constants.SETTINGS_PROCESS)}

        return not names.isdisjoint(constants.SIGN_BUTTONS)

    def accepts_reopening(self) -> bool:
        """Press Quit & Reopen when System Settings offers it, and wait for macOS to do both."""
        if not self.screen.press(constants.SETTINGS_PROCESS, constants.REOPEN_BUTTONS):
            return False

        self.wait_for_end()
        self.follow_new_copy("Airflow did not open again after macOS quit it")

        return True

    def wait_for_engine(self) -> None:
        """Let the download finish and the core start, which happens with the window open or not."""
        self.begin("engine")
        self.require(self.machine.is_core_running, constants.INSTALL_WAIT_IN_SECONDS,
                     "the engine was not downloaded and started")
        self.watch_for_crash()
        self.capture("after")

    def ask_core(self) -> None:
        """Close the app and talk to the installed core as the app does."""
        self.begin("core")
        self.quit_and_wait()
        answer = self.machine.ask_core()
        if answer != "ready":
            self.report(f"the installed core did not answer ready, it answered {answer}")

    def open_without_network(self) -> None:
        """Open the installed app again while its release cannot be reached."""
        self.begin("no-network")
        self.machine.set_network(is_reachable=False)
        try:
            self.machine.open_app()
            self.follow_new_copy("Airflow did not open without a connection")
            if not self.waits_until(self.machine.is_core_running, constants.WINDOW_WAIT_IN_SECONDS):
                self.report("the core did not start without a connection")
            self.check()
        finally:
            self.machine.set_network(is_reachable=True)

    def press(self, identifier: str) -> None:
        """Press a control of the welcome window, waiting for it to be there."""
        self.require(lambda: self.screen.press(constants.APP_NAME, (identifier,)),
                     constants.ANSWER_WAIT_IN_SECONDS, f"the welcome window had no button {identifier}")

    def shows(self, wanted: str) -> bool:
        """Tell whether the welcome window has a control with this identifier or text."""
        return any(wanted in (element.identifier, element.text) for element in self.screen.read(constants.APP_NAME))

    def expect_granted(self, permission: Permission) -> None:
        """Report a permission that the window does not show as allowed, or the window when it is the one missing."""
        if self.waits_until(lambda: self.shows(permission.granted), constants.WINDOW_WAIT_IN_SECONDS):
            return

        self.report(inspection.describe_absence(self.screen.observe())
                    or f"the window did not show {permission.name} as allowed")
