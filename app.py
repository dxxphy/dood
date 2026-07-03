import os
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

from task_store import TaskStore
from main_window import MainWindow
from tray import TrayIcon


class TodoApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.dood.todo")
        self.window = None
        self.tray = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        # 强制使用暗色主题
        settings = Gtk.Settings.get_default()
        settings.set_property("gtk-application-prefer-dark-theme", True)

    def do_activate(self):
        if self.window is None:
            self._load_css()
            self._load_icon()
            task_store = TaskStore()
            self.window = MainWindow(self, task_store)
            self.tray = TrayIcon(
                "dood-todo",
                on_show=self._on_show_window,
                on_hide=self._on_hide_window,
                on_quit=self._on_quit,
            )
        self.window.show_as_widget()
        self.window.show_all()

    def _load_css(self):
        css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")
        if os.path.exists(css_path):
            provider = Gtk.CssProvider()
            provider.load_from_path(css_path)
            # 使用 APPLICATION 优先级以覆盖主题
            Gtk.StyleContext.add_provider_for_screen(
                Gdk.Screen.get_default(),
                provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

    def _load_icon(self):
        icon_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "assets",
            "calendar-smile.svg",
        )
        if os.path.exists(icon_path):
            Gtk.Window.set_default_icon_from_file(icon_path)

    def _on_show_window(self):
        if self.window:
            self.window.show_as_widget()
            self.window.show_all()
            self.tray.set_window_visible(True)

    def _on_hide_window(self):
        if self.window:
            self.window.hide()

    def _on_quit(self):
        self.quit()
