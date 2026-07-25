# PyChain Sentinel V2.0

Sistema de auditoría inmutable basado en blockchain, desarrollado en Python.

## Estructura del proyecto

```
pychain_sentinel/
├── core/
│   ├── block.py          # Clase Block (SHA-256, PoW, timestamps ISO)
│   ├── blockchain.py     # Motor principal (auditoría, dificultad dinámica)
│   └── crypto.py         # Firmas digitales ECDSA 
├── storage/
│   ├── json_store.py     # Persistencia en JSON
│   └── sqlite_store.py   # Persistencia en SQLite 
├── api/
│   └── routes.py         # API REST con FastAPI 
├── tests/
│   └── test_blockchain.py # Suite de tests con pytest
├── reports/
│   └── pdf_report.py     # Generador de reportes PDF 
├── dashboard.py          # Dashboard web Streamlit 
├── main.py               # Menú de consola
└── requirements.txt
```

## Instalación

```bash
# 1. Clona o descarga el proyecto
cd pychain_sentinel

# 2. Instala todas las dependencias
pip install -r requirements.txt

# 3. Para instalar solo lo básico (sin dashboard ni PDF):
pip install sqlalchemy cryptography
```

## Uso

### Consola (Sprint 2)
```bash
python main.py
```

### API REST (Sprint 3)
```bash
uvicorn api.routes:app --reload --port 8000
# Documentación interactiva: http://localhost:8000/docs
```

### Dashboard Web (Sprint 5)
```bash
streamlit run dashboard.py
```

### Tests (Sprint 2)
```bash
pytest tests/ -v
```

## Endpoints de la API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Info del sistema |
| GET | `/chain` | Todos los bloques |
| GET | `/chain/{id}` | Bloque por índice |
| POST | `/block` | Añadir nuevo bloque |
| GET | `/audit` | Auditoría de integridad |
| GET | `/summary` | Resumen del estado |
| DELETE | `/chain/reset` | ⚠️ Resetear cadena |

## Equipo

- Cesar Santiago Cascabita Ortiz (137376)
- Daniel Felipe Nova Ussa (137293)

Universidad ECCI — 5to Semestre — Electiva Python
