"""macOS: ikona w pasku menu (zamiast okna aplikacji) i tapeta.

Tapeta to okno bez ramki na poziomie pulpitu (pod ikonami Findera, nad zwykłą tapetą), na każdym
monitorze i każdym biurku (Spaces). Okno nie przyjmuje kliknięć, a w środku WKWebView pokazuje
stronę z miastem (Three.js) z lokalnego serwera aplikacji.
"""

from __future__ import annotations

import plistlib
import sys
from pathlib import Path

import objc
from AppKit import (NSAlert, NSApp, NSApplication, NSApplicationActivationPolicyAccessory, NSBackingStoreBuffered,
                    NSColor, NSControlStateValueOff, NSControlStateValueOn, NSImage, NSMenu, NSMenuItem,
                    NSScreen, NSSecureTextField, NSStatusBar, NSTextField, NSVariableStatusItemLength, NSWindow,
                    NSWindowCollectionBehaviorCanJoinAllSpaces, NSWindowCollectionBehaviorIgnoresCycle,
                    NSWindowCollectionBehaviorStationary, NSWindowStyleMaskBorderless, NSWindowStyleMaskClosable,
                    NSWindowStyleMaskMiniaturizable, NSWindowStyleMaskResizable, NSWindowStyleMaskTitled,
                    NSWorkspace)
from Foundation import NSURL, NSMakeRect, NSNotificationCenter, NSObject, NSTimer, NSURLRequest
from Quartz import CGWindowLevelForKey, kCGDesktopWindowLevelKey
from WebKit import WKWebView, WKWebViewConfiguration

from . import __version__, selfupdate
from .core import (FPS, HEIGHTS, REPO_LIMITS, SPEEDS, STYLES, Core, Monitor, labels, monitor_choices,
                   pick_monitors)
from .i18n import LANGUAGES, t

LAUNCH_AGENT = Path.home() / "Library" / "LaunchAgents" / "pl.smileyy.kodopolis.plist"
REPO_URL = "https://github.com/SmileyyPK/Kodopolis"


# ---------- start przy logowaniu ----------

def launch_command() -> list[str]:
    if getattr(sys, "frozen", False):
        app = Path(sys.executable).resolve().parents[2]  # Kodopolis.app/Contents/MacOS/Kodopolis
        return ["/usr/bin/open", "-a", str(app)]
    return [sys.executable, "-m", "kodopolis"]


def login_enabled() -> bool:
    return LAUNCH_AGENT.exists()


def set_login(enabled: bool) -> None:
    """Agent użytkownika w ~/Library/LaunchAgents – działa bez uprawnień administratora."""
    if enabled:
        LAUNCH_AGENT.parent.mkdir(parents=True, exist_ok=True)
        plist = {"Label": "pl.smileyy.kodopolis", "ProgramArguments": launch_command(), "RunAtLoad": True,
                 "ProcessType": "Interactive"}
        if not getattr(sys, "frozen", False):
            plist["WorkingDirectory"] = str(Path(__file__).resolve().parents[1])
        LAUNCH_AGENT.write_bytes(plistlib.dumps(plist))
    elif LAUNCH_AGENT.exists():
        LAUNCH_AGENT.unlink()


# ---------- okna ----------

def web_view(frame, url: str) -> WKWebView:
    config = WKWebViewConfiguration.alloc().init()
    view = WKWebView.alloc().initWithFrame_configuration_(frame, config)
    view.setAutoresizingMask_(18)  # szerokość i wysokość za oknem
    view.loadRequest_(NSURLRequest.requestWithURL_(NSURL.URLWithString_(url)))
    return view


def screen_monitors() -> list[tuple[Monitor, object]]:
    """Ekrany Maca jako Monitor (id = numer ekranu w systemie) razem z NSScreen; pierwszy ma pasek menu."""
    result = []
    for index, screen in enumerate(NSScreen.screens()):
        number = screen.deviceDescription().get("NSScreenNumber")
        frame = screen.frame()
        name = screen.localizedName() if hasattr(screen, "localizedName") else t("monitor.screen", n=index + 1)
        result.append((Monitor(str(number if number is not None else index), str(name), int(frame.origin.x),
                               int(frame.origin.y), int(frame.size.width), int(frame.size.height),
                               primary=index == 0), screen))
    return result


def wallpaper_window(screen, url: str) -> NSWindow:
    frame = screen.frame()
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        frame, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, False)
    window.setLevel_(CGWindowLevelForKey(kCGDesktopWindowLevelKey))
    window.setCollectionBehavior_(NSWindowCollectionBehaviorCanJoinAllSpaces | NSWindowCollectionBehaviorStationary
                                  | NSWindowCollectionBehaviorIgnoresCycle)
    window.setIgnoresMouseEvents_(True)
    window.setBackgroundColor_(NSColor.blackColor())
    window.setHasShadow_(False)
    window.setReleasedWhenClosed_(False)
    window.setContentView_(web_view(NSMakeRect(0, 0, frame.size.width, frame.size.height), url))
    window.setFrame_display_(frame, True)
    return window


class AppDelegate(NSObject):
    def initWithCore_(self, core):
        self = objc.super(AppDelegate, self).init()
        if self is None:
            return None
        self.core = core
        self.open_settings = False  # SmileyyHub --settings: po starcie rozwijamy menu z ustawieniami
        self.url = core.start_server()
        self.windows = []
        self.preview = None
        self.last_version = -1
        return self

    # ---------- start ----------

    def applicationDidFinishLaunching_(self, _note):
        self.status_item = NSStatusBar.systemStatusBar().statusItemWithLength_(NSVariableStatusItemLength)
        image = NSImage.imageWithSystemSymbolName_accessibilityDescription_("building.2.fill", "Kodopolis")
        if image is not None:
            image.setTemplate_(True)
            self.status_item.button().setImage_(image)
        else:
            self.status_item.button().setTitle_("Kodopolis")
        self.menu = NSMenu.alloc().init()
        self.menu.setDelegate_(self)
        self.menu.setAutoenablesItems_(False)
        self.status_item.setMenu_(self.menu)
        self.rebuild_menu()
        self.show_wallpaper(self.core.settings.wallpaper)
        NSNotificationCenter.defaultCenter().addObserver_selector_name_object_(
            self, "screensChanged:", "NSApplicationDidChangeScreenParametersNotification", None)
        NSWorkspace.sharedWorkspace().notificationCenter().addObserver_selector_name_object_(
            self, "screensChanged:", "NSWorkspaceDidWakeNotification", None)
        # Status odświeżania pokazujemy w podpowiedzi ikony (raz na sekundę, na głównym wątku).
        NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(1.0, self, "tick:", None, True)
        if self.core.settings.user and self.core.city is None:
            self.core.refresh()
        if not self.core.settings.user:
            self.askUser_(None)
        elif self.open_settings:
            self.performSelector_withObject_afterDelay_("showMenu:", None, 0.6)

    def showMenu_(self, _sender):
        """Ustawienia Kodopolis są w menu na pasku menu: rozwijamy je tak, jakby kliknięto ikonę."""
        NSApp.activateIgnoringOtherApps_(True)
        self.status_item.button().performClick_(None)

    def tick_(self, _timer):
        notice, self.core.update_notice = self.core.update_notice, None
        if notice:
            self.show_update_notice(*notice)
        if self.core.version == self.last_version:
            return
        self.last_version = self.core.version
        s = self.core.status
        tip = s.text if s.busy else (s.error or (f"Kodopolis · @{self.core.settings.user}" if self.core.settings.user
                                                  else "Kodopolis"))
        self.status_item.button().setToolTip_(tip)

    # ---------- tapeta ----------

    @objc.python_method
    def show_wallpaper(self, visible: bool) -> None:
        for window in self.windows:
            window.orderOut_(None)
            window.contentView().removeFromSuperview()
        self.windows = []
        if not visible:
            return
        screens = screen_monitors()
        chosen = {m.id for m in pick_monitors([m for m, _ in screens], self.core.settings.monitor)}
        for monitor, screen in screens:
            if monitor.id not in chosen:
                continue
            window = wallpaper_window(screen, self.url)
            window.orderBack_(None)
            self.windows.append(window)

    def screensChanged_(self, _note):
        self.show_wallpaper(self.core.settings.wallpaper)

    # ---------- menu ----------

    def menuNeedsUpdate_(self, _menu):
        self.rebuild_menu()

    @objc.python_method
    def item(self, menu, title, action=None, key="", state=None, enabled=True, represented=None):
        item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, action, key)
        if action:
            item.setTarget_(self)
        item.setEnabled_(enabled and action is not None)
        if state is not None:
            item.setState_(NSControlStateValueOn if state else NSControlStateValueOff)
        if represented is not None:
            item.setRepresentedObject_(represented)
        menu.addItem_(item)
        return item

    @objc.python_method
    def choices(self, menu, title, key, options):
        sub = NSMenu.alloc().init()
        sub.setAutoenablesItems_(False)
        current = getattr(self.core.settings, key)
        for value, label in options.items():
            self.item(sub, label, "choose:", state=value == current, represented=f"{key}={value}")
        parent = self.item(menu, title)
        parent.setEnabled_(True)
        parent.setSubmenu_(sub)

    @objc.python_method
    def rebuild_menu(self):
        m = self.menu
        m.removeAllItems()
        s, st = self.core.settings, self.core.status
        self.item(m, f"Kodopolis · @{s.user}" if s.user else "Kodopolis", enabled=False)
        if st.busy:
            self.item(m, st.text, enabled=False)
        elif st.error:
            self.item(m, f"⚠︎ {st.error}", enabled=False)
        elif st.text:
            self.item(m, st.text, enabled=False)
        m.addItem_(NSMenuItem.separatorItem())
        self.item(m, t("menu.user"), "askUser:", "u")
        self.item(m, t("menu.refresh"), "refresh:", "r", enabled=bool(s.user) and not st.busy)
        m.addItem_(NSMenuItem.separatorItem())
        self.choices(m, t("menu.style"), "style", labels(STYLES))
        self.choices(m, t("menu.camera"), "speed", labels(SPEEDS))
        self.choices(m, t("menu.height"), "height", labels(HEIGHTS))
        self.choices(m, t("menu.repos"), "max_repos", labels(REPO_LIMITS))
        self.choices(m, t("menu.fps"), "fps", labels(FPS))
        self.item(m, t("menu.labels"), "toggle:", state=s.show_labels, represented="show_labels")
        self.item(m, t("menu.forks"), "toggle:", state=s.include_forks, represented="include_forks")
        m.addItem_(NSMenuItem.separatorItem())
        self.item(m, t("menu.wallpaper"), "toggle:", state=s.wallpaper, represented="wallpaper")
        monitors = [monitor for monitor, _ in screen_monitors()]
        if len(monitors) > 1:
            self.choices(m, t("menu.monitor"), "monitor", monitor_choices(monitors))
        self.item(m, t("menu.preview"), "showPreview:")
        self.item(m, t("menu.token"), "askToken:")
        self.item(m, t("menu.login_mac"), "toggleLogin:", state=login_enabled())
        self.choices(m, t("menu.language"), "language", LANGUAGES)
        m.addItem_(NSMenuItem.separatorItem())
        if self.core.update_status:
            self.item(m, self.core.update_status, "downloadUpdate:")
        elif self.core.update_release:
            self.item(m, selfupdate.t("install_version", version=self.core.update_release.version), "downloadUpdate:")
        else:
            self.item(m, t("menu.check_updates"), "checkUpdates:")
        self.item(m, t("menu.about", version=__version__), "openRepo:")
        self.item(m, t("menu.quit"), "quit:", "q")

    # ---------- akcje ----------

    def choose_(self, sender):
        key, value = sender.representedObject().split("=", 1)
        current = getattr(self.core.settings, key)
        self.core.update(**{key: int(value) if isinstance(current, int) else value})
        if key == "monitor":
            self.show_wallpaper(self.core.settings.wallpaper)
        if key == "language" and self.preview is not None:
            self.preview.setTitle_(t("window.preview"))

    def toggle_(self, sender):
        key = sender.representedObject()
        value = not getattr(self.core.settings, key)
        self.core.update(**{key: value})
        if key == "wallpaper":
            self.show_wallpaper(value)

    def refresh_(self, _sender):
        self.core.refresh()

    @objc.python_method
    def ask(self, title: str, message: str, value: str, secure: bool = False):
        NSApp.activateIgnoringOtherApps_(True)
        alert = NSAlert.alloc().init()
        alert.setMessageText_(title)
        alert.setInformativeText_(message)
        alert.addButtonWithTitle_(t("ask.save"))
        alert.addButtonWithTitle_(t("ask.cancel"))
        field_class = NSSecureTextField if secure else NSTextField
        field = field_class.alloc().initWithFrame_(NSMakeRect(0, 0, 280, 24))
        field.setStringValue_(value)
        alert.setAccessoryView_(field)
        alert.window().setInitialFirstResponder_(field)
        if alert.runModal() != 1000:  # NSAlertFirstButtonReturn
            return None
        return str(field.stringValue()).strip()

    def askUser_(self, _sender):
        from .github import valid_login
        value = self.ask(t("ask.user_title"), t("ask.user_text"), self.core.settings.user)
        if value is None:
            return
        value = value.lstrip("@")
        if value and not valid_login(value):
            self.ask_error(t("gh.invalid_login"))
            return
        if value == self.core.settings.user and value:
            self.core.refresh()
        else:
            self.core.update(user=value)

    def askToken_(self, _sender):
        value = self.ask(t("ask.token_title"), t("ask.token_text"), self.core.settings.token, secure=True)
        if value is not None:
            self.core.update(token=value)

    @objc.python_method
    def ask_error(self, text: str) -> None:
        alert = NSAlert.alloc().init()
        alert.setMessageText_(text)
        alert.runModal()

    def toggleLogin_(self, _sender):
        try:
            set_login(not login_enabled())
        except OSError as error:
            self.ask_error(t("err.login", error=error))

    def showPreview_(self, _sender):
        if self.preview is None:
            style = (NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable
                     | NSWindowStyleMaskResizable)
            window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
                NSMakeRect(0, 0, 1200, 720), style, NSBackingStoreBuffered, False)
            window.setTitle_(t("window.preview"))
            window.setReleasedWhenClosed_(False)
            window.setContentView_(web_view(NSMakeRect(0, 0, 1200, 720), self.url))
            window.center()
            self.preview = window
        NSApp.activateIgnoringOtherApps_(True)
        self.preview.makeKeyAndOrderFront_(None)

    def checkUpdates_(self, _sender):
        self.core.check_updates(manual=True)

    def downloadUpdate_(self, _sender):
        self.core.install_update(
            lambda url: NSWorkspace.sharedWorkspace().openURL_(NSURL.URLWithString_(url)),
            lambda: self.performSelectorOnMainThread_withObject_waitUntilDone_("quit:", None, False))

    @objc.python_method
    def show_update_notice(self, title: str, text: str) -> None:
        alert = NSAlert.alloc().init()
        alert.setMessageText_(title)
        alert.setInformativeText_(text)
        if self.core.update_release:
            alert.addButtonWithTitle_(t("upd.download"))
            alert.addButtonWithTitle_(t("upd.later"))
        NSApp.activateIgnoringOtherApps_(True)
        if alert.runModal() == 1000 and self.core.update_release:  # NSAlertFirstButtonReturn
            self.downloadUpdate_(None)

    def openRepo_(self, _sender):
        NSWorkspace.sharedWorkspace().openURL_(NSURL.URLWithString_(REPO_URL))

    def quit_(self, _sender):
        self.core.stop()
        NSApp.terminate_(None)


def run(open_settings: bool = False) -> None:
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)  # bez ikony w Docku
    core = Core()
    delegate = AppDelegate.alloc().initWithCore_(core)
    delegate.open_settings = open_settings
    app.setDelegate_(delegate)
    core.listeners.append(lambda: None)
    core.start_update_checks()
    app.run()
