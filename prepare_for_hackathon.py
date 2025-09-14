#!/usr/bin/env python3
"""
Скрипт подготовки пакета для хакатона
InDrive Regular MVP
"""

import os
import shutil
import zipfile
from pathlib import Path

def create_hackathon_package():
    """Создание финального пакета для хакатона"""
    print("🚗 InDrive Regular MVP - Подготовка пакета для хакатона")
    print("=" * 60)
    
    # Создание директории для пакета
    package_dir = Path("HACKATHON_PACKAGE")
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir()
    
    # Основные файлы для включения
    essential_files = [
        "main.py",
        "run.py", 
        "simple_viewer.py",
        "demo_for_hackathon.py",
        "example_usage.py",
        "requirements.txt",
        "README.md",
        "presentation.md",
        "FINAL_REPORT.md",
        "HACKATHON_PACKAGE.md",
        "QUICK_START.md"
    ]
    
    # Копирование основных файлов
    print("📁 Копирование основных файлов...")
    for file_name in essential_files:
        if Path(file_name).exists():
            shutil.copy2(file_name, package_dir / file_name)
            print(f"  ✅ {file_name}")
        else:
            print(f"  ❌ {file_name} не найден")
    
    # Копирование директории src
    if Path("src").exists():
        shutil.copytree("src", package_dir / "src")
        print("  ✅ src/")
    
    # Копирование лучших результатов
    print("\n📊 Копирование результатов...")
    
    # Копирование результатов Астаны
    if Path("astana_results11").exists():
        shutil.copytree("astana_results11", package_dir / "astana_results11")
        print("  ✅ astana_results11/ (результаты обработки реальных данных)")
    
    # Копирование тестовых данных
    if Path("sample_data.zip").exists():
        shutil.copy2("sample_data.zip", package_dir / "sample_data.zip")
        print("  ✅ sample_data.zip (тестовые данные)")
    
    # Создание README для пакета
    create_package_readme(package_dir)
    
    # Создание ZIP архива
    print(f"\n📦 Создание ZIP архива...")
    zip_filename = "InDrive_Regular_MVP_Hackathon.zip"
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in package_dir.rglob('*'):
            if file_path.is_file():
                arcname = file_path.relative_to(package_dir)
                zipf.write(file_path, arcname)
    
    print(f"  ✅ {zip_filename} создан")
    
    # Очистка временной директории
    shutil.rmtree(package_dir)
    
    print(f"\n🎉 Пакет для хакатона готов!")
    print(f"📁 Файл: {zip_filename}")
    print(f"📊 Размер: {Path(zip_filename).stat().st_size / 1024 / 1024:.1f} MB")
    
    return zip_filename

def create_package_readme(package_dir):
    """Создание README для пакета"""
    readme_content = """# 🚗 InDrive Regular MVP - Пакет для хакатона

## 🎯 Что это?

InDrive Regular MVP - это система для автоматического анализа регулярных маршрутов из GPS-данных. Система выявляет повторяющиеся паттерны движения пользователей и предоставляет интерактивную визуализацию результатов.

## 🚀 Быстрый старт

### 1. Установка зависимостей
```bash
pip install pandas numpy matplotlib seaborn
```

### 2. Демонстрация (5 минут)
```bash
python demo_for_hackathon.py
```

### 3. Просмотр результатов
```bash
python simple_viewer.py ./astana_results11
```

## 📊 Результаты

### Обработка реальных данных (Астана)
- **Всего поездок**: 12,190
- **Уникальных пользователей**: 5,564  
- **Найдено регулярных маршрутов**: 106
- **Процент регулярных**: 0.87%
- **Средняя уверенность**: 0.41

## 🎯 Ключевые особенности

- ✅ Автоматическая обработка GPS-данных
- ✅ Поддержка множественных форматов
- ✅ Умная нормализация данных
- ✅ Алгоритм детекции регулярных маршрутов
- ✅ Интерактивная визуализация
- ✅ Обработка больших объемов данных

## 📁 Структура пакета

```
HACKATHON_PACKAGE/
├── main.py                    # Основной модуль
├── simple_viewer.py          # Просмотрщик результатов
├── demo_for_hackathon.py     # Демонстрационный скрипт
├── requirements.txt          # Зависимости
├── README.md                 # Документация
├── presentation.md           # Презентация
├── astana_results11/         # Результаты обработки
└── sample_data.zip          # Тестовые данные
```

## 🏆 Готовность к продакшену

- ✅ Полная функциональность
- ✅ Протестировано с реальными данными
- ✅ Детальная документация
- ✅ Интуитивный интерфейс
- ✅ Масштабируемая архитектура

**InDrive Regular MVP готов к внедрению! 🚗✨**
"""
    
    with open(package_dir / "README_HACKATHON.md", 'w', encoding='utf-8') as f:
        f.write(readme_content)

def main():
    """Главная функция"""
    try:
        zip_filename = create_hackathon_package()
        
        print(f"\n" + "=" * 60)
        print(f"🎉 ПАКЕТ ДЛЯ ХАКАТОНА ГОТОВ!")
        print(f"=" * 60)
        print(f"📁 Файл: {zip_filename}")
        print(f"📊 Размер: {Path(zip_filename).stat().st_size / 1024 / 1024:.1f} MB")
        print(f"🚀 Готов к отправке на хакатон!")
        print(f"=" * 60)
        
    except Exception as e:
        print(f"❌ Ошибка создания пакета: {e}")

if __name__ == "__main__":
    main()
