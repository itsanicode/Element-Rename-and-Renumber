# -*- coding: utf-8 -*-
"""Pick equipment in order, preview, then edit custom instance Identity Mark."""
from __future__ import unicode_literals

import os

from pyrevit import DB, UI, forms, revit
from Autodesk.Revit.Exceptions import OperationCanceledException
from Autodesk.Revit.UI.Selection import ObjectType
from System import Array, String
from System.Collections.Generic import List
from System.Windows import SystemParameters
from System.Windows.Media import Brushes

from quickmarks_core import Picks, apply_changes, get_mark


class Preview(forms.WPFWindow):
    def __init__(self, picks):
        path = os.path.join(os.path.dirname(__file__), "Preview.xaml")
        forms.WPFWindow.__init__(self, path, handle_esc=False)
        self.picks = picks
        self.changes = None
        count = len(picks.items)
        self.pick_count.Text = ("1 element selected" if count == 1 else
                                "{0} elements in pick order".format(count))
        self.preview_scroll.MaxHeight = max(76, min(266, SystemParameters.WorkArea.Height - 345))
        self.normal_brush = self.status_text.Foreground
        self.prefix_box.TextChanged += self.refresh
        self.start_box.TextChanged += self.refresh
        self.apply_button.Click += self.accept
        self.ContentRendered += self.focus_prefix
        self.refresh()

    def focus_prefix(self, sender, event):
        self.prefix_box.Focus()
        self.prefix_box.SelectAll()

    def refresh(self, sender=None, event=None):
        self.apply_button.IsEnabled = False
        self.changes = None
        self.preview_rows.Items.Clear()
        try:
            rows = self.picks.plan(self.prefix_box.Text, self.start_box.Text.strip())
        except ValueError:
            self.status_text.Foreground = Brushes.Firebrick
            self.status_text.Text = "Start at must contain digits only."
            rows = [item + ("—",) for item in self.picks.items]
        else:
            self.changes = rows
            count = sum(1 for row in rows if row[2] != row[3])
            self.status_text.Foreground = self.normal_brush
            if count:
                self.status_text.Text = ("1 mark will change" if count == 1 else
                                         "{0} marks will change".format(count))
                self.apply_button.IsEnabled = True
            else:
                self.status_text.Text = "The marks already match."
        for index, (eid, param, old, new) in enumerate(rows, 1):
            self.preview_rows.Items.Add(Array[String]([
                "{0}".format(index), "{0}".format(eid), old or "—", new]))

    def accept(self, sender, event):
        if self.changes and self.apply_button.IsEnabled:
            self.DialogResult = True


def collect_picks(uidoc, doc):
    picks = Picks()
    selection = uidoc.Selection
    highlight = List[DB.ElementId]()
    prompt = "Click equipment in order. Press Esc to preview your picks."
    with forms.WarningBar(title=prompt):
        note = ""
        while True:
            try:
                ref = selection.PickObject(
                    ObjectType.Element,
                    "{0}Pick #{1}   |   Esc to preview".format(note, len(picks.items) + 1))
            except OperationCanceledException:
                break
            element = doc.GetElement(ref.ElementId)
            if (element is None or isinstance(element, (DB.ElementType, DB.IndependentTag,
                                                        DB.RevitLinkInstance))):
                UI.TaskDialog.Show("Quick Marks", "Pick equipment in this model, not a tag or link.")
                continue
            eid = element.Id.Value
            try:
                param = get_mark(element, DB.StorageType.String, DB.ElementId.InvalidElementId)
            except ValueError as exc:
                UI.TaskDialog.Show("Quick Marks", "Element {0} was skipped.\n\n{1}".format(eid, exc))
                continue
            if not picks.add(eid, param):
                note = "Already picked.   |   "
                continue
            note = ""
            highlight.Add(element.Id)
            selection.SetElementIds(highlight)
    return picks


def run():
    doc = revit.doc
    uidoc = revit.uidoc
    if doc is None or doc.IsFamilyDocument or doc.IsReadOnly:
        UI.TaskDialog.Show("Quick Marks", "Open an editable Revit project first.")
        return
    previous = uidoc.Selection.GetElementIds()
    try:
        picks = collect_picks(uidoc, doc)
        if not picks.items:
            return
        dialog = Preview(picks)
        if not dialog.ShowDialog():
            return
        tx = DB.Transaction(doc, "Renumber Identity Mark")
        try:
            apply_changes(tx, DB.TransactionStatus, dialog.changes, doc.Regenerate)
        finally:
            tx.Dispose()
    except OperationCanceledException:
        return
    except Exception as exc:
        UI.TaskDialog.Show("Quick Marks", "Could not complete the mark update.\n\n{0}".format(exc))
    finally:
        uidoc.Selection.SetElementIds(previous)


if __name__ == "__main__":
    run()
