#!/usr/bin/env python3
"""
Демонстрационный скрипт для хакатона
InDrive Regular MVP - Анализ регулярных маршрутов
"""

import os
import sys
import time
from pathlib import Path

def print_header():
    """Отображение заголовка"""
    print("=" * 80)
    print("🚗 InDrive Regular MVP - Демонстрация для хакатона")
    print("=" * 80)
    print("📊 Анализ регулярных маршрутов из GPS-данных")
    print("🎯 Автоматическая детекция повторяющихся паттернов движения")
    print("=" * 80)

def check_environment():
    """Проверка окружения"""
    print("\n🔍 Проверка окружения...")
    
    try:
        import pandas as pd
        import numpy as np
        print("✅ pandas и numpy установлены")
    except ImportError:
        print("❌ Необходимо установить: pip install pandas numpy")
        return False
    
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
        print("✅ matplotlib и seaborn установлены")
    except ImportError:
        print("❌ Необходимо установить: pip install matplotlib seaborn")
        return False
    
    return True

def show_existing_results():
    """Показ существующих результатов"""
    print("\n📊 Демонстрация результатов обработки реальных данных...")
    
    # Проверка наличия результатов
    results_dirs = [
        "./astana_results11",
        "./my_results", 
        "./test_results_new"
    ]
    
    for results_dir in results_dirs:
        if Path(results_dir).exists():
            print(f"\n📁 Найдены результаты в: {results_dir}")
            
            # Загрузка метрик
            metrics_file = Path(results_dir) / "metrics.json"
            if metrics_file.exists():
                import json
                with open(metrics_file, 'r', encoding='utf-8') as f:
                    metrics = json.load(f)
                
                print(f"   📈 Всего поездок: {metrics.get('total_trips', 0):,}")
                print(f"   👥 Уникальных пользователей: {metrics.get('unique_users', 0):,}")
                print(f"   🛣️  Регулярных маршрутов: {metrics.get('regular_routes_count', 0):,}")
                print(f"   📊 Процент регулярных: {metrics.get('regular_routes_percentage', 0):.2f}%")
                print(f"   🎯 Средняя уверенность: {metrics.get('avg_confidence', 0):.3f}")
                
                # Проверка наличия карты
                map_file = Path(results_dir) / "routes_map.html"
                if map_file.exists():
                    print(f"   🗺️  Интерактивная карта: {map_file}")
                
                # Проверка наличия графиков
                charts_file = Path(results_dir) / "analysis_charts.png"
                if charts_file.exists():
                    print(f"   📊 Графики анализа: {charts_file}")
                
                return results_dir
    
    print("❌ Результаты не найдены")
    return None

def create_demo_data():
    """Создание демонстрационных данных"""
    print("\n🎬 Создание демонстрационных данных...")
    
    try:
        # Импорт и запуск создания тестовых данных
        import subprocess
        result = subprocess.run([sys.executable, "example_usage.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Тестовые данные созданы успешно")
            return True
        else:
            print(f"❌ Ошибка создания данных: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def process_demo_data():
    """Обработка демонстрационных данных"""
    print("\n⚙️  Обработка демонстрационных данных...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "main.py", "sample_data.zip", 
                               "--output_dir", "./demo_results"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Данные обработаны успешно")
            return True
        else:
            print(f"❌ Ошибка обработки: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def show_demo_results():
    """Показ результатов демонстрации"""
    print("\n🎯 Показ результатов демонстрации...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "simple_viewer.py", "./demo_results"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Результаты отображены успешно")
            return True
        else:
            print(f"❌ Ошибка отображения: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def show_key_features():
    """Показ ключевых особенностей"""
    print("\n" + "=" * 80)
    print("🎯 КЛЮЧЕВЫЕ ОСОБЕННОСТИ InDrive Regular MVP")
    print("=" * 80)
    
    features = [
        "✅ Автоматическая обработка GPS-данных",
        "✅ Поддержка множественных форматов (CSV, Parquet, JSON, GeoJSON)",
        "✅ Умная нормализация данных",
        "✅ Алгоритм детекции регулярных маршрутов",
        "✅ Интерактивная визуализация",
        "✅ Обработка больших объемов данных (1M+ записей)",
        "✅ Автоматическая оптимизация памяти",
        "✅ Детальное логирование",
        "✅ Экспорт результатов в различных форматах",
        "✅ Готовность к продакшену"
    ]
    
    for feature in features:
        print(f"  {feature}")
        time.sleep(0.3)
    
    print("\n" + "=" * 80)

def show_business_value():
    """Показ бизнес-ценности"""
    print("\n💼 БИЗНЕС-ЦЕННОСТЬ")
    print("=" * 50)
    
    value_points = [
        "🎯 Выявление повторяющихся паттернов движения",
        "📊 Анализ транспортных потоков",
        "🚗 Оптимизация маршрутов",
        "📈 Планирование ресурсов",
        "🔍 Анализ поведения пользователей",
        "📱 Предиктивная аналитика",
        "🌐 Масштабируемость для больших данных",
        "⚡ Быстрая обработка в реальном времени"
    ]
    
    for point in value_points:
        print(f"  {point}")
        time.sleep(0.3)
    
    print("\n" + "=" * 50)

def main():
    """Главная функция демонстрации"""
    print_header()
    
    # Проверка окружения
    if not check_environment():
        print("\n❌ Необходимо установить зависимости:")
        print("   pip install pandas numpy matplotlib seaborn")
        return
    
    # Показ существующих результатов
    existing_results = show_existing_results()
    
    if existing_results:
        print(f"\n🎉 Демонстрация готова!")
        print(f"📁 Результаты находятся в: {existing_results}")
        print(f"🗺️  Откройте файл routes_map.html в браузере для просмотра карты")
        print(f"📊 Файл analysis_charts.png содержит графики анализа")
    else:
        print("\n🎬 Создание демонстрационных данных...")
        
        # Создание тестовых данных
        if create_demo_data():
            # Обработка данных
            if process_demo_data():
                # Показ результатов
                show_demo_results()
                print(f"\n🎉 Демонстрация завершена!")
                print(f"📁 Результаты сохранены в: ./demo_results")
            else:
                print("❌ Не удалось обработать данные")
        else:
            print("❌ Не удалось создать тестовые данные")
    
    # Показ ключевых особенностей
    show_key_features()
    
    # Показ бизнес-ценности
    show_business_value()
    
    print("\n" + "=" * 80)
    print("🏆 InDrive Regular MVP готов к внедрению!")
    print("🚗 Делаем транспортные данные понятными!")
    print("=" * 80)

if __name__ == "__main__":
    main()
