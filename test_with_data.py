#!/usr/bin/env python3
"""
Тестирование InDrive Regular MVP с реальными данными
"""

import os
import sys
import subprocess
from pathlib import Path

def test_with_real_data():
    """Тестирование с реальными данными пользователя"""
    print("🚗 InDrive Regular MVP - Тестирование с реальными данными")
    print("=" * 60)
    
    # Путь к данным пользователя
    data_file = "geo_locations_astana_hackathon"
    
    if not Path(data_file).exists():
        print(f"❌ Файл данных не найден: {data_file}")
        print("📁 Убедитесь, что файл находится в текущей директории")
        return False
    
    # Создание ZIP архива если это не ZIP
    if not data_file.endswith('.zip'):
        print(f"📦 Создание ZIP архива из {data_file}...")
        zip_filename = f"{data_file}.zip"
        
        import zipfile
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            if Path(data_file).is_file():
                zipf.write(data_file, Path(data_file).name)
            else:
                # Если это директория
                for file_path in Path(data_file).rglob('*'):
                    if file_path.is_file():
                        zipf.write(file_path, file_path.relative_to(Path(data_file)))
        
        data_file = zip_filename
        print(f"✅ ZIP архив создан: {data_file}")
    
    # Запуск обработки
    print(f"🚀 Запуск обработки данных...")
    print(f"📁 Входной файл: {data_file}")
    
    try:
        # Запуск main.py
        cmd = [sys.executable, "main.py", data_file, "--output_dir", "./astana_results"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Обработка завершена успешно!")
            print("\n📊 Результаты:")
            print(result.stdout)
            
            # Проверка созданных файлов
            results_dir = Path("./astana_results")
            if results_dir.exists():
                print(f"\n📁 Созданные файлы в {results_dir}:")
                for file_path in results_dir.rglob('*'):
                    if file_path.is_file():
                        size = file_path.stat().st_size
                        print(f"  - {file_path.name} ({size:,} байт)")
                
                # Показ статистики из metrics.json
                metrics_file = results_dir / "metrics.json"
                if metrics_file.exists():
                    import json
                    with open(metrics_file, 'r', encoding='utf-8') as f:
                        metrics = json.load(f)
                    
                    print(f"\n📈 Статистика обработки:")
                    print(f"  - Всего поездок: {metrics.get('total_trips', 0):,}")
                    print(f"  - Уникальных пользователей: {metrics.get('unique_users', 0):,}")
                    print(f"  - Регулярных маршрутов: {metrics.get('regular_routes_count', 0):,}")
                    print(f"  - Процент регулярных: {metrics.get('regular_routes_percentage', 0):.1f}%")
                    print(f"  - Средняя уверенность: {metrics.get('avg_confidence', 0):.2f}")
            
            return True
        else:
            print("❌ Ошибка при обработке:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        return False

def launch_ui():
    """Запуск веб-интерфейса"""
    print("\n🌐 Запуск веб-интерфейса...")
    print("📱 Откройте браузер по адресу: http://localhost:8501")
    print("⏹️  Для остановки нажмите Ctrl+C")
    print("=" * 60)
    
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
    # Проверка наличия данных
    data_files = [
        "geo_locations_astana_hackathon",
        "geo_locations_astana_hackathon.zip"
    ]
    
    found_data = None
    for data_file in data_files:
        if Path(data_file).exists():
            found_data = data_file
            break
    
    if not found_data:
        print("❌ Файл данных не найден!")
        print("📁 Ожидаемые файлы:")
        for data_file in data_files:
            print(f"  - {data_file}")
        print("\n💡 Создайте тестовые данные командой:")
        print("  python example_usage.py")
        return
    
    # Тестирование с реальными данными
    if test_with_real_data():
        print("\n🎉 Тестирование завершено успешно!")
        
        # Предложение запустить UI
        response = input("\n🌐 Запустить веб-интерфейс? (y/n): ").lower().strip()
        if response in ['y', 'yes', 'да', 'д']:
            launch_ui()
    else:
        print("❌ Тестирование не удалось")

if __name__ == "__main__":
    main()
