import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Pango


class TaskRow(Gtk.ListBoxRow):
    def __init__(self, task, on_toggle=None, on_delete=None, show_due=False):
        super().__init__()
        self.task = task
        self.on_toggle = on_toggle
        self.on_delete = on_delete
        self.show_due = show_due
        self.get_style_context().add_class("task-row")
        self._build_ui()

    def _build_ui(self):
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        hbox.set_margin_start(4)
        hbox.set_margin_end(4)
        hbox.set_margin_top(4)
        hbox.set_margin_bottom(4)

        self.checkbox = Gtk.CheckButton()
        self.checkbox.set_active(self.task.get("completed", False))
        self.checkbox.connect("toggled", self._on_toggled)
        hbox.pack_start(self.checkbox, False, False, 0)

        self.label = Gtk.Label()
        self.label.set_xalign(0)
        self.label.set_hexpand(True)
        self.label.set_ellipsize(Pango.EllipsizeMode.END)
        self._update_label()
        hbox.pack_start(self.label, True, True, 0)

        self.delete_btn = Gtk.Button()
        self.delete_btn.set_relief(Gtk.ReliefStyle.NONE)
        self.delete_btn.get_style_context().add_class("delete-btn")
        icon = Gtk.Image.new_from_icon_name("edit-delete-symbolic", Gtk.IconSize.SMALL_TOOLBAR)
        self.delete_btn.add(icon)
        self.delete_btn.connect("clicked", self._on_delete_clicked)
        hbox.pack_end(self.delete_btn, False, False, 0)

        self.add(hbox)
        self.show_all()

    def _update_label(self):
        text = self.task.get("text", "")
        due_date = self.task.get("due_date")
        if self.show_due and due_date:
            text = f"{due_date[5:]}  {text}"
        if self.task.get("completed", False):
            self.label.set_markup(f"<s>{GLib.markup_escape_text(text)}</s>")
            self.get_style_context().add_class("completed")
        else:
            self.label.set_text(text)
            self.get_style_context().remove_class("completed")

    def _on_toggled(self, checkbox):
        self.task["completed"] = checkbox.get_active()
        self._update_label()
        if self.on_toggle:
            self.on_toggle(self.task["id"], checkbox.get_active())

    def _on_delete_clicked(self, button):
        if self.on_delete:
            self.on_delete(self.task["id"])

    def set_completed(self, completed):
        self.task["completed"] = completed
        self.checkbox.set_active(completed)
        self._update_label()

    def get_task_id(self):
        return self.task["id"]
