#!/usr/bin/env python3
"""
Пример использования InDrive Regular MVP
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import zipfile
import os
from pathlib import Path

def create_sample_data():
    """Создание тестовых данных для демонстрации"""
    print("📊 Создание тестовых данных...")
    
    # Параметры данных
    n_users = 50
    n_trips_per_user = 100
    base_date = datetime(2024, 1, 1)
    
    # Создание регулярных маршрутов (паттерны)
    regular_patterns = [
        {
            'name': 'Дом-Работа',
            'start_lat': 43.2220, 'start_lng': 76.8512,  # Алматы центр
            'end_lat': 43.2389, 'end_lng': 76.8897,      # Алматы юг
            'hour_range': (8, 9),  # Утренние поездки
            'frequency': 0.3  # 30% поездок пользователя
        },
        {
            'name': 'Работа-Дом',
            'start_lat': 43.2389, 'start_lng': 76.8897,
            'end_lat': 43.2220, 'end_lng': 76.8512,
            'hour_range': (18, 19),  # Вечерние поездки
            'frequency': 0.25
        },
        {
            'name': 'Дом-Торговый центр',
            'start_lat': 43.2220, 'start_lng': 76.8512,
            'end_lat': 43.2500, 'end_lng': 76.9200,
            'hour_range': (19, 21),  # Вечерние поездки
            'frequency': 0.15
        }
    ]
    
    all_trips = []
    
    for user_id in range(n_users):
        user_trips = []
        
        # Создание регулярных поездок
        for pattern in regular_patterns:
            n_pattern_trips = int(n_trips_per_user * pattern['frequency'])
            
            for i in range(n_pattern_trips):
                # Случайная дата в течение месяца
                random_days = np.random.randint(0, 30)
                trip_date = base_date + timedelta(days=random_days)
                
                # Случайное время в диапазоне
                hour = np.random.randint(pattern['hour_range'][0], pattern['hour_range'][1])
                minute = np.random.randint(0, 60)
                trip_time = trip_date.replace(hour=hour, minute=minute)
                
                # Добавление небольшого шума к координатам
                noise_lat = np.random.normal(0, 0.001)  # ~100м шум
                noise_lng = np.random.normal(0, 0.001)
                
                trip = {
                    'user_id': f'user_{user_id:03d}',
                    'trip_id': f'trip_{user_id:03d}_{i:04d}',
                    'start_lat': pattern['start_lat'] + noise_lat,
                    'start_lng': pattern['start_lng'] + noise_lng,
                    'end_lat': pattern['end_lat'] + noise_lat,
                    'end_lng': pattern['end_lng'] + noise_lng,
                    'start_time': trip_time,
                    'end_time': trip_time + timedelta(minutes=np.random.randint(15, 45))
                }
                user_trips.append(trip)
        
        # Создание случайных поездок
        n_random_trips = n_trips_per_user - len(user_trips)
        for i in range(n_random_trips):
            random_days = np.random.randint(0, 30)
            trip_date = base_date + timedelta(days=random_days)
            hour = np.random.randint(6, 23)
            minute = np.random.randint(0, 60)
            trip_time = trip_date.replace(hour=hour, minute=minute)
            
            # Случайные координаты в Алматы
            start_lat = 43.2 + np.random.uniform(-0.1, 0.1)
            start_lng = 76.8 + np.random.uniform(-0.1, 0.1)
            end_lat = 43.2 + np.random.uniform(-0.1, 0.1)
            end_lng = 76.8 + np.random.uniform(-0.1, 0.1)
            
            trip = {
                'user_id': f'user_{user_id:03d}',
                'trip_id': f'trip_{user_id:03d}_{len(user_trips) + i:04d}',
                'start_lat': start_lat,
                'start_lng': start_lng,
                'end_lat': end_lat,
                'end_lng': end_lng,
                'start_time': trip_time,
                'end_time': trip_time + timedelta(minutes=np.random.randint(10, 60))
            }
            user_trips.append(trip)
        
        all_trips.extend(user_trips)
    
    # Создание DataFrame
    df = pd.DataFrame(all_trips)
    
    # Сортировка по времени
    df = df.sort_values('start_time').reset_index(drop=True)
    
    print(f"✅ Создано {len(df)} поездок для {n_users} пользователей")
    return df

def create_zip_archive(df, filename="sample_data.zip"):
    """Создание ZIP архива с тестовыми данными"""
    print(f"📦 Создание архива {filename}...")
    
    # Создание временной директории
    temp_dir = Path("temp_data")
    temp_dir.mkdir(exist_ok=True)
    
    # Сохранение в разных форматах
    df.to_csv(temp_dir / "trips.csv", index=False)
    df.to_parquet(temp_dir / "trips.parquet", index=False)
    df.to_json(temp_dir / "trips.json", orient='records', indent=2, date_format='iso')
    
    # Создание GeoJSON
    geojson_data = {
        "type": "FeatureCollection",
        "features": []
    }
    
    for _, row in df.iterrows():
        feature = {
            "type": "Feature",
            "properties": {
                "user_id": row['user_id'],
                "trip_id": row['trip_id'],
                "start_time": row['start_time'].isoformat(),
                "end_time": row['end_time'].isoformat()
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [row['start_lng'], row['start_lat']],
                    [row['end_lng'], row['end_lat']]
                ]
            }
        }
        geojson_data["features"].append(feature)
    
    import json
    with open(temp_dir / "trips.geojson", 'w', encoding='utf-8') as f:
        json.dump(geojson_data, f, indent=2, ensure_ascii=False)
    
    # Создание ZIP архива
    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in temp_dir.rglob('*'):
            if file_path.is_file():
                zipf.write(file_path, file_path.name)
    
    # Удаление временной директории
    import shutil
    shutil.rmtree(temp_dir)
    
    print(f"✅ Архив создан: {filename}")
    return filename

def main():
    """Главная функция для создания тестовых данных"""
    print("🚗 InDrive Regular MVP - Создание тестовых данных")
    print("=" * 60)
    
    # Создание тестовых данных
    df = create_sample_data()
    
    # Создание ZIP архива
    zip_filename = create_zip_archive(df)
    
    print("\n📊 Статистика тестовых данных:")
    print(f"  - Всего поездок: {len(df):,}")
    print(f"  - Уникальных пользователей: {df['user_id'].nunique()}")
    print(f"  - Период данных: {df['start_time'].min()} - {df['start_time'].max()}")
    print(f"  - Географический охват: {df['start_lat'].min():.4f} - {df['start_lat'].max():.4f} (широта)")
    print(f"  - Географический охват: {df['start_lng'].min():.4f} - {df['start_lng'].max():.4f} (долгота)")
    
    print(f"\n🚀 Для запуска анализа выполните:")
    print(f"  python run.py {zip_filename}")
    
    print(f"\n📁 Или только веб-интерфейс:")
    print(f"  python run.py --ui")

if __name__ == "__main__":
    main()
