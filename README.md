# Lab 04 -- Docker i konteneryzacja modelu ML

## Cel laboratorium

Tworzenie obrazu Dockera z modelem ML, uruchamianie kontenera, testowanie endpointow, konfiguracja Docker Compose.

## Zadanie 1: Przygotowanie aplikacji API

Aplikacja z Lab 03 (FastAPI + LogisticRegression na Iris). Plik `requirements.txt` zawiera wszystkie zaleznosci.

Instalacja Dockera:
```bash
sudo apt-get install docker.io docker-compose
```

## Zadanie 2: Dockerfile i budowa obrazu

Dockerfile oparty na `python:3.9-slim`:
- kopiuje `requirements.txt` i instaluje zaleznosci
- kopiuje `app.py`
- uruchamia serwer Uvicorn na porcie 8000

Budowa obrazu:
```bash
docker build -t ml-api .
```

Weryfikacja:
```bash
docker images | grep ml-api
```

## Zadanie 3: Uruchamianie kontenera i testowanie

Uruchomienie kontenera:
```bash
docker run -d -p 8000:8000 --name ml-api-container ml-api
```

Test endpointu `/predict` za pomoca cURL:
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

Odpowiedz:
```json
{
  "prediction": 0,
  "class_name": "setosa",
  "probabilities": {"setosa": 0.9714, "versicolor": 0.0244, "virginica": 0.0042}
}
```

Test health:
```bash
curl http://localhost:8000/health
```

Zatrzymanie kontenera:
```bash
docker stop ml-api-container && docker rm ml-api-container
```

## Zadanie 4: Docker Compose

Plik `docker-compose.yml` uruchamia dwa serwisy:
- **app** -- aplikacja ML API (port 8000)
- **redis** -- baza Redis (port 6379) do liczenia predykcji

Aplikacja laczy sie z Redis i zlicza wywolania `/predict`.

Uruchomienie:
```bash
docker-compose up --build
```

Test (po kilku wywolaniach `/predict` pole `total_predictions` rosnie):
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [6.7, 3.1, 4.7, 1.5]}'
```

Odpowiedz:
```json
{
  "prediction": 1,
  "class_name": "versicolor",
  "probabilities": {"setosa": 0.0123, "versicolor": 0.8901, "virginica": 0.0976},
  "total_predictions": 3
}
```

Zatrzymanie:
```bash
docker-compose down
```

## Zadanie 5: Instrukcje uruchamiania

### Lokalnie
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

### Docker
```bash
docker build -t ml-api .
docker run -d -p 8000:8000 ml-api
```

### Docker Compose (z Redis)
```bash
docker-compose up --build -d
```

### Zmienne srodowiskowe
- `REDIS_HOST` -- adres hosta Redis (domyslnie: `redis`)

### Zasoby
- RAM: ~200 MB
- CPU: 1 vCPU wystarczy
- Dysk: ~500 MB (obraz Docker)

## Wnioski

- Dockerfile pozwala na powtarzalne budowanie srodowiska aplikacji.
- Docker Compose ulatwia uruchamianie wielu serwisow (app + baza danych) jednym poleceniem.
- Redis jako drugi serwis demonstruje komunikacje miedzy kontenerami w sieci dockerowej.
- Konteneryzacja zapewnia identyczne srodowisko na kazdej maszynie.
