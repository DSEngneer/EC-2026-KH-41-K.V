# Журнал рев'ю

## ЛР3

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
   items[offset:limit] працює некоректно при offset > 0 — другий індекс у Python означає верхню межу, а не кількість елементів (offset + limit). При offset=10, limit=20 повернеться лише 10 записів, а при offset=30, limit=20 — порожній список. До того ж storage.list_all() викликається двічі замість len(items), а від'ємні limit або offset не обмежені. Перевірки total >= 0 та len(...) <= 100 занадто слабкі й проходять навіть за невірної логіки.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  У PATCH /items/{item_id} відсутній запис створюється з 200 OK замість 404 Not Found. Це порушує семантику PATCH і маскує звернення до неіснуючого item_id.Прямий запис у приватне поле storage._items[item_id] = updated обходить інкапсуляцію сховища і замість оновлення перезатирає запис, втрачаючи початковий created_at і поля, яких немає в ItemCreate. Проблема уніфікації мови повідомлень в одному місці англійська, а в інших — українська.