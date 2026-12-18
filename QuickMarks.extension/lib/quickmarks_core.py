# -*- coding: utf-8 -*-
"""Mark calculation, independent of the Revit UI and database."""
from __future__ import unicode_literals


def sequence(prefix, start, count):
    """Use the literal prefix, including any separator the user entered."""
    if not start or any(c not in "0123456789" for c in start):
        raise ValueError("Enter a whole number for the first mark.")
    number = int(start)
    width = len(start) if start.startswith("0") else 1
    return [prefix + str(number + i).zfill(width) for i in range(count)]


def apply_changes(transaction, status, changes, regenerate):
    """Set a batch of Revit string parameters in one Undo step.

    Each change is (element ID, parameter, old text, new text).
    A failed Set, mismatched read-back or stale value aborts the batch.
    """
    edits = [change for change in changes if change[2] != change[3]]
    if not edits:
        return 0
    if transaction.Start() != status.Started:
        raise RuntimeError("Revit could not start the edit.")
    try:
        for eid, param, before, after in edits:
            if param.IsReadOnly or (param.AsString() or "") != before:
                raise ValueError("Element {0} changed or is read-only. "
                                 "Review your selection and retry.".format(eid))
            if not param.Set(after):
                raise ValueError("Revit rejected the mark for element {0}.".format(eid))
        regenerate()
        for eid, param, before, after in changes:
            if (param.AsString() or "") != after:
                raise ValueError("The mark on element {0} did not match "
                                 "the requested value.".format(eid))
        result = transaction.Commit()
    except Exception:
        if transaction.GetStatus() == status.Started:
            transaction.RollBack()
        raise
    if result != status.Committed:
        raise RuntimeError("Revit did not confirm the edit. Check its failure dialog.")
    return len(edits)


FIELD = "Identity Mark"


def get_mark(element, string_storage, invalid_id):
    """Resolve only the custom instance parameter, without a type lookup."""
    matches = [p for p in element.GetParameters(FIELD)
               if p.Definition.Name == FIELD and p.Id.Value > 0]
    if not matches:
        raise ValueError("This element has no custom instance parameter "
                         "named 'Identity Mark'. Pick the equipment itself. "
                         "Check the parameter name and its instance binding.")
    if len(matches) != 1:
        raise ValueError("More than one instance parameter is named 'Identity Mark'. "
                         "Revit needs a unique parameter name for this command.")
    param = matches[0]
    if param.StorageType != string_storage:
        raise ValueError("'Identity Mark' must be a Text parameter.")
    if param.IsReadOnly:
        raise ValueError("'Identity Mark' is read-only on this element.")
    if element.GroupId != invalid_id and not getattr(param.Definition,
                                                       "VariesAcrossGroups", False):
        raise ValueError("This mark is shared across group instances. "
                         "Changing it could affect elements outside your picks.")
    return param


class Picks(object):
    """Preserve the chronological sequence independently of Revit's selection set."""
    def __init__(self):
        self.seen = set()
        self.items = []

    def add(self, eid, param):
        if eid in self.seen:
            return False
        self.items.append((eid, param, param.AsString() or ""))
        self.seen.add(eid)
        return True

    def plan(self, prefix, start):
        values = sequence(prefix, start, len(self.items))
        return [item + (value,) for item, value in zip(self.items, values)]
