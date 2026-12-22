# === ВАРИАНТ ===
# ДЗ1 · вариант для: Dimantanc
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 4
LEAP_B = 28
LEAP_C = 84

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("Литень", 35, 35),
    ("Шарикест", 35, 35),
    ("Жатень", 25, 27),
    ("Зувепир", 38, 38),
    ("Великоталосатень", 29, 30),
    (" Тудогай", 37, 37),
    ("Вигонист", 30, 30),
    ("НИЛОРЬ", 35, 35),
    ("вонара", 20, 20),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Кушеник", "Ресанка", "Реготень", "Казунка", "Гишула", "Ромотень",
    "Вижоник", "Петень",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 4

# Проверьте себя:
#   год 84 — високосный, в нём 287 дней;
#   год 1652 — не високосный, в нём 284 дня;
#   1-е число месяца №5 в 2035 году — Гишула.
# === КОНЕЦ ВАРИАНТА ===

def is_leap(year):
    return year % LEAP_A ==0 and (
        year % LEAP_B != 0 or year % LEAP_C == 0
    )
    
def year_days(year):
    index =2 if is_leap(year) else 1
    total =0
    
    for month in MONTHS:
        total += month[index]
        
    return total

def first_day(year, month):
    total =0
    
    for y in range(year):
        total+=year_days(y)
        
    index = 2 if is_leap(year) else 1
    
    for m in MONTHS[:month -1]:
        total += m[index]
        
    return (FIRST_WEEKDAY + total) % len(WEEKDAYS)

def print_calendar(year, month):
    if not 1<=month <=len(MONTHS):
        print("Такого месяца нет")
        return
    
    name, normal, leap =MONTHS[month -1]
    days = leap if is_leap(year) else normal
    
    print(f"\n{name.strip().capitalize()} {year}")
    print(" ".join(day[:3] for day in WEEKDAYS))
    
    start = first_day(year, month)
    print(" " * (4 * start), end="")
    
    for day in range(1, days+1):
        print(f"{day:3}", end=" ")
        
        if(start+day) %len(WEEKDAYS) ==0:
            print()
            
    print()
year = int(input("Введите год: "))
if year < 0:
    print("Год не может быть отрицательным")
    raise SystemExit

if is_leap(year):
    print("Год високосный")
else:
    print("Год не високосный")

print("Количество дней в году:", year_days(year))

month = int(input("Введите номер месяца: "))
print_calendar(year, month)
