#!/usr/bin/env python3
"""Local mirror of the Tavern Tab realm logic (taverntab/*.gno).

The build machine has no Gno toolchain, so this script re-implements
the exact same split / balance / settlement rules in Python and runs
the same scenarios as taverntab_test.gno. It proves the arithmetic;
it does not prove the .gno code compiles. Run `gno test ./...` in
taverntab/ once the toolchain is installed.
"""


class Tab:
    def __init__(self, title, owner, owner_name):
        self.title = title
        self.owner = owner
        self.members = [(owner, owner_name)]  # (addr, name), join order
        self.expenses = []  # (payer, amount, note, [(addr, share)])
        self.closed = False

    def join(self, addr, name):
        assert not self.closed, "tab is closed"
        assert addr not in [a for a, _ in self.members], "already a member"
        self.members.append((addr, name))

    def add_expense(self, payer, amount, note):
        assert not self.closed, "tab is closed"
        assert amount > 0
        assert payer in [a for a, _ in self.members], "only members"
        n = len(self.members)
        base, remainder = divmod(amount, n)
        shares = [
            (addr, base + (1 if i < remainder else 0))
            for i, (addr, _) in enumerate(self.members)
        ]
        assert sum(s for _, s in shares) == amount, "shares must sum exactly"
        self.expenses.append((payer, amount, note, shares))

    def balance(self, who):
        bal = 0
        for payer, amount, _, shares in self.expenses:
            if payer == who:
                bal += amount
            for addr, share in shares:
                if addr == who:
                    bal -= share
        return bal

    def settlements(self):
        debtors = [[a, -self.balance(a)] for a, _ in self.members if self.balance(a) < 0]
        creditors = [[a, self.balance(a)] for a, _ in self.members if self.balance(a) > 0]
        out, i, j = [], 0, 0
        while i < len(debtors) and j < len(creditors):
            pay = min(debtors[i][1], creditors[j][1])
            out.append((debtors[i][0], creditors[j][0], pay))
            debtors[i][1] -= pay
            creditors[j][1] -= pay
            if debtors[i][1] == 0:
                i += 1
            if creditors[j][1] == 0:
                j += 1
        return out

    def render(self):
        names = dict(self.members)
        lines = [f"## {self.title} ({'closed' if self.closed else 'open'})", "", "Members:"]
        for addr, name in self.members:
            lines.append(f"- {name} balance {self.balance(addr)}")
        lines += ["", "Expenses:"]
        for payer, amount, note, _ in self.expenses:
            lines.append(f"- {amount} paid by {names[payer]} — {note}")
        lines += ["", "Settlement plan:"]
        plan = self.settlements()
        if not plan:
            lines.append("All settled.")
        for frm, to, amount in plan:
            lines.append(f"- {names[frm]} pays {names[to]} {amount}")
        return "\n".join(lines)


def main():
    # Scenario 1: same numbers as TestSplitAndSettle.
    tab = Tab("Tavern night", "alice", "Alice")
    tab.join("bob", "Bob")
    tab.join("carol", "Carol")
    tab.add_expense("alice", 90, "dinner")
    tab.add_expense("bob", 30, "drinks")
    assert tab.balance("alice") == 50, tab.balance("alice")
    assert tab.balance("bob") == -10, tab.balance("bob")
    assert tab.balance("carol") == -40, tab.balance("carol")
    assert tab.settlements() == [("bob", "alice", 10), ("carol", "alice", 40)]
    print(tab.render())
    print()

    # Scenario 2: remainder 100 / 3 = 34/33/33 (TestRemainderIsExact).
    tab2 = Tab("Remainder", "alice", "Alice")
    tab2.join("bob", "Bob")
    tab2.join("carol", "Carol")
    tab2.add_expense("alice", 100, "feast")
    assert tab2.balance("alice") == 66
    assert tab2.balance("bob") == -33
    assert tab2.balance("carol") == -33
    print(tab2.render())
    print()

    # Scenario 3: late joiner owes nothing for earlier expenses.
    tab3 = Tab("Late joiner", "alice", "Alice")
    tab3.join("bob", "Bob")
    tab3.add_expense("alice", 50, "before carol arrived")
    tab3.join("carol", "Carol")
    assert tab3.balance("carol") == 0
    assert tab3.balance("bob") == -25
    print(tab3.render())
    print()
    print("All simulation checks passed.")


if __name__ == "__main__":
    main()
