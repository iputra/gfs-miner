# GFS Miner - Modular Architecture

## 📋 Overview

Project ini telah direfactor menjadi arsitektur yang lebih modular dengan menerapkan prinsip-prinsip:
- **DRY (Don't Repeat Yourself)**: Menghilangkan duplikasi kode
- **SOLID Principles**: Separation of concerns dan single responsibility
- **Clean Architecture**: Pemisahan layer yang jelas

## 🏗️ Struktur Baru

```
gfs-miner/
├── src/
│   ├── __init__.py
│   ├── config/              # Configuration management
│   │   ├── __init__.py
│   │   └── config_manager.py
│   ├── core/                # Core business logic
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   ├── url_generator.py
│   │   └── file_parser.py
│   └── services/            # Service layer
│       ├── __init__.py
│       ├── download_service.py
│       ├── database_service.py
│       └── gfs_processor.py
├── model/                   # Data models
│   └── gfs.py
├── main.py                  # Entry point
├── tasks.py                 # Celery tasks
├── celery_worker.py         # Celery configuration
├── config.yaml              # Configuration file
└── [old files...]           # Backward compatibility

```

## 🎯 Komponen Utama

### 1. Configuration Management (`src/config/`)

**ConfigManager** - Singleton pattern untuk manajemen konfigurasi terpusat
```python
from src.config import ConfigManager

config = ConfigManager()
print(config.start_date)
print(config.db_uri)
```

**Fitur:**
- Singleton pattern (hanya satu instance)
- Dot notation untuk akses nested config
- Properties untuk akses mudah
- Error handling yang baik

### 2. Core Modules (`src/core/`)

#### **URLGenerator** - Generate URLs untuk file GFS
```python
from src.core import URLGenerator

urls = URLGenerator.generate_urls(start_date, end_date, release_hours)
```

**Keuntungan:**
- Class methods untuk reusability
- Konstanta untuk magic numbers
- Pemisahan logic untuk setiap tanggal

#### **FileParser** - Parse dan ekstrak data dari GRIB2 files
```python
from src.core import FileParser

data = FileParser.extract_all_variables(file_path, lat, lon)
```

**Keuntungan:**
- Static methods untuk operasi stateless
- Konstanta untuk variable names
- Method terpisah untuk setiap operasi

#### **Exceptions** - Custom exceptions hierarchy
```python
from src.core.exceptions import DownloadError, DataProcessingError
```

**Keuntungan:**
- Exception hierarchy yang jelas
- Error handling yang lebih spesifik
- Mudah untuk debugging

### 3. Service Layer (`src/services/`)

#### **DownloadService** - Handle file downloads
```python
from src.services import DownloadService

downloader = DownloadService()
downloader.download(url, file_path)
```

**Fitur:**
- Configurable chunk size dan timeout
- Automatic directory creation
- Proper error handling

#### **DatabaseService** - Handle database operations
```python
from src.services import DatabaseService

db = DatabaseService(db_uri)
db.insert_weather_data(data)
```

**Fitur:**
- Connection pooling
- Transaction management
- Automatic rollback on error

#### **GFSProcessor** - Orchestrate semua operations
```python
from src.services import GFSProcessor

processor = GFSProcessor(config)
result = processor.process_file(url, file_path, lat, lon)
```

**Fitur:**
- Dependency injection
- Orchestrates download, parse, and store
- Resource cleanup dengan context manager

## 🔄 Perubahan dari Struktur Lama

### File Lama vs Baru

| File Lama | File Baru | Penjelasan |
|-----------|-----------|------------|
| `utils.py` | `src/core/` + `src/services/` | Dipecah berdasarkan responsibility |
| `gfs-miner.py` | `main.py` | Entry point yang lebih clean |
| `tasks.py` | `tasks.py` (refactored) | Menggunakan service layer |
| `celery_worker.py` | `celery_worker.py` (refactored) | Menggunakan ConfigManager |
| `model/gfs.py` | `model/gfs.py` (improved) | Added methods dan dokumentasi |

### Backward Compatibility

File lama (`utils.py`, `gfs-miner.py`) masih ada untuk backward compatibility, tapi sebaiknya gunakan struktur baru.

## ✅ Keuntungan Arsitektur Baru

### 1. **Maintainability**
- Kode terorganisir dengan jelas
- Mudah menemukan dan memperbaiki bugs
- Setiap modul punya tanggung jawab yang jelas

### 2. **Testability**
- Setiap komponen bisa di-test secara terpisah
- Dependency injection memudahkan mocking
- Isolation of concerns

### 3. **Scalability**
- Mudah menambah fitur baru
- Tidak ada code coupling yang ketat
- Service layer bisa di-scale independent

### 4. **Reusability**
- Komponen bisa digunakan di project lain
- DRY principle diterapkan
- No code duplication

### 5. **Readability**
- Nama yang descriptive
- Dokumentasi yang lengkap
- Type hints untuk clarity

## 🚀 Cara Menggunakan

### Running the Application

```bash
# Start main application
python main.py

# Start Celery worker
celery -A celery_worker worker --loglevel=info
```

### Contoh Penggunaan Programmatic

```python
from src.config import ConfigManager
from src.core import URLGenerator
from src.services import GFSProcessor

# Initialize
config = ConfigManager()
processor = GFSProcessor(config)

# Generate URLs
urls = URLGenerator.generate_urls(start_date, end_date, release_hours)

# Process files
for url in urls:
    result = processor.process_file(url, file_path, lat, lon)
    print(f"Processed: {result}")

# Cleanup
processor.close()
```

## 🧪 Testing

Struktur baru memudahkan unit testing:

```python
# Test URLGenerator
def test_url_generation():
    urls = URLGenerator.generate_urls(date1, date2, ['00', '12'])
    assert len(urls) > 0
    assert 'gfs.0p25' in urls[0]

# Test FileParser dengan mock
def test_file_parser():
    parser = FileParser()
    assert parser.is_first_forecast('file.f000.grib2') == True
    assert parser.is_first_forecast('file.f003.grib2') == False

# Test dengan dependency injection
def test_processor_with_mocks():
    mock_download = MagicMock()
    mock_db = MagicMock()
    processor = GFSProcessor(config, mock_download, mock_db)
    # Test without actual downloads/db operations
```

## 📝 Best Practices Diterapkan

1. **Single Responsibility Principle**: Setiap class punya satu tanggung jawab
2. **Open/Closed Principle**: Open for extension, closed for modification
3. **Dependency Injection**: Services di-inject, bukan di-create
4. **Configuration Management**: Centralized configuration
5. **Error Handling**: Custom exceptions dan proper error messages
6. **Resource Management**: Proper cleanup dengan context managers
7. **Type Hints**: Type annotations untuk clarity
8. **Documentation**: Comprehensive docstrings
9. **Constants**: Magic numbers diganti dengan constants
10. **Logging**: Proper logging untuk monitoring

## 🔧 Migration Guide

Untuk migrasi dari kode lama:

1. Update imports:
```python
# Old
from utils import process_file

# New
from src.services import GFSProcessor
processor = GFSProcessor(config)
processor.process_file(...)
```

2. Update configuration access:
```python
# Old
config = read_yaml_config('config.yaml')
value = config['gfs-miner']['start_date']

# New
config = ConfigManager()
value = config.start_date
```

3. Update main execution:
```python
# Old
python gfs-miner.py

# New
python main.py
```

## 📚 Dependencies

Tidak ada dependency tambahan yang diperlukan. Semua library yang digunakan sudah ada di `requirements.txt`.

## 🤝 Contributing

Untuk menambah fitur baru:
1. Identifikasi layer yang tepat (core/services/config)
2. Buat class/module baru
3. Tambahkan tests
4. Update dokumentasi
5. Follow existing patterns

## 📞 Support

Jika ada pertanyaan atau issues, silakan buat issue di repository.

---

**Note**: Struktur lama masih bisa digunakan untuk backward compatibility, tapi sangat disarankan untuk menggunakan struktur baru untuk development selanjutnya.
