# Onboarding

## Звіт, який написав я

Проєкт: https://github.com/bohdanhry/engineering-culture-2026-hrytsaiuk
Звіт: https://github.com/bohdanhry/engineering-culture-2026-hrytsaiuk/issues/45
Час проходу: 9 хвилин.

## Зауваження про мій README

Звіт: https://github.com/DSEngneer/EC-2026-KH-41-Kuderchuk/issues/41

1. `echo "APP_ENV=local" >> .env` на чистому клоні ламав `.env`: у кінці
   `.env.example` не було переводу рядка, і вийшло `INTERNAL_API_KEY=APP_ENV=local`.
   Додав перевід рядка в `.env.example`, а в README замінив `echo` на
   `sed -i 's/^APP_ENV=.*/APP_ENV=local/' .env`, що не залежить від кінця файла.
2. У рядку про документацію латинська `P` у слові «Робоча». Виправив.
3. У «Призначенні» названі чотири дії, а приклад був лише для створення. Додав
   у «Запуск» приклади списку, одного запису і зміни статусу через `PATCH`.