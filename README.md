# health-dashboard

production view : https://katarzyna.kirylowicz.com/health-dashboard/

# To start: 
# python -m venv venv           utwórz środowisko
# source venv/bin/activate      aktywuj (Mac/Linux)

pip install -r requirements.txt

run get_data.py
run data_cleaning.py

run app/app.py

local environment:
run get_data.py
run data_cleaning.py
run_local.py


localhost:

http://127.0.0.1:8050/


```
health-dashboard/
├── app/
│   ├── __pycache__/
│   ├── __init__.py
│   ├── app_initial.py
│   ├── app.py
│   ├── layout.py                                 # układ dashbordu
│   ├── callbacks.py                              # logika interaktywna
│   ├── data_cleaning.py                          # czyszczenie danych przed analizą
│   └── assets/
│       └── style.css                             # styl CSS
├── data/
│   ├── Global Health Statistics.csv              # dane po pobraniu z kaggle
│   ├── health_activity_data.csv
│   └── clean/
│       ├── global_health_statistics_clean.csv    # dane do wizualizacji po data_cleanining
│       └── health_activity_clean.csv
├── passenger_wsgi.py
├── public/
├── scripts/
│   └── get_data.py                               # pobieranie danych z kaggle
├── README.md
├── run_local.py
├── requirements.txt
├── stderr.log
└── tmp/
    └── restart.txt
```

