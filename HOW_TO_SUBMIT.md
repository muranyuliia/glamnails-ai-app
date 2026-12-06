# Покрокова інструкція: що робити далі

## Крок 1. Залити код у репозиторій
```bash
git clone https://github.com/muranyuliia/glamnails-ai-app.git
cd glamnails-ai-app
# скопіюйте сюди вміст архіву (backend/, mobile/, docs/, README.md, .gitignore)
```
Далі — commit-и за `docs/git-plan.md`.

## Крок 2. Перевірити backend
```bash
cd backend
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements.txt
python ml/build_dataset.py
python ml/train_model.py
pytest -q                 # має бути 24 passed
python eval/run_eval.py   # таблиця v1 vs v2
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Відкрийте `http://127.0.0.1:8000/docs` → **зробіть скріншоти** `/health` і `/recommend`.

## Крок 3. Зібрати та запустити застосунок
1. Android Studio → **Open** → папка `mobile`.
2. Дочекатися Gradle sync (перший раз качає залежності).
3. **Run ‘app’** на емуляторі.
4. Якщо запускаєте на телефоні — змініть `API_BASE_URL` у `mobile/app/build.gradle.kts`
   на `http://<IP-ноутбука>:8000/` і додайте цю IP у `network_security_config.xml`.
5. `./gradlew test` → 16 passed.
6. `./gradlew assembleDebug` → APK у `app/build/outputs/apk/debug/app-debug.apk`.

## Крок 4. Зробити скріншоти
Потрібні для звітів (місця позначені червоним курсивом у .docx):
початковий стан, завантаження, успіх, помилка, «не вдалося визначити стиль»,
порожня історія, список історії, деталі, діалог видалення, Swagger UI,
вивід pytest, вивід gradlew test.

## Крок 5. Заповнити звіти
У кожному .docx замініть `[ПІБ студента]`, `[номер групи]`, `[Назва закладу]`
і вставте скріншоти замість червоних плейсхолдерів. Решта тексту, таблиць і
відповідей на питання до захисту вже заповнена фактичними результатами.

## Крок 6. Фінал (ЛР7)
```bash
git tag lab7-final && git push origin main --tags
```
Прикріпіть APK і вкажіть у звіті хеш commit, пристрій та версію Android.
