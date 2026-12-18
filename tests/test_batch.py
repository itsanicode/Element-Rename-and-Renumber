import unittest
from quickmarks_core import apply_changes, sequence


class FakeParam:
    def __init__(self, value, reject=False):
        self.value = value
        self.IsReadOnly = False
        self.reject = reject

    def AsString(self):
        return self.value

    def Set(self, value):
        if self.reject:
            return False
        self.value = value
        return True


class Transaction:
    Started = 'editing'
    Committed = 'done'

    def __init__(self, elements):
        self.elements = elements
        self.state = None

    def Start(self):
        self.old = [item.value for item in self.elements]
        self.state = self.Started
        return self.state

    def GetStatus(self):
        return self.state

    def RollBack(self):
        for item, text in zip(self.elements, self.old):
            item.value = text
        self.state = 'aborted'

    def Commit(self):
        self.state = self.Committed
        return self.state


class TestAtomicEdit(unittest.TestCase):
    def setUp(self):
        self.heaters = [FakeParam(None) for _ in range(6)]
        self.tx = Transaction(self.heaters)
        self.new = sequence('UH-TI-', '1', 6)
        self.edits = [(i, p, '', self.new[i]) for i, p in enumerate(self.heaters)]

    def apply(self, regen=lambda: None):
        return apply_changes(self.tx, Transaction, self.edits, regen)

    def test_heaters(self):
        self.assertEqual(self.apply(), 6)
        self.assertEqual([e.value for e in self.heaters], self.new)
        self.assertEqual(self.tx.state, 'done')

    def test_readonly(self):
        self.heaters[3].IsReadOnly = True
        self.assertRaises(ValueError, self.apply)
        self.assertTrue(all(p.value is None for p in self.heaters))

    def test_reject_last(self):
        self.heaters[-1].reject = True
        self.assertRaises(ValueError, self.apply)
        self.assertEqual(self.tx.state, 'aborted')
        self.assertTrue(all(p.value is None for p in self.heaters))

    def test_regen(self):
        def disrupt():
            self.heaters[0].value = 'unexpected'
        self.assertRaises(ValueError, self.apply, disrupt)
        self.assertEqual(self.tx.state, 'aborted')

    def test_stale(self):
        self.heaters[-1].value = 'changed'
        self.assertRaises(ValueError, self.apply)
        self.assertEqual(self.heaters[-1].value, 'changed')
        self.assertEqual(self.tx.state, 'aborted')

    def test_unchanged(self):
        self.edits = [(1, FakeParam('a'), 'a', 'a')]
        self.assertEqual(self.apply(), 0)
        self.assertIsNone(self.tx.state)
