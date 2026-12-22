"""Waybar month popup for niri."""

import calendar
from datetime import date

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, Gtk, GtkLayerShell as Layer

CSS = b"""
window { background: transparent; }
* { font: 14px "JetBrainsMono NF"; color: #f2eef5; }
#panel {
    background: #18151e;
    border: 1px solid #4d445d;
    border-radius: 18px;
    padding: 16px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.28);
}
#title { font-size: 17px; font-weight: bold; }
button {
    background: #2b2536;
    border: none;
    border-radius: 10px;
    box-shadow: none;
    text-shadow: none;
    padding: 0;
    min-width: 32px;
    min-height: 32px;
}
button:hover { background: #4d405f; }
#weekdays { border-bottom: 1px solid #3d3649; padding-bottom: 6px; }
#weekdays label { color: #aca2bb; font-size: 12px; }
#days label { min-width: 40px; min-height: 36px; }
#days .weekend, #weekdays .weekend { color: #c4a8f4; }
#days .outside { color: #776e85; }
#days .today { background: #c7aaef; color: #18151e; border-radius: 12px; font-weight: bold; }
"""


class MonthView(Gtk.Window):
    def __init__(self):
        super().__init__()
        self.set_visual(self.get_screen().get_rgba_visual())
        Layer.init_for_window(self)
        Layer.set_namespace(self, "waybar-calendar")
        Layer.set_layer(self, Layer.Layer.OVERLAY)
        Layer.set_exclusive_zone(self, -1)
        Layer.set_keyboard_mode(self, Layer.KeyboardMode.EXCLUSIVE)
        for edge in (Layer.Edge.TOP, Layer.Edge.BOTTOM, Layer.Edge.LEFT, Layer.Edge.RIGHT):
            Layer.set_anchor(self, edge, True)

        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        backdrop = Gtk.EventBox(visible_window=False)
        backdrop.connect("button-press-event", lambda *_: self.destroy())
        self.add(backdrop)
        card = Gtk.EventBox(visible_window=False, halign=Gtk.Align.END, valign=Gtk.Align.START)
        card.set_margin_top(42)
        card.set_margin_end(12)
        card.connect("button-press-event", lambda *_: True)
        backdrop.add(card)
        panel = Gtk.Box(name="panel", orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add(panel)

        header = Gtk.Box(spacing=6)
        self.title = Gtk.Label(name="title", xalign=0, hexpand=True)
        header.add(self.title)
        for label, delta in (("<", -1), (">", 1)):
            button = Gtk.Button(label=label)
            button.connect("clicked", lambda _, step=delta: self.change_month(step))
            header.add(button)
        panel.add(header)
        weekdays = Gtk.Box(name="weekdays", homogeneous=True)
        for i, name in enumerate(calendar.day_abbr):
            day = Gtk.Label(label=name)
            if i >= 5:
                day.get_style_context().add_class("weekend")
            weekdays.add(day)
        panel.add(weekdays)
        self.grid = Gtk.Grid(name="days", row_spacing=2)
        panel.add(self.grid)
        today = Gtk.Button(label="Today")
        today.connect("clicked", lambda _: self.change_month(0))
        panel.add(today)
        self.connect("key-press-event", self.on_key)
        self.connect("destroy", lambda _: Gtk.main_quit())
        self.change_month(0)

    def change_month(self, step):
        if not step:
            self.month = date.today().replace(day=1)
        else:
            year, index = divmod(self.month.year * 12 + self.month.month - 1 + step, 12)
            self.month = date(year, index + 1, 1)
        self.title.set_text(self.month.strftime("%B %Y"))
        for child in self.grid.get_children():
            child.destroy()
        today = date.today()
        for i, day in enumerate(calendar.Calendar().itermonthdates(self.month.year, self.month.month)):
            cell = Gtk.Label(label=str(day.day))
            if day.month != self.month.month:
                cell.get_style_context().add_class("outside")
            elif day == today:
                cell.get_style_context().add_class("today")
            elif day.weekday() >= 5:
                cell.get_style_context().add_class("weekend")
            self.grid.attach(cell, i % 7, i // 7, 1, 1)
        self.grid.show_all()

    def on_key(self, _, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()
        elif event.keyval in (Gdk.KEY_Left, Gdk.KEY_Right):
            self.change_month(1 if event.keyval == Gdk.KEY_Right else -1)
        else:
            return False
        return True


if __name__ == "__main__":
    window = MonthView()
    window.show_all()
    Gtk.main()
