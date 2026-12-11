# Almaty Healthcare — развёртывание в Docker

## 1. Подготовка нового сервера (Ubuntu 24.04)
```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
mkdir -p ~/clinic && cd ~/clinic
git clone --depth 1 https://github.com
```

## 2. Настройка окружения
Скопируйте `.env.example` в `.env`, укажите домен клиента, пароли и актуальный тег образа (`v1.0.1`), затем войдите в реестр GitHub:
```bash
echo "ВАШ_GITHUB_TOKEN" | docker login ghcr.io -u Info0987654321 --password-stdin
```

## 3. Запуск контейнеров (с автоматическим HTTPS через Traefik)
```bash
docker compose \
  -f frappe_docker/compose.yaml \
  -f frappe_docker/overrides/compose.mariadb.yaml \
  -f frappe_docker/overrides/compose.redis.yaml \
  -f frappe_docker/overrides/compose.https.yaml \
  --env-file .env up -d
```

## 4. Создание чистого сайта клиники (без пациентов, со всеми модулями и переводами)
```bash
docker compose -f frappe_docker/compose.yaml exec backend bench new-site https://example.com \
  --mariadb-root-password "\$DB_PASSWORD" \
  --admin-password "\$ADMIN_PASSWORD" \
  --install-app erpnext \
  --install-app hrms \
  --install-app healthcare \
  --install-app almatyhealthcare \
  --install-app kz_accounting \
  --install-app almaty_translations
```

## 5. Обновление существующей клиники до новой версии (например, v1.0.2)
1. Запустите сборку новой версии в GitHub Actions (`Actions -> Run workflow`).
2. На сервере клиента поменяйте `CUSTOM_TAG=v1.0.2` в `.env` и выполните:
```bash
docker compose -f frappe_docker/compose.yaml pull
docker compose -f frappe_docker/compose.yaml up -d
docker compose -f frappe_docker/compose.yaml exec backend bench --site all migrate
```
