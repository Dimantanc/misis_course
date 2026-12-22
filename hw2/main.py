# === ВАРИАНТ ===
# ДЗ2 · вариант для: Dimantanc
# Журнал трат из общего чата — как есть. Каждая трата делится поровну# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Дима: продукты на рынке 3490 руб, на Михаила, полю, Петра, Наташу
Дмитрий — 2368.66р, канатная дорога, все кроме Димы
Пётр заплатил 9 120р за прокат лодки, на всех
Дима — 1183₽, музей, все кроме Дмитрия, Пети, Наташи
Поля — 1 229р, аквапарк, все кроме петра, Поли
Дима: завтрак 3 598 р, на Полину и мишу
Дима — 2 368.66 руб, канатная дорога, все кроме Дмитрия
Михаил: фрукты 3404 ₽, на Михаила, Диму, Наташу, полю, Петю
поля заплатила 7 690 р за жильё, на всех
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "дмитрий": "Дмитрий", "дима": "Дмитрий", "дмитрия": "Дмитрий",
    "диму": "Дмитрий", "димы": "Дмитрий", "dima": "Дмитрий",
    "михаил": "Михаил", "миша": "Михаил", "михаила": "Михаил",
    "мишу": "Михаил", "миши": "Михаил", "misha": "Михаил",
    "наталья": "Наталья", "наташа": "Наталья", "наталью": "Наталья",
    "наташу": "Наталья", "натальи": "Наталья", "наташи": "Наталья",
    "natasha": "Наталья",
    "полина": "Полина", "поля": "Полина", "полину": "Полина",
    "полю": "Полина", "полины": "Полина", "поли": "Полина", "polya": "Полина",
    "пётр": "Пётр", "петр": "Пётр", "петя": "Пётр", "петра": "Пётр",
    "петю": "Пётр", "пети": "Пётр", "petya": "Пётр",
}
# === КОНЕЦ ВАРИАНТА ===

import re
from decimal import Decimal

def normalize_name(name):
    return ALIASES[name.strip().lower()]

def money_to_kopecks(amount):
    amount = "".join(amount.split())
    amount = amount.replace(",", ".")
    return int(Decimal(amount) * 100)

def get_participants(text):
    text = text.strip().lower()
    everyone = set(ALIASES.values())

    if text in ("все", "на всех", "всех"):
        return everyone

    if text.startswith("все кроме "):
        names = text.replace("все кроме ", "", 1)
        excluded = re.split(r",\s*|\s+и\s+", names)
        return everyone - {normalize_name(n) for n in excluded}

    names = text.removeprefix("на ")
    return {
        normalize_name(n)
        for n in re.split(r",\s*|\s+и\s+", names)
    }
    
def parse_line(line):
    amount_pattern = r"\d+(?:\s\d{3})*(?:[.,]\d{1,2})?"
    currency = r"(?:руб\.?|р\.?|₽)?"
    
    match = re.fullmatch(
        rf"(\w+):\s*(.*?)\s+({amount_pattern})\s*{currency},\s*(.+)",
        line,
        re.IGNORECASE
    )

    if match:
        payer, item, amount, participants = match.groups()
    else:
        match = re.fullmatch(
            rf"(\w+)\s*[—–-]\s*({amount_pattern})\s*{currency},\s*(.*?),\s*(.+)",
            line,
            re.IGNORECASE
        )

        if not match:
            match = re.fullmatch(
                rf"(\w+)\s+заплатил[а]?\s+({amount_pattern})\s*{currency}\s+за\s+(.*?),\s*(.+)",
                line,
                re.IGNORECASE
            )

        if not match:
            raise ValueError(f"Не удалось разобрать: {line}")

        payer, amount, item, participants = match.groups()

    return (
        normalize_name(payer),
        item.strip().lower(),
        money_to_kopecks(amount),
        tuple(sorted(get_participants(participants)))
    )
    
def get_expenses():
    expenses = []
    duplicates = []
    seen = set()

    for line in LOG.strip().splitlines():
        if not line.strip():
            continue

        expense = parse_line(line.strip())

        if expense in seen:
            duplicates.append(expense)
        else:
            seen.add(expense)
            expenses.append(expense)

    return expenses, duplicates

def calculate_balances(expenses):
    people = sorted(set(ALIASES.values()))

    paid = {person: 0 for person in people}
    owed = {person: 0 for person in people}
    counts = {person: 0 for person in people}

    for payer, item, amount, participants in expenses:
        paid[payer] += amount
        share, remainder = divmod(amount, len(participants))

        for i, person in enumerate(participants):
            owed[person] += share + (1 if i < remainder else 0)
            counts[person] += 1

    balances = {
        person: paid[person] - owed[person]
        for person in people
    }

    return paid, owed, counts, balances

def calculate_transfers(balances):
    remaining = balances.copy()
    transfers = []

    debtors = [p for p in remaining if remaining[p] < 0]
    creditors = [p for p in remaining if remaining[p] > 0]

    for debtor in debtors:
        for creditor in creditors:
            amount = min(-remaining[debtor], remaining[creditor])

            if amount > 0:
                transfers.append((debtor, creditor, amount))
                remaining[debtor] += amount
                remaining[creditor] -= amount

    return transfers
expenses, duplicates = get_expenses()
paid, owed, counts, balances = calculate_balances(expenses)

print("Уникальных расходов:", len(expenses))
print("Дубликатов:", len(duplicates))

print("\nБалансы участников:")

for person, balance in balances.items():
    print(f"{person}: {balance / 100:+.2f} руб.")

print("\nНе оплачивали покупки:")

for person in paid:
    if paid[person] == 0:
        print(person)

print("\nУчаствовали во всех расходах:")

for person in counts:
    if counts[person] == len(expenses):
        print(person)

print("\nНеобходимые переводы:")

for sender, receiver, amount in calculate_transfers(balances):
    print(f"{sender} -> {receiver}: {amount / 100:.2f} руб.")