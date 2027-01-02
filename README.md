# Almaty Healthcare — Open Source Медицинская Информационная Система

Комплексная бесплатная медицинская экосистема на базе **Frappe 16** для клиник, медицинских и диагностических центров:

* **MIS / ERP:** [AlmatyHealthcare](https://github.com/Info0987654321/AlmatyHealthcare) — амбулатория, стационар, электронные медкарта и назначения
* **Финансы и учёт РК:** [kz_accounting](https://github.com/Info0987654321/kz_accounting) + локализация [almaty_translations](https://github.com/Info0987654321/almaty_translations) (RU / KZ / EN)
* **LIS (Лаборатория):** SENAITE
* **PACS (DICOM-архив снимков):** Orthanc

---

## Требования к серверу и DNS
1. Чистый сервер **Ubuntu 24.04 LTS** (от 4 vCPU, 16 GB RAM, 100+ GB NVMe SSD).
2. Три **A-записи DNS**, указывающие на IP вашего сервера:
   * `healthcare.ваш-домен.kz`
   * `lis.ваш-домен.kz`
   * `pacs.ваш-домен.kz`
3. Открытые порты: `80`, `443` (веб-интерфейс и SSL) и `4242` (приём DICOM с медоборудования).

---

## Быстрая установка (в 1 команду)

Подключитесь к серверу по SSH и выполните:

```bash
git clone --depth 1 https://github.com/Info0987654321/almaty-docker.git ~/clinic
cd ~/clinic
sudo ./install.sh
```

Скрипт запросит ваш домен, email и пароль, после чего автоматически установит Docker, Nginx, выпустит SSL-сертификаты и развернёт все сервисы.

---

## Обновление системы

1. В файле `.env` укажите актуальный тег образа (`CUSTOM_TAG=...`).
2. Выполните:

```bash
cd ~/clinic
docker compose -f frappe_docker/compose.yaml -f compose.med.yaml --env-file .env pull
docker compose -f frappe_docker/compose.yaml -f frappe_docker/overrides/compose.mariadb.yaml -f frappe_docker/overrides/compose.redis.yaml -f compose.med.yaml --env-file .env up -d
docker compose -f frappe_docker/compose.yaml exec backend bench --site all migrate
```

---

## Лицензия и авторские права
* **Правообладатель:** Almaty Healthcare (https://healthcare.almaty.one)
* **Лицензия:** GNU General Public License v3.0 (GPL-3.0) — https://gnu.org. Вы можете свободно скачивать, устанавливать и использовать систему бесплатно в любых медицинских организациях. При распространении или модификации кода обязательно сохранение авторства правообладателя и условий лицензии GPL-3.0.

## Использование бренда и логотипа
Мы **разрешаем и приветствуем** бесплатное использование оригинального названия и логотипа **Almaty Healthcare** при развёртывании и эксплуатации оригинальной версии системы в клиниках. При внесении сторонних модификаций в исходный код просим указывать пометку *«Работает на базе Almaty Healthcare»*.

---

## Внедрение, доработка и коммерческая поддержка
Система предоставляется полностью бесплатно для самостоятельной установки. Если вашей клинике требуется профессиональная помощь, команда разработчиков оказывает услуги под ключ:
* Развёртывание и настройка на сервере клиники
* Миграция базы пациентов из других МИС
* Подключение лабораторных анализаторов (ASTM/HL7) и аппаратов УЗИ/КТ/МРТ (DICOM)
* Интеграция с кассами РК, ЭСФ, Kaspi и мессенджерами
* Техническая поддержка (SLA) и индивидуальная доработка модулей

**Контакты:**
* Сайт: [https://healthcare.almaty.one](https://healthcare.almaty.one)
* Email: `info@almaty.one`
## Интерфейс системы
### МИС + ERP (Almaty Healthcare)
<img width="1909" height="926" alt="healthcare1" src="https://github.com/user-attachments/assets/3c34932d-cc65-43c3-b20b-835a9817f0ec" />
<img width="1910" height="923" alt="healthcare2" src="https://github.com/user-attachments/assets/844ca424-430b-45b1-8c98-dfafb0b8523e" />
<img width="1912" height="907" alt="healthcare3" src="https://github.com/user-attachments/assets/1cb5dad9-5a08-4416-9bf2-680b3c1ae83a" />
### Лаборатория SENAITE LIS
<img width="1920" height="920" alt="lis" src="https://github.com/user-attachments/assets/e5ea954a-2275-465b-ad51-2c53251ec9b3" />
### Архив снимков Orthanc PACS
<img width="1920" height="923" alt="pacs" src="https://github.com/user-attachments/assets/eba9d18f-c0ba-4f83-91c5-c3119b686d39" />
