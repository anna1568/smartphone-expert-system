"""Запуск проверок командой python checks.py без дополнительных пакетов."""
from itertools import product
from knowledge import PHONES, GOALS, RULES, DNS
from engine import recommend

# Проверяем, что у каждой задачи есть правила и нет лишних групп.
assert set(GOALS.values()) == set(RULES)
assert len(GOALS) == len(RULES) == 8
# В каждой группе должно быть пять разных признаков с общей оценкой 11.
for rules in RULES.values():
    assert len(set(tag for tag, _ in rules)) == len(rules) == 5
    assert sum(value for _, value in rules) == 11
    assert all(value > 0 for _, value in rules)

photo = {"Фотографировать"}
# Сверяем список моделей со справочником DNS. У каждого товара должен быть свой код.
assert len(DNS) == len(PHONES) == 16
assert {r[0] for r in PHONES} == set(DNS)
assert {item[0] for item in DNS.values()} == {2025, 2026}
assert len({item[1] for item in DNS.values()}) == 16
# Пробуем неверные суммы и пустой набор задач. Ожидаем ошибку ValueError.
for value, goals in [("0", photo), ("-1", photo), ("abc", photo),
                     ("", photo), ("1000000000", photo), ("35000", set())]:
    try:
        recommend(value, "Любая", 128, goals)
    except ValueError:
        continue
    raise AssertionError(value)

# В каждой строке заданы бюджет, ОС, минимум памяти, номера задач, ожидаемый лидер и баллы.
# Например, [0, 4] означает фотосъёмку и управление одной рукой. None означает пустой список.
cases = [
  (40000,'Любая',128,[0],'Samsung Galaxy A37',8),
  (40000,'Любая',128,[0,4],'Samsung Galaxy A57',13),
  (33298,'Android',256,[0],None,0),
  (33299,'Android',256,[0],'Samsung Galaxy A37',8),
  (120000,'iOS',512,[7],None,0),
  (120000,'iOS',128,[0],'iPhone 17 Pro',11),
  (92000,'iOS',128,[4],'iPhone 17',11),
  (65000,'Android',512,[0],'Xiaomi 15T Pro',11),
  (11000,'Любая',128,[6],'Samsung Galaxy A07',6),
  (10000,'Любая',128,[0],None,0),
  (120000,'Любая',128,[1],'POCO X7 Pro',11),
  (120000,'Любая',128,[5],'POCO X7 Pro',9),
  (120000,'Android',256,[0,2,4],'Samsung Galaxy S25',30)]
for limit, os, gb, indexes, name, points in cases:
    chosen = {list(GOALS)[i] for i in indexes}
    found, _ = recommend(str(limit), os, gb, chosen)
    if name is None:
        assert not found
    else:
        assert (found[0][2], found[0][0]) == (name, points)

used = set()
count = empty = 0
limits = [10000, 10999, 33298, 33299, 40000, 65000, 91999, 102999, 120000]
# Перебираем все сочетания восьми флажков. Без выбранных задач подбор не запускается.
for flags in product([False, True], repeat=8):
    answers = {k for k, flag in zip(GOALS, flags) if flag}
    if not answers:
        continue
    for limit, system, minimum in product(limits, ["Любая", "Android", "iOS"],
                                          [128, 256, 512]):
        rows, rejected = recommend(str(limit), system, minimum, answers)
        count += 1
        empty += not rows
        # Отдельно от программы проверяем, какие модели должны пройти по цене, ОС и памяти.
        expected = {n for n, p, s, g, t in PHONES if p <= limit
                    and (system == "Любая" or s == system)
                    and g >= minimum}
        assert {r[2] for r in rows} == expected
        assert len(rows) + len(rejected) == len(PHONES)
        assert rows == sorted(rows, key=lambda r: (-r[0], r[1], r[2]))
        for score, price, name, os, gb, log in rows:
            # Сверяем расчёт с пояснением. Одно правило не должно срабатывать дважды для одной модели.
            lines = [s for s in log.splitlines() if s.startswith("R")]
            ids = {s[:3] for s in lines}
            assert len(ids) == len(lines)
            used.update(ids)
            # Веса правил однозначные, поэтому число баллов стоит в последнем символе строки.
            assert score == sum(int(s[-1]) for s in lines if "→ +" in s)
            assert 0 <= score <= 11 * len(answers)
# Проверяем, что за все тесты сработало каждое из 48 правил.
assert used == {f"R{i:02}" for i in range(1, 49)}
print("Запросов:", count, "без совпадений:", empty, "правил:", len(used))

