[![CI](https://github.com/DSEngneer/EC-2026-KH-41-Kuderchuk/actions/workflows/ci.yml/badge.svg)](https://github.com/DSEngneer/EC-2026-KH-41-Kuderchuk/actions/workflows/ci.yml)

# Сервіс бронювання аудиторій

## Призначення

Невеликий HTTP-сервіс для бронювання навчальних аудиторій. Через API можна
переглянути список бронювань, створити нове, переглянути одне за
ідентифікатором і частково змінити його. Службовий ендпойнт `/summary` віддає
текстове зведення для скрипта розсилки і закритий ключем. Записи зберігаються
в пам'яті процесу і зникають після перезапуску.

## Вимоги

- Python 3.12 або новіший
- make
- git
- curl або браузер для перевірки запитів
- Docker, лише для запуску з релізу і `make build`

Усе це вже є в GitHub Codespaces цього репозиторію.

## Запуск

```bash
git clone https://github.com/DSEngneer/EC-2026-KH-41-Kuderchuk
cd EC-2026-KH-41-Kuderchuk
cp .env.example .env
sed -i 's/^APP_ENV=.*/APP_ENV=local/' .env
make run
```

Без `APP_ENV` сервіс не стартує, тому рядок у `.env` обов'язковий. Перший
`make run` сам створює `.venv` і ставить залежності. Термінал лишається
зайнятим сервісом, перевірка в іншому вікні:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Інтерактивна документація API: http://127.0.0.1:8000/docs.

Запуск з релізу, без Python, одним образом з GHCR:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/dsengneer/ec-2026-kh-41-kuderchuk:v0.1.1
```

Приклад створення бронювання:

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Аудиторія 1, семінар", "description": "Потрібен проєктор", "status": "new"}'
```
Список бронювань, одне бронювання і зміна статусу:

```bash
curl http://127.0.0.1:8000/items
curl http://127.0.0.1:8000/items/1
curl -X PATCH http://127.0.0.1:8000/items/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

## Конфігурація

Змінні оточення читаються з `.env` (шаблон у `.env.example`, сам `.env` у git
не потрапляє) або з оточення контейнера. Порожнє значення означає «взяти
значення за замовчуванням».

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_ENV` | назва оточення, друкується при старті | немає, обов'язкова: без неї сервіс не стартує |
| `INTERNAL_API_KEY` | ключ для `/summary`, порівнюється із заголовком `X-Internal-Key` | немає: без неї `/summary` віддає 503 |
| `APP_NAME` | назва сервісу в заголовку OpenAPI і в лозі старту | `Starter Service` |
| `APP_HOST` | адреса, на якій слухає сервіс | `127.0.0.1` (в образі `0.0.0.0`) |
| `APP_PORT` | порт | `8000` |
| `APP_LOG_LEVEL` | рівень логів uvicorn | `info` |
| `APP_RELOAD` | автоперезавантаження при зміні коду | `0` (`make run` ставить `1`) |

Значення для `INTERNAL_API_KEY`:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

## Тести

```bash
make test
make lint
```

`make test` закінчується рядком виду `41 passed`, `make lint` рядком
`All checks passed!`. `make build` збирає образ `starter-service:dev`.

## Документація

- Тека [docs/](docs/): runbook, ADR, безпека, відкат
- Сайт документації: https://dsengneer.github.io/EC-2026-KH-41-Kuderchuk/
- [Робоча угода з собою](CONTRIBUTING.md), [журнал змін](CHANGELOG.md), [політика безпеки](SECURITY.md)