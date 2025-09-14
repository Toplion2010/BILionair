#!/usr/bin/env python3
"""
Скрипт запуска InDrive Regular MVP
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Проверка установленных зависимостей"""
    required_packages = [
        'pandas', 'numpy', 'streamlit', 'folium', 
        'plotly', 'geopandas', 'scikit-learn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Отсутствуют пакеты: {', '.join(missing_packages)}")
        print("📦 Установите их командой: pip install -r requirements.txt")
        return False
    
    print("✅ Все зависимости установлены")
    return True

def run_processing(zip_path: str, output_dir: str = "./indrive_regular_outputs"):
    """Запуск обработки данных"""
    print(f"🚀 Запуск обработки данных...")
    print(f"📁 Входной файл: {zip_path}")
    print(f"📁 Выходная директория: {output_dir}")
    
    try:
        # Запуск main.py
        cmd = [sys.executable, "main.py", zip_path, "--output_dir", output_dir]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Обработка завершена успешно!")
            print(result.stdout)
            return True
        else:
            print("❌ Ошибка при обработке:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        return False

def run_streamlit():
    """Запуск Streamlit приложения"""
    print("🌐 Запуск веб-интерфейса...")
    
    try:
        # Запуск Streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "src/app_streamlit.py"]
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n👋 Приложение остановлено")
    except Exception as e:
        print(f"❌ Ошибка запуска Streamlit: {e}")

def main():
    """Главная функция"""
    print("🚗 InDrive Regular MVP")
    print("=" * 50)
    
    # Проверка зависимостей
    if not check_dependencies():
        sys.exit(1)
    
    # Проверка аргументов командной строки
    if len(sys.argv) < 2:
        print("📖 Использование:")
        print("  python run.py <zip_path> [output_dir]  # Обработка данных")
        print("  python run.py --ui                     # Только веб-интерфейс")
        print("  python run.py --help                   # Справка")
        sys.exit(1)
    
    if sys.argv[1] == "--help":
        print("""
🚗 InDrive Regular MVP - Анализ регулярных маршрутов

Использование:
  python run.py <zip_path> [output_dir]  # Обработка данных + веб-интерфейс
  python run.py --ui                     # Только веб-интерфейс
  python run.py --help                   # Эта справка

Примеры:
  python run.py data.zip
  python run.py data.zip ./results
  python run.py --ui

Файлы результатов:
  - regular_routes.csv     # Таблица регулярных маршрутов
  - regular_routes.json    # JSON версия данных
  - unified_trips_sample.csv # Выборка поездок
  - metrics.json           # Метрики и статистика
  - logs/processing.log    # Лог обработки
        """)
        sys.exit(0)
    
    if sys.argv[1] == "--ui":
        # Только веб-интерфейс
        run_streamlit()
    else:
        # Обработка данных + веб-интерфейс
        zip_path = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else "./indrive_regular_outputs"
        
        # Проверка существования файла
        if not Path(zip_path).exists():
            print(f"❌ Файл не найден: {zip_path}")
            sys.exit(1)
        
        # Обработка данных
        if run_processing(zip_path, output_dir):
            print("\n" + "=" * 50)
            print("🌐 Запуск веб-интерфейса...")
            print("📱 Откройте браузер по адресу: http://localhost:8501")
            print("⏹️  Для остановки нажмите Ctrl+C")
            print("=" * 50)
            
            # Запуск веб-интерфейса
            run_streamlit()
        else:
            print("❌ Обработка не удалась. Проверьте логи.")
            sys.exit(1)

if __name__ == "__main__":
    main()
