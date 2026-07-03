import gi

try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3
    HAS_TRAY = True
except (ValueError, ImportError):
    HAS_TRAY = False

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


class TrayIcon:
    def __init__(self, app_name, on_show=None, on_hide=None, on_quit=None):
        self.app_name = app_name
        self.on_show = on_show
        self.on_hide = on_hide
        self.on_quit = on_quit
        self.window_visible = True
        self.indicator = None

        if HAS_TRAY:
            self._setup_indicator()
        else:
            print("警告: 未安装 gir1.2-ayatanaappindicator3-0.1，系统托盘功能不可用")

    def _setup_indicator(self):
        self.indicator = AyatanaAppIndicator3.Indicator.new(
            self.app_name,
            "task-due",
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)

        menu = Gtk.Menu()

        self.toggle_item = Gtk.MenuItem(label="隐藏窗口")
        self.toggle_item.connect("activate", self._on_toggle)
        menu.append(self.toggle_item)

        quit_item = Gtk.MenuItem(label="退出")
        quit_item.connect("activate", self._on_quit)
        menu.append(quit_item)

        menu.show_all()
        self.indicator.set_menu(menu)

    def _on_toggle(self, item):
        self.window_visible = not self.window_visible
        if self.window_visible:
            if self.on_show:
                self.on_show()
            self.toggle_item.set_label("隐藏窗口")
        else:
            if self.on_hide:
                self.on_hide()
            self.toggle_item.set_label("显示窗口")

    def _on_quit(self, item):
        if self.on_quit:
            self.on_quit()

    def set_window_visible(self, visible):
        self.window_visible = visible
        if self.toggle_item:
            self.toggle_item.set_label("隐藏窗口" if visible else "显示窗口")

    def show(self):
        if self.indicator:
            self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)

    def hide(self):
        if self.indicator:
            self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.PASSIVE)
