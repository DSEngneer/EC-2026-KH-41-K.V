# Runbook
Цей документ був створений для того щоб спростити життя користувачу. 
## Як запустити

Локально, з кореня репозиторію (у `.env` має бути `APP_ENV=local`):

```bash
make run
```

З релізу, образом з GHCR:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production -e INTERNAL_API_KEY=<ключ> ghcr.io/dsengneer/ec-2026-kh-41-kuderchuk:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl -s http://127.0.0.1:8000/health
```

Очікувано:

```json
{"status":"ok","version":"0.1.1"}
```

Зведення для розсилки (200 з ключем, 401 без нього, 503 якщо `INTERNAL_API_KEY` не задано):

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "X-Internal-Key: <ключ>" http://127.0.0.1:8000/summary
```

## Де логи

Локально логи йдуть у термінал, де запущено `make run`. У контейнері:

```bash
docker ps
docker logs -f <id контейнера>
```

Сервіс не стартував, якщо в лозі є `RuntimeError: Змінна оточення APP_ENV не задана`.

## Як відкотити реліз

Повний порядок і розбір у [docs/rollback.md](rollback.md). Відкат починається з запуску попереднього тега:

```bash
docker run --rm -p 8000:8000 ghcr.io/dsengneer/ec-2026-kh-41-kuderchuk:v0.1.0
```
