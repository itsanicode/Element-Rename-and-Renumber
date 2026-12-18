"""Exercise the real command flow with local stand-ins for the Windows APIs."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from test_batch import Transaction, FakeParam
from quickmarks_core import get_mark
from types import SimpleNamespace as Obj

ROOT = Path(__file__).resolve().parents[1] / "QuickMarks.extension"
SCRIPT = next(ROOT.rglob('script.py'))


class Cancel(Exception):
    pass


class Element:
    def __init__(self, eid, value=None):
        self.Id = Obj(Value=eid)
        self.GroupId = -1
        self.mark = self.parameter('Identity Mark', 444, value)
        self.builtin = self.parameter('Mark', -55, 'never touch')
        self.params = [self.mark, self.builtin]

    def parameter(self, name, pid, text):
        param = FakeParam(text)
        param.Definition = Obj(Name=name)
        param.StorageType = "String"
        param.Id = Obj(Value=pid)
        return param

    def GetParameters(self, name):
        return [p for p in self.params if p.Definition.Name == name]


class ParameterTests(unittest.TestCase):
    def setUp(self):
        self.e = Element(1)

    def test_custom(self):
        self.assertIs(get_mark(self.e, 'String', -1), self.e.mark)

    def test_builtin_only(self):
        self.e.params = [self.e.builtin]
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)

    def test_negative_parameter_id(self):
        self.e.mark.Id.Value = -42
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)

    def test_duplicate_names(self):
        self.e.params.append(self.e.parameter('Identity Mark', 777, None))
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)

    def test_read_only(self):
        self.e.mark.IsReadOnly = True
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)

    def test_number(self):
        self.e.mark.StorageType = 'Double'
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)

    def test_group(self):
        self.e.GroupId = 7
        self.assertRaises(ValueError, get_mark, self.e, 'String', -1)
        self.e.mark.Definition.VariesAcrossGroups = True
        self.assertIs(get_mark(self.e, 'String', -1), self.e.mark)


class Event:
    def __iadd__(self, handler):
        self.handler = handler
        return self

class Items(list):
    Add = list.append
    Clear = list.clear

class Selection:
    def __init__(self, ids):
        self.ids = iter(ids)
        self.highlight = ['original']

    def GetElementIds(self):
        return self.highlight

    def SetElementIds(self, ids):
        self.highlight = list(ids)

    def PickObject(self, kind, prompt):
        eid = next(self.ids, None)
        if eid is None:
            raise Cancel
        return Obj(ElementId=eid)

class Bar:
    def __init__(self, title):
        pass
    def __enter__(self):
        pass
    def __exit__(self, *args):
        pass


class MockWindow:
    def __init__(self, path, handle_esc):
        self.DialogResult = None
        self.ContentRendered = Event()
        for el in ET.parse(path).iter():
            name = el.get('{http://schemas.microsoft.com/winfx/2006/xaml}Name')
            if name:
                setattr(self, name, Obj(Text=el.get('Text'), Items=Items(), Foreground=None,
                                        Click=Event(), TextChanged=Event()))

class TestCommand(unittest.TestCase):
    def setUp(self):
        self.ids = [20000000001, 70, 99, 3, 88, 1]
        self.elements = {i: Element(i, 'previous' if i == 99 else None) for i in self.ids}
        self.messages = []
        self.dialogs = []
        self.transactions = []

    def execute(self, ids, accept=True, prefix=None, start=None):
        selection = Selection(ids)
        def dialog(w):
            self.dialogs.append(w)
            if prefix is not None:
                w.prefix_box.Text = prefix
                w.prefix_box.TextChanged.handler(None, None)
            if start is not None:
                w.start_box.Text = start
                w.start_box.TextChanged.handler(None, None)
            if accept:
                w.apply_button.Click.handler(None, None)
            return w.DialogResult
        MockWindow.ShowDialog = dialog
        doc = Obj(IsFamilyDocument=False, IsReadOnly=False, GetElement=self.elements.get,
                  Regenerate=lambda: None)
        def transaction(doc, title):
            tx = Transaction([e.mark for e in self.elements.values()])
            tx.Dispose = lambda: None
            self.transactions.append(tx)
            return tx
        db = Obj(Transaction=transaction, TransactionStatus=Transaction,
                 ElementId=Obj(InvalidElementId=-1), ElementType=str, IndependentTag=float,
                 RevitLinkInstance=int, StorageType=Obj(String='String'))
        mods = {
            'pyrevit': Obj(DB=db, UI=Obj(TaskDialog=Obj(Show=lambda name, msg: self.messages.append(msg))),
                           forms=Obj(WPFWindow=MockWindow, WarningBar=Bar),
                           revit=Obj(doc=doc, uidoc=Obj(Selection=selection))),
            'Autodesk.Revit.Exceptions': Obj(OperationCanceledException=Cancel),
            'Autodesk.Revit.UI.Selection': Obj(ObjectType=Obj(Element=1)),
            'System': Obj(Array={str:list}, String=str),
            'System.Collections.Generic': Obj(List=ObjGeneric()),
            'System.Windows': Obj(SystemParameters=Obj(WorkArea=Obj(Height=700))),
            'System.Windows.Media': Obj(Brushes=Obj(Firebrick='red'))}
        with patch.dict(sys.modules, mods):
            spec = importlib.util.spec_from_file_location('button', SCRIPT)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.run()
        self.assertEqual(selection.highlight, ['original'])
        self.assertTrue(all(e.builtin.value == 'never touch' for e in self.elements.values()))

    def test_six_in_order_and_repeat_click(self):
        self.execute(self.ids[:2] + self.ids[1:])
        self.assertEqual(self.messages, [])
        self.assertEqual(len(self.transactions), 1)
        self.assertEqual(self.transactions[0].state, 'done')
        self.assertEqual([self.elements[i].mark.value for i in self.ids],
                         ['UH-TI-' + str(i) for i in range(1, 7)])
        self.assertEqual(self.dialogs[0].preview_rows.Items[2], ['3', '99', 'previous', 'UH-TI-3'])

    def test_cancel_after_preview(self):
        self.execute(self.ids, accept=False)
        self.assertEqual(self.messages, [])
        self.assertEqual(self.transactions, [])
        self.assertEqual(self.elements[99].mark.value, 'previous')

    def test_esc_empty(self):
        self.execute([])
        self.assertEqual(self.messages + self.dialogs + self.transactions, [])

    def test_invalid_number(self):
        self.execute(self.ids, start='1.2')
        self.assertEqual(self.messages + self.transactions, [])
        self.assertFalse(self.dialogs[0].apply_button.IsEnabled)

    def test_edit_prefix_and_start(self):
        self.execute(self.ids, prefix='TP-', start='008')
        self.assertEqual(self.messages, [])
        self.assertEqual(self.elements[99].mark.value, 'TP-010')
        self.assertEqual(self.elements[20000000001].mark.value, 'TP-008')

    def test_skip_wrong_field(self):
        self.elements[70].params = []
        self.execute(self.ids)
        self.assertEqual(len(self.messages), 1)
        self.assertIn('70', self.messages[0])
        self.assertEqual(self.elements[99].mark.value, 'UH-TI-2')
        self.assertIsNone(self.elements[70].mark.value)

    def test_failed_edit(self):
        self.elements[88].mark.reject = True
        self.execute(self.ids)
        self.assertIn('88', self.messages[0])
        self.assertEqual(self.transactions[0].state, 'aborted')
        self.assertEqual(self.elements[99].mark.value, 'previous')
        self.assertIsNone(self.elements[70].mark.value)

class ObjGeneric:
    def __getitem__(self, key):
        return Items
