#!/bin/bash
set -e
[ "$EUID" -ne 0 ] && echo "Запустите: sudo ./install.sh" && exit 1

apt-get update -y && apt-get install -y docker.io docker-compose-v2 git nginx certbot python3-certbot-nginx python3-requests python3-dotenv
systemctl enable --now docker nginx

if [ ! -f .env ]; then
  cp .env.example .env
  read -p "Название клиники: " CLINIC_NAME
  read -p "Основной домен (например, clinic.kz): " BASE_DOMAIN
  read -p "Email для SSL: " SSL_EMAIL
  read -sp "Пароль для систем: " SYS_PASS; echo ""
  sed -i "s|CLINIC_NAME=.*|CLINIC_NAME=\"$CLINIC_NAME\"|g" .env
  sed -i "s|SENAITE_CLIENT_TITLE=.*|SENAITE_CLIENT_TITLE=\"$CLINIC_NAME\"|g" .env
  sed -i "s|FRAPPE_URL=.*|FRAPPE_URL=https://healthcare.$BASE_DOMAIN|g" .env
  sed -i "s|PACS_URL=.*|PACS_URL=https://pacs.$BASE_DOMAIN|g" .env
  sed -i "s|SENAITE_PUBLIC_URL=.*|SENAITE_PUBLIC_URL=https://lis.$BASE_DOMAIN|g" .env
  sed -i "s|ORTHANC_PASSWORD=.*|ORTHANC_PASSWORD=$SYS_PASS|g" .env
  sed -i "s|SENAITE_PASSWORD=$SYS_PASS
  sed -i "s|DB_PASSWORD=.*|DB_PASSWORD=$SYS_PASS|g" .env
fi

source .env
BASE_DOMAIN=$(echo "$FRAPPE_URL" | sed -E 's|https?://healthcare\.||')
[ ! -d "frappe_docker" ] && git clone --depth 1 https://github.com/frappe/frappe_docker.git

docker compose -f frappe_docker/compose.yaml -f frappe_docker/overrides/compose.mariadb.yaml -f frappe_docker/overrides/compose.redis.yaml --env-file .env up -d
sleep 30

docker compose -f frappe_docker/compose.yaml exec -T backend bench new-site "healthcare.$BASE_DOMAIN" --mariadb-root-password "$SENAITE_PASSWORD" --admin-password "$SENAITE_PASSWORD" --install-app erpnext --install-app hrms --install-app healthcare --install-app almatyhealthcare --install-app kz_accounting --install-app almaty_translations || true
docker compose -f frappe_docker/compose.yaml exec -T backend bench --site "healthcare.$BASE_DOMAIN" enable-scheduler

mkdir -p orthanc/db orthanc/storage
docker compose -f orthanc/docker-compose.yml up -d
docker compose -f senaite/docker-compose.yml up -d

cat > /etc/nginx/sites-available/almaty-healthcare.conf <<NGINX
server { listen 80; server_name healthcare.$BASE_DOMAIN; client_max_body_size 50M; location / { proxy_pass http://127.0.0.1:8080; proxy_set_header Host \$host; proxy_set_header X-Real-IP \$remote_addr; proxy_set_header X-Forwarded-Proto \$scheme; } }
server { listen 80; server_name lis.$BASE_DOMAIN; client_max_body_size 50M; location / { proxy_pass http://127.0.0.1:8081; proxy_set_header Host \$host; proxy_set_header X-Real-IP \$remote_addr; proxy_set_header X-Forwarded-Proto \$scheme; } }
server { listen 80; server_name pacs.$BASE_DOMAIN; client_max_body_size 500M; location / { proxy_pass http://127.0.0.1:8042; proxy_set_header Host \$host; proxy_set_header X-Real-IP \$remote_addr; proxy_set_header X-Forwarded-Proto \$scheme; } }
NGINX

ln -sf /etc/nginx/sites-available/almaty-healthcare.conf /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx --non-interactive --agree-tos -m "$SSL_EMAIL" -d "healthcare.$BASE_DOMAIN" -d "lis.$BASE_DOMAIN" -d "pacs.$BASE_DOMAIN" || true

WORK_DIR=$(pwd)
cat > /etc/systemd/system/almaty-lis-bridge.service <<SERVICE
[Unit]
Description=Almaty Healthcare SENAITE LIS Bridge
After=network.target docker.service
[Service]
Type=simple
WorkingDirectory=$WORK_DIR/lis-bridge
EnvironmentFile=$WORK_DIR/.env
ExecStart=/usr/bin/python3 $WORK_DIR/lis-bridge/bridge.py
Restart=always
[Install]
WantedBy=multi-user.target
SERVICE

systemctl daemon-reload && systemctl enable almaty-lis-bridge
echo "Готово! MIS: https://healthcare.$BASE_DOMAIN | LIS: https://lis.$BASE_DOMAIN | PACS: https://pacs.$BASE_DOMAIN"
