[33mcommit 078f10f3c3a0b061adf9e3a74964bb0a4629c77f[m[33m ([m[1;36mHEAD[m[33m -> [m[1;32mfix/app-env-required[m[33m)[m
Author: Serhii <37637476+LyahovchukSergiy@users.noreply.github.com>
Date:   Wed Sep 9 18:52:21 2026 +0300

    fix(config): APP_ENV без значення за замовчуванням
    
    Сервіс піднімався у продакшні з APP_ENV=local, бо змінну забули задати, і
    пів дня писав тестові дані як робочі. Значення за замовчуванням прибране:
    без APP_ENV сервіс не стартує і каже, чого йому бракує.

 src/app/__init__.py |  2 [32m+[m[31m-[m
 src/app/config.py   | 20 [32m+++++++++++++++++++[m[31m-[m
 src/app/main.py     |  2 [32m+[m[31m-[m
 3 files changed, 21 insertions(+), 3 deletions(-)
