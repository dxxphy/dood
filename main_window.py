import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

from task_row import TaskRow


DATE_TASK_CATEGORY = "dated"
LONG_TERM_CATEGORY = "longterm"
WIDGET_WIDTH = 430


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app, task_store):
        super().__init__(application=app, title="dood")
        self.task_store = task_store
        self._configure_transparency()
        self.set_default_size(WIDGET_WIDTH, 720)
        self.set_keep_above(False)
        self.set_accept_focus(True)
        self.widget_mode = False
        self._drag_start = None
        self.listboxes = {}
        self.show_due = {}
        self.empty_labels = {}
        self.set_gravity(Gdk.Gravity.NORTH_WEST)
        self.connect("map-event", self._on_window_mapped)
        self._build_ui()
        self.pin_btn.set_active(True)
        self._refresh_all()
        GLib.timeout_add_seconds(300, self._on_periodic_refresh)

    def _configure_transparency(self):
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)
        self.set_app_paintable(True)

    def _build_ui(self):
        self.get_style_context().add_class("main-window")

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        root.pack_start(self._build_header(), False, False, 0)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.get_style_context().add_class("task-scroll")
        root.pack_start(scroll, True, True, 0)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        content.set_margin_bottom(8)
        scroll.add(content)

        calendar_panel = self._build_calendar_panel()
        content.pack_start(calendar_panel, False, False, 0)

        self.selected_date_label, self.date_task_entry = self._build_date_section(content)
        self.week_label = self._build_plain_section(content, "最近一周截止任务", "week", show_due=True)
        self.longterm_label, self.longterm_entry = self._build_long_term_section(content)

    def _build_header(self):
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        hbox.get_style_context().add_class("header-bar")

        title = Gtk.Label(label="dood")
        title.set_hexpand(True)
        title.set_xalign(0)
        title.set_tooltip_text("拖动这里移动窗口")
        drag_box = self._build_drag_handle(title)
        hbox.pack_start(drag_box, True, True, 8)

        self.pin_btn = Gtk.ToggleButton()
        self.pin_btn.set_relief(Gtk.ReliefStyle.NONE)
        self.pin_btn.get_style_context().add_class("header-btn")
        pin_icon = Gtk.Image.new_from_icon_name("view-pin-symbolic", Gtk.IconSize.SMALL_TOOLBAR)
        self.pin_btn.add(pin_icon)
        self.pin_btn.set_tooltip_text("桌面小组件模式")
        self.pin_btn.connect("toggled", self._on_toggle_widget_mode)
        hbox.pack_end(self.pin_btn, False, False, 0)

        hide_btn = Gtk.Button()
        hide_btn.set_relief(Gtk.ReliefStyle.NONE)
        hide_btn.get_style_context().add_class("header-btn")
        hide_icon = Gtk.Image.new_from_icon_name("window-minimize-symbolic", Gtk.IconSize.SMALL_TOOLBAR)
        hide_btn.add(hide_icon)
        hide_btn.set_tooltip_text("隐藏到托盘")
        hide_btn.connect("clicked", self._on_hide_to_tray)
        hbox.pack_end(hide_btn, False, False, 0)

        return hbox

    def _build_drag_handle(self, child):
        event_box = Gtk.EventBox()
        event_box.set_visible_window(True)
        event_box.get_style_context().add_class("drag-handle")
        event_box.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
        )
        event_box.connect("button-press-event", self._on_header_button_press)
        event_box.connect("button-release-event", self._on_header_button_release)
        event_box.connect("motion-notify-event", self._on_header_motion_notify)
        event_box.add(child)
        return event_box

    def _build_calendar_panel(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        vbox.get_style_context().add_class("calendar-panel")
        vbox.set_margin_start(8)
        vbox.set_margin_end(8)
        vbox.set_margin_top(8)
        vbox.set_margin_bottom(4)

        self.calendar = Gtk.Calendar()
        self.calendar.connect("day-selected", self._on_date_selected)
        self.calendar.connect("month-changed", self._on_calendar_month_changed)
        vbox.pack_start(self.calendar, False, False, 0)

        return vbox

    def _build_date_section(self, content):
        section, title_label, listbox = self._build_section("选中日期截止任务", "date")
        content.pack_start(section, False, False, 0)

        add_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        add_box.get_style_context().add_class("inline-add")
        add_box.set_margin_start(8)
        add_box.set_margin_end(8)
        add_box.set_margin_bottom(4)

        entry = Gtk.Entry()
        entry.set_placeholder_text("添加到选中日期...")
        entry.set_hexpand(True)
        entry.connect("activate", self._on_add_date_task)
        add_box.pack_start(entry, True, True, 0)

        add_btn = Gtk.Button()
        add_btn.set_tooltip_text("添加到选中日期")
        add_icon = Gtk.Image.new_from_icon_name("list-add-symbolic", Gtk.IconSize.SMALL_TOOLBAR)
        add_btn.add(add_icon)
        add_btn.connect("clicked", self._on_add_date_task)
        add_box.pack_start(add_btn, False, False, 0)

        section.pack_start(add_box, False, False, 0)
        section.reorder_child(add_box, 1)

        return title_label, entry

    def _build_plain_section(self, content, title, section_id, show_due=False):
        section, title_label, listbox = self._build_section(title, section_id, show_due=show_due)
        content.pack_start(section, False, False, 0)
        return title_label

    def _build_long_term_section(self, content):
        section, title_label, listbox = self._build_section("长期任务", "longterm")
        content.pack_start(section, False, False, 0)

        add_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        add_box.get_style_context().add_class("inline-add")
        add_box.set_margin_start(8)
        add_box.set_margin_end(8)
        add_box.set_margin_bottom(4)

        entry = Gtk.Entry()
        entry.set_placeholder_text("添加长期任务...")
        entry.set_hexpand(True)
        entry.connect("activate", self._on_add_longterm_task)
        add_box.pack_start(entry, True, True, 0)

        add_btn = Gtk.Button()
        add_btn.set_tooltip_text("添加长期任务")
        add_icon = Gtk.Image.new_from_icon_name("list-add-symbolic", Gtk.IconSize.SMALL_TOOLBAR)
        add_btn.add(add_icon)
        add_btn.connect("clicked", self._on_add_longterm_task)
        add_box.pack_start(add_btn, False, False, 0)

        section.pack_start(add_box, False, False, 0)
        section.reorder_child(add_box, 1)

        return title_label, entry

    def _build_section(self, title, section_id, show_due=False):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        vbox.get_style_context().add_class("task-section")

        title_label = Gtk.Label(label=title)
        title_label.set_xalign(0)
        title_label.get_style_context().add_class("section-title")
        title_label.set_margin_start(8)
        vbox.pack_start(title_label, False, False, 0)

        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        listbox.get_style_context().add_class("task-list")
        self.listboxes[section_id] = listbox
        self.show_due[section_id] = show_due
        vbox.pack_start(listbox, False, False, 0)

        empty_label = Gtk.Label(label="")
        empty_label.set_no_show_all(True)
        empty_label.set_xalign(0)
        empty_label.get_style_context().add_class("empty-label")
        empty_label.set_margin_start(16)
        empty_label.set_margin_end(16)
        empty_label.set_margin_top(4)
        empty_label.set_margin_bottom(8)
        self.empty_labels[section_id] = empty_label
        vbox.pack_start(empty_label, False, False, 0)

        separator = Gtk.Separator()
        vbox.pack_start(separator, False, False, 0)

        return vbox, title_label, listbox

    def _refresh_all(self):
        self._refresh_calendar_marks()
        self._refresh_date_tasks()
        self._refresh_week_tasks()
        self._refresh_longterm_tasks()

    def _refresh_listbox(self, section_id, tasks, empty_text):
        listbox = self.listboxes[section_id]
        for child in listbox.get_children():
            listbox.remove(child)

        show_due = self.show_due.get(section_id, False)
        for task in tasks:
            row = TaskRow(
                task,
                on_toggle=self._on_task_toggled,
                on_delete=self._on_task_deleted,
                show_due=show_due,
            )
            listbox.add(row)

        empty_label = self.empty_labels[section_id]
        empty_label.set_text(empty_text if not tasks else "")
        if tasks:
            empty_label.hide()
        else:
            empty_label.show()
        listbox.show_all()

    def _refresh_calendar_marks(self):
        self.calendar.clear_marks()
        visible_year, visible_month, _ = self.calendar.get_date()
        visible_month += 1
        for date_str in self.task_store.get_dates_with_tasks():
            try:
                year_str, month_str, day_str = date_str.split("-")
                if int(year_str) == visible_year and int(month_str) == visible_month:
                    self.calendar.mark_day(int(day_str))
            except (ValueError, IndexError):
                pass

    def _refresh_date_tasks(self):
        date_str = self._selected_date()
        tasks = self.task_store.get_tasks_for_date(date_str)
        done = sum(1 for task in tasks if task.get("completed"))
        self.selected_date_label.set_text(f"{date_str} 截止任务 ({done}/{len(tasks)})")
        self._refresh_listbox("date", tasks, "这一天没有截止任务")

    def _refresh_week_tasks(self):
        tasks = self.task_store.get_upcoming_week_tasks()
        done = sum(1 for task in tasks if task.get("completed"))
        self.week_label.set_text(f"最近一周截止任务 ({done}/{len(tasks)})")
        self._refresh_listbox("week", tasks, "未来 7 天没有截止任务")

    def _refresh_longterm_tasks(self):
        tasks = self.task_store.get_long_term_tasks()
        done = sum(1 for task in tasks if task.get("completed"))
        self.longterm_label.set_text(f"长期任务 ({done}/{len(tasks)})")
        self._refresh_listbox("longterm", tasks, "还没有长期任务")

    def _selected_date(self):
        year, month, day = self.calendar.get_date()
        return f"{year}-{month + 1:02d}-{day:02d}"

    def _on_add_date_task(self, widget):
        text = self.date_task_entry.get_text().strip()
        if not text:
            return
        self.task_store.add_task(text, DATE_TASK_CATEGORY, self._selected_date())
        self.date_task_entry.set_text("")
        self._refresh_all()
        self.date_task_entry.grab_focus()

    def _on_add_longterm_task(self, widget):
        text = self.longterm_entry.get_text().strip()
        if not text:
            return
        self.task_store.add_task(text, LONG_TERM_CATEGORY, None)
        self.longterm_entry.set_text("")
        self._refresh_all()
        self.longterm_entry.grab_focus()

    def _on_task_toggled(self, task_id, completed):
        self.task_store.complete_task(task_id, completed)
        self._refresh_all()

    def _on_task_deleted(self, task_id):
        self.task_store.delete_task(task_id)
        self._refresh_all()

    def _on_date_selected(self, calendar):
        self._refresh_all()

    def _on_calendar_month_changed(self, calendar):
        self._refresh_calendar_marks()

    def _on_periodic_refresh(self):
        self._refresh_week_tasks()
        return True

    def show_as_widget(self):
        if self.pin_btn.get_active():
            self._apply_widget_mode()
        else:
            self.pin_btn.set_active(True)

    def _on_window_mapped(self, window, event):
        if self.widget_mode:
            self._queue_widget_placement()
        return False

    def _on_header_button_press(self, widget, event):
        if event.button == 1:
            win_x, win_y = self.get_position()
            self._drag_start = (
                int(event.x_root),
                int(event.y_root),
                win_x,
                win_y,
            )
            self.begin_move_drag(
                event.button,
                int(event.x_root),
                int(event.y_root),
                event.time,
            )
            return True
        return False

    def _on_header_motion_notify(self, widget, event):
        if self._drag_start is None:
            return False

        start_x, start_y, win_x, win_y = self._drag_start
        self.move(
            win_x + int(event.x_root) - start_x,
            win_y + int(event.y_root) - start_y,
        )
        return True

    def _on_header_button_release(self, widget, event):
        if event.button == 1:
            self._drag_start = None
            return True
        return False

    def _on_toggle_widget_mode(self, button):
        self.widget_mode = button.get_active()
        self._apply_widget_mode()

    def _apply_widget_mode(self):
        context = self.get_style_context()
        if self.widget_mode:
            self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
            self.set_decorated(False)
            self.set_skip_taskbar_hint(True)
            self.set_skip_pager_hint(True)
            self.set_keep_above(False)
            self.set_keep_below(False)
            self.set_accept_focus(True)
            self.stick()
            self.pin_btn.set_tooltip_text("退出桌面小组件模式")
            context.add_class("widget-mode")
            self._queue_widget_placement()
        else:
            self.set_type_hint(Gdk.WindowTypeHint.NORMAL)
            self.set_keep_below(False)
            self.set_skip_taskbar_hint(False)
            self.set_skip_pager_hint(False)
            self.unstick()
            self.set_decorated(True)
            self.pin_btn.set_tooltip_text("桌面小组件模式")
            context.remove_class("widget-mode")

    def _queue_widget_placement(self):
        GLib.idle_add(self._place_widget_window)
        GLib.timeout_add(100, self._place_widget_window)
        GLib.timeout_add(500, self._place_widget_window)

    def _place_widget_window(self):
        if not self.widget_mode:
            return False

        screen = self.get_screen()
        geometry = self._get_leftmost_monitor_geometry(screen)
        self.move(geometry.x, geometry.y)
        self.resize(WIDGET_WIDTH, geometry.height)
        return False

    def _get_leftmost_monitor_geometry(self, screen):
        monitor_count = screen.get_n_monitors()
        if monitor_count <= 0:
            return screen.get_monitor_geometry(0)

        leftmost = screen.get_monitor_geometry(0)
        for monitor in range(1, monitor_count):
            geometry = screen.get_monitor_geometry(monitor)
            if geometry.x < leftmost.x:
                leftmost = geometry
        return leftmost

    def _on_hide_to_tray(self, button):
        self.hide()
        app = self.get_application()
        if hasattr(app, "tray"):
            app.tray.set_window_visible(False)
