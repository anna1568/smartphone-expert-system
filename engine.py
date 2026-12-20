"""Прямой вывод и объяснение результатов."""
from knowledge import PHONES, GOALS, RULES


# На входе получаем бюджет в виде строки, выбранную ОС, минимум памяти и задачи.
# Возвращаем два списка — подходящие модели и причины исключения остальных.
def recommend(budget, system, memory, answers, details=None):
    if not answers or not answers <= GOALS.keys():
        raise ValueError("Отметьте хотя бы одну задачу.")
    if not budget.isdecimal() or len(budget) > 9 or int(budget) == 0:
        raise ValueError("Укажите положительный бюджет до 9 цифр.")

    # Сначала переводим ответы в названия профилей. Например, «Играть» даёт профиль «Игры».
    # Номера R01–R08 понадобятся для подробного объяснения.
    profiles = set()
    steps = []
    for i, (answer, profile) in enumerate(GOALS.items(), 1):
        if answer in answers:
            profiles.add(profile)
            steps.append(f"R{i:02}  {answer} → {profile}")

    results = []
    rejected = []
    for name, price, os, gb, tags in PHONES:
        # Бюджет, ОС и память обязательны. Собираем все нарушения, чтобы показать их вместе.
        reasons = []
        if price > int(budget):
            reasons.append(f"дороже на {price - int(budget)} руб.")
        if system != "Любая" and system != os:
            reasons.append(f"ОС {os}")
        if gb < memory:
            reasons.append(f"только {gb} ГБ")
        # Если хотя бы одно условие нарушено, сразу переходим к следующему телефону.
        if reasons:
            rejected.append(name + " — " + ", ".join(reasons))
            continue

        # Для модели на 512 ГБ выполняются оба условия по памяти — от 256 и от 512 ГБ.
        facts = set(tags.split())
        for size in (256, 512):
            if gb >= size:
                facts.add(f"{size}ГБ")

        score = 0
        # У каждого телефона свой расчёт. Копируем только общие для всех ответы.
        log = steps.copy()
        missed = []
        # Для краткого ответа запоминаем, за что и сколько баллов получила модель.
        matches = {key: {} for key in RULES if key in profiles}
        number = len(GOALS)
        for profile, rules in RULES.items():
            for tag, points in rules:
                # Считаем даже пропущенные правила. Тогда у каждого правила всегда один номер.
                number += 1
                if profile not in profiles:
                    continue
                # Задача выбрана. Если у телефона есть нужная характеристика, добавляем её вес.
                if tag in facts:
                    score += points
                    matches[profile][tag] = points
                    log.append(f"R{number:02}  {profile} + {tag} → +{points}")
                else:
                    missed.append(f"{profile} / {tag}")

        # Интерфейс передаёт словарь для пояснений. В тестах можно обойтись без него.
        if details is not None:
            details[name] = matches
        # За одну задачу можно получить до 11 баллов, за две — до 22.
        total = 11 * len(profiles)
        log.append(f"Итого {score} из {total}. При равенстве важна цена.")
        if missed:
            log.append("Не учтены в баллах — " + ", ".join(missed))
        results.append((score, price, name, os, gb, "\n".join(log)))

    # Сначала идут модели с большей оценкой. При равенстве выигрывает более дешёвая.
    # Если совпала и цена, располагаем модели по алфавиту.
    results.sort(key=lambda row: (-row[0], row[1], row[2]))
    return results, rejected
