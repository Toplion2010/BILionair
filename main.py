#!/usr/bin/env python3
"""
InDrive Regular MVP - Анализ регулярных маршрутов
"""

import os
import sys
import zipfile
import json
import logging
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Настройка логирования
def setup_logging(output_dir: str):
    """Настройка системы логирования"""
    log_dir = Path(output_dir) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "processing.log", encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

class DataProcessor:
    """Основной класс для обработки данных"""
    
    def __init__(self, zip_path: str, output_dir: str):
        self.zip_path = Path(zip_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = setup_logging(str(self.output_dir))
        
    def extract_archive(self) -> str:
        """Распаковка архива и поиск данных"""
        self.logger.info(f"Распаковка архива: {self.zip_path}")
        
        extract_dir = self.output_dir / "extracted_data"
        extract_dir.mkdir(exist_ok=True)
        
        with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # Поиск файлов данных
        data_files = []
        for ext in ['*.csv', '*.parquet', '*.json', '*.geojson']:
            data_files.extend(extract_dir.rglob(ext))
        
        # Также ищем файлы без расширения, которые могут быть CSV
        for file_path in extract_dir.rglob('*'):
            if file_path.is_file() and not file_path.suffix:
                # Проверяем, является ли файл текстовым
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        first_line = f.readline()
                        if ',' in first_line or '\t' in first_line:
                            data_files.append(file_path)
                            self.logger.info(f"Найден CSV файл без расширения: {file_path}")
                except:
                    pass
        
        self.logger.info(f"Найдено файлов данных: {len(data_files)}")
        for file in data_files:
            self.logger.info(f"  - {file}")
            
        return str(extract_dir)
    
    def load_and_normalize_data(self, data_dir: str) -> pd.DataFrame:
        """Загрузка и нормализация данных к единому формату"""
        self.logger.info("Загрузка и нормализация данных...")
        
        data_dir = Path(data_dir)
        all_data = []
        
        # Поиск файлов данных
        data_files = []
        for ext in ['*.csv', '*.parquet', '*.json', '*.geojson']:
            data_files.extend(data_dir.rglob(ext))
        
        # Также ищем файлы без расширения, которые могут быть CSV
        for file_path in data_dir.rglob('*'):
            if file_path.is_file() and not file_path.suffix:
                # Проверяем, является ли файл текстовым
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        first_line = f.readline()
                        if ',' in first_line or '\t' in first_line:
                            data_files.append(file_path)
                            self.logger.info(f"Найден CSV файл без расширения: {file_path}")
                except:
                    pass
        
        self.logger.info(f"Найдено файлов данных: {len(data_files)}")
        for file in data_files:
            self.logger.info(f"  - {file}")
        
        # Обработка найденных файлов данных
        for file_path in data_files:
            try:
                self.logger.info(f"Обработка файла: {file_path}")
                df = self._load_file(file_path)
                if df is not None and not df.empty:
                    self.logger.info(f"Файл {file_path.name} загружен, записей: {len(df)}")
                    normalized_df = self._normalize_dataframe(df, file_path.name)
                    if normalized_df is not None:
                        self.logger.info(f"Файл {file_path.name} нормализован, записей: {len(normalized_df)}")
                        all_data.append(normalized_df)
                    else:
                        self.logger.warning(f"Файл {file_path.name} не удалось нормализовать")
                else:
                    self.logger.warning(f"Файл {file_path.name} пустой или не загружен")
            except Exception as e:
                self.logger.error(f"Ошибка при обработке {file_path}: {e}")
                import traceback
                self.logger.error(traceback.format_exc())
        
        if not all_data:
            raise ValueError("Не удалось загрузить данные из архива")
        
        # Объединение всех данных
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            # Удаление дубликатов
            combined_df = combined_df.drop_duplicates(subset=['user_id', 'trip_id'], keep='first')
            self.logger.info(f"Объединено {len(all_data)} файлов, общее количество записей: {len(combined_df)}")
            return combined_df
        else:
            raise ValueError("Не удалось загрузить данные из архива")
    
    def _load_file(self, file_path: Path) -> Optional[pd.DataFrame]:
        """Загрузка файла в зависимости от расширения"""
        try:
            if file_path.suffix.lower() == '.csv' or (not file_path.suffix and self._is_csv_file(file_path)):
                # Для больших файлов читаем по частям
                if file_path.stat().st_size > 100 * 1024 * 1024:  # > 100MB
                    self.logger.info(f"Большой файл {file_path}, читаем по частям...")
                    return self._load_large_csv(file_path)
                else:
                    return pd.read_csv(file_path)
            elif file_path.suffix.lower() == '.parquet':
                return pd.read_parquet(file_path)
            elif file_path.suffix.lower() in ['.json', '.geojson']:
                return pd.read_json(file_path)
            else:
                return None
        except Exception as e:
            self.logger.error(f"Ошибка загрузки {file_path}: {e}")
            return None
    
    def _is_csv_file(self, file_path: Path) -> bool:
        """Проверка, является ли файл CSV"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                first_line = f.readline()
                return ',' in first_line or '\t' in first_line
        except:
            return False
    
    def _load_large_csv(self, file_path: Path, chunk_size: int = 10000) -> Optional[pd.DataFrame]:
        """Загрузка большого CSV файла по частям"""
        try:
            chunks = []
            for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                chunks.append(chunk)
                if len(chunks) >= 10:  # Ограничиваем количество чанков для тестирования
                    break
            return pd.concat(chunks, ignore_index=True)
        except Exception as e:
            self.logger.error(f"Ошибка загрузки большого файла {file_path}: {e}")
            return None
    
    def _normalize_dataframe(self, df: pd.DataFrame, filename: str) -> Optional[pd.DataFrame]:
        """Нормализация DataFrame к единому формату"""
        try:
            # Поиск колонок с координатами и временем
            lat_cols = [col for col in df.columns if any(keyword in col.lower() 
                       for keyword in ['lat', 'latitude', 'y', 'coord'])]
            lng_cols = [col for col in df.columns if any(keyword in col.lower() 
                       for keyword in ['lng', 'lon', 'longitude', 'x', 'coord'])]
            time_cols = [col for col in df.columns if any(keyword in col.lower() 
                        for keyword in ['time', 'date', 'timestamp', 'datetime'])]
            id_cols = [col for col in df.columns if any(keyword in col.lower() 
                      for keyword in ['id', 'user', 'trip', 'session'])]
            
            self.logger.info(f"Файл {filename}: lat_cols={lat_cols}, lng_cols={lng_cols}, time_cols={time_cols}, id_cols={id_cols}")
            
            # Если это point-level данные, нужно сегментировать по trip_id
            if len(df) > 1000 and any('lat' in col.lower() for col in df.columns) and not any('start' in col.lower() for col in df.columns):
                return self._segment_point_level_data(df, lat_cols, lng_cols, time_cols, id_cols)
            
            # Обработка trip-level данных
            return self._process_trip_level_data(df, lat_cols, lng_cols, time_cols, id_cols)
            
        except Exception as e:
            self.logger.error(f"Ошибка нормализации {filename}: {e}")
            return None
    
    def _segment_point_level_data(self, df: pd.DataFrame, lat_cols: List[str], 
                                 lng_cols: List[str], time_cols: List[str], 
                                 id_cols: List[str]) -> Optional[pd.DataFrame]:
        """Сегментация point-level данных по trip_id"""
        try:
            # Для данных без времени, создаем простую сегментацию
            if not time_cols:
                # Группируем по пользователю и создаем поездки по 10 точек
                trips = []
                for user_id, user_data in df.groupby(id_cols[0] if id_cols else 'randomized_id'):
                    user_data = user_data.reset_index(drop=True)
                    for i in range(0, len(user_data), 10):  # Каждые 10 точек = поездка
                        chunk = user_data.iloc[i:i+10]
                        if len(chunk) >= 2:
                            start_row = chunk.iloc[0]
                            end_row = chunk.iloc[-1]
                            
                            trip_data = {
                                'user_id': str(user_id),
                                'trip_id': f"{user_id}_{i//10}",
                                'start_lat': start_row[lat_cols[0]] if lat_cols else None,
                                'start_lng': start_row[lng_cols[0]] if lng_cols else None,
                                'end_lat': end_row[lat_cols[0]] if lat_cols else None,
                                'end_lng': end_row[lng_cols[0]] if lng_cols else None,
                                'start_time': None,
                                'end_time': None
                            }
                            trips.append(trip_data)
                
                return pd.DataFrame(trips)
            
            # Сортировка по времени
            df = df.sort_values(time_cols[0])
            
            # Создание trip_id на основе session_id или разрывов во времени
            df['trip_id'] = 0
            current_trip = 0
            
            time_col = time_cols[0]
            df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
            
            for i in range(1, len(df)):
                time_diff = (df.iloc[i][time_col] - df.iloc[i-1][time_col]).total_seconds() / 60
                if time_diff > 30:  # Разрыв более 30 минут
                    current_trip += 1
                df.iloc[i, df.columns.get_loc('trip_id')] = current_trip
            
            # Группировка по trip_id и создание start/end точек
            trips = []
            for trip_id, group in df.groupby('trip_id'):
                if len(group) < 2:
                    continue
                    
                start_row = group.iloc[0]
                end_row = group.iloc[-1]
                
                trip_data = {
                    'user_id': group.iloc[0].get(id_cols[0], f'user_{trip_id}') if id_cols else f'user_{trip_id}',
                    'trip_id': trip_id,
                    'start_lat': start_row[lat_cols[0]] if lat_cols else None,
                    'start_lng': start_row[lng_cols[0]] if lng_cols else None,
                    'end_lat': end_row[lat_cols[0]] if lat_cols else None,
                    'end_lng': end_row[lng_cols[0]] if lng_cols else None,
                    'start_time': start_row[time_cols[0]] if time_cols else None,
                    'end_time': end_row[time_cols[0]] if time_cols else None
                }
                trips.append(trip_data)
            
            return pd.DataFrame(trips)
            
        except Exception as e:
            self.logger.error(f"Ошибка сегментации point-level данных: {e}")
            return None
    
    def _process_trip_level_data(self, df: pd.DataFrame, lat_cols: List[str], 
                                lng_cols: List[str], time_cols: List[str], 
                                id_cols: List[str]) -> Optional[pd.DataFrame]:
        """Обработка trip-level данных"""
        try:
            result_df = pd.DataFrame()
            
            # Маппинг колонок
            result_df['user_id'] = df[id_cols[0]] if id_cols else range(len(df))
            result_df['trip_id'] = df.get('trip_id', range(len(df)))
            
            if lat_cols and lng_cols:
                # Поиск start/end координат
                if any('start' in col.lower() for col in lat_cols):
                    start_lat_col = [col for col in lat_cols if 'start' in col.lower()][0]
                    start_lng_col = [col for col in lng_cols if 'start' in col.lower()][0]
                else:
                    start_lat_col = lat_cols[0]
                    start_lng_col = lng_cols[0]
                
                if any('end' in col.lower() for col in lat_cols):
                    end_lat_col = [col for col in lat_cols if 'end' in col.lower()][0]
                    end_lng_col = [col for col in lng_cols if 'end' in col.lower()][0]
                else:
                    end_lat_col = lat_cols[-1] if len(lat_cols) > 1 else lat_cols[0]
                    end_lng_col = lng_cols[-1] if len(lng_cols) > 1 else lng_cols[0]
                
                result_df['start_lat'] = df[start_lat_col]
                result_df['start_lng'] = df[start_lng_col]
                result_df['end_lat'] = df[end_lat_col]
                result_df['end_lng'] = df[end_lng_col]
            
            if time_cols:
                if any('start' in col.lower() for col in time_cols):
                    start_time_col = [col for col in time_cols if 'start' in col.lower()][0]
                    end_time_col = [col for col in time_cols if 'end' in col.lower()][0]
                else:
                    start_time_col = time_cols[0]
                    end_time_col = time_cols[-1] if len(time_cols) > 1 else time_cols[0]
                
                result_df['start_time'] = pd.to_datetime(df[start_time_col], errors='coerce')
                result_df['end_time'] = pd.to_datetime(df[end_time_col], errors='coerce')
            
            return result_df
            
        except Exception as e:
            self.logger.error(f"Ошибка обработки trip-level данных: {e}")
            return None

class RegularRouteDetector:
    """Детектор регулярных маршрутов"""
    
    def __init__(self, logger):
        self.logger = logger
        
    def detect_regular_routes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Обнаружение регулярных маршрутов"""
        self.logger.info("Начало обнаружения регулярных маршрутов...")
        
        # Очистка данных
        df = df.dropna(subset=['start_lat', 'start_lng', 'end_lat', 'end_lng'])
        
        # Округление координат до 3 знаков (≈100м)
        df['start_lat_rounded'] = df['start_lat'].round(3)
        df['start_lng_rounded'] = df['start_lng'].round(3)
        df['end_lat_rounded'] = df['end_lat'].round(3)
        df['end_lng_rounded'] = df['end_lng'].round(3)
        
        # Создание маршрута как комбинации start и end точек
        df['route'] = df.apply(lambda x: f"{x['start_lat_rounded']},{x['start_lng_rounded']}->{x['end_lat_rounded']},{x['end_lng_rounded']}", axis=1)
        
        # Бин времени 30 минут
        if 'start_time' in df.columns and not df['start_time'].isna().all():
            try:
                df['time_bin'] = df['start_time'].dt.floor('30T')
            except:
                df['time_bin'] = None
        else:
            df['time_bin'] = None
        
        # Группировка по пользователю и маршруту
        regular_routes = []
        
        for user_id, user_data in df.groupby('user_id'):
            for route, route_data in user_data.groupby('route'):
                # Подсчет уникальных дней
                if 'start_time' in route_data.columns and not route_data['start_time'].isna().all():
                    try:
                        unique_days = route_data['start_time'].dt.date.nunique()
                    except:
                        unique_days = len(route_data)
                else:
                    unique_days = len(route_data)
                
                # Определение минимального количества дней
                min_days = 2 if len(df) > 1000 else 1
                
                if unique_days >= min_days:
                    # Извлечение координат из маршрута
                    start_coords, end_coords = route.split('->')
                    start_lat, start_lng = map(float, start_coords.split(','))
                    end_lat, end_lng = map(float, end_coords.split(','))
                    
                    # Анализ времени
                    if 'start_time' in route_data.columns and not route_data['start_time'].isna().all():
                        time_analysis = self._analyze_time_patterns(route_data)
                    else:
                        time_analysis = {'avg_duration': None, 'time_variance': None, 'most_common_hour': None}
                    
                    regular_routes.append({
                        'user_id': user_id,
                        'route_id': f"{user_id}_{route}",
                        'start_lat': start_lat,
                        'start_lng': start_lng,
                        'end_lat': end_lat,
                        'end_lng': end_lng,
                        'frequency': len(route_data),
                        'unique_days': unique_days,
                        'confidence': min(unique_days / 7, 1.0),  # Уверенность от 0 до 1
                        'avg_duration': time_analysis['avg_duration'],
                        'time_variance': time_analysis['time_variance'],
                        'most_common_hour': time_analysis['most_common_hour'],
                        'first_seen': route_data['start_time'].min() if 'start_time' in route_data.columns and not route_data['start_time'].isna().all() else None,
                        'last_seen': route_data['start_time'].max() if 'start_time' in route_data.columns and not route_data['start_time'].isna().all() else None
                    })
        
        regular_df = pd.DataFrame(regular_routes)
        self.logger.info(f"Найдено {len(regular_df)} регулярных маршрутов")
        
        if len(regular_df) > 0:
            return regular_df.sort_values('confidence', ascending=False)
        else:
            # Создаем пустой DataFrame с правильными колонками
            return pd.DataFrame(columns=['user_id', 'route_id', 'start_lat', 'start_lng', 'end_lat', 'end_lng', 
                                       'frequency', 'unique_days', 'confidence', 'avg_duration', 'time_variance', 
                                       'most_common_hour', 'first_seen', 'last_seen'])
    
    def _analyze_time_patterns(self, route_data: pd.DataFrame) -> Dict[str, Any]:
        """Анализ временных паттернов маршрута"""
        try:
            if 'start_time' in route_data.columns and 'end_time' in route_data.columns:
                # Проверяем, что колонки времени не пустые
                if not route_data['start_time'].isna().all() and not route_data['end_time'].isna().all():
                    try:
                        durations = (route_data['end_time'] - route_data['start_time']).dt.total_seconds() / 60
                        avg_duration = durations.mean()
                        time_variance = durations.var()
                        most_common_hour = route_data['start_time'].dt.hour.mode().iloc[0] if not route_data['start_time'].dt.hour.mode().empty else None
                    except:
                        avg_duration = None
                        time_variance = None
                        most_common_hour = None
                else:
                    avg_duration = None
                    time_variance = None
                    most_common_hour = None
            else:
                avg_duration = None
                time_variance = None
                most_common_hour = None
            
            return {
                'avg_duration': avg_duration,
                'time_variance': time_variance,
                'most_common_hour': most_common_hour
            }
        except Exception as e:
            self.logger.error(f"Ошибка анализа временных паттернов: {e}")
            return {'avg_duration': None, 'time_variance': None, 'most_common_hour': None}

class ResultsSaver:
    """Сохранение результатов"""
    
    def __init__(self, output_dir: str, logger):
        self.output_dir = Path(output_dir)
        self.logger = logger
        
    def save_results(self, regular_routes: pd.DataFrame, unified_trips: pd.DataFrame, 
                    metrics: Dict[str, Any]):
        """Сохранение всех результатов"""
        self.logger.info("Сохранение результатов...")
        
        # Сохранение регулярных маршрутов
        regular_routes.to_csv(self.output_dir / "regular_routes.csv", index=False)
        regular_routes.to_json(self.output_dir / "regular_routes.json", orient='records', indent=2)
        
        # Сохранение выборки унифицированных поездок
        sample_trips = unified_trips.sample(min(1000, len(unified_trips)))
        sample_trips.to_csv(self.output_dir / "unified_trips_sample.csv", index=False)
        
        # Сохранение метрик
        with open(self.output_dir / "metrics.json", 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False, default=str)
        
        self.logger.info("Результаты сохранены успешно")

def calculate_metrics(df: pd.DataFrame, regular_routes: pd.DataFrame) -> Dict[str, Any]:
    """Расчет метрик"""
    metrics = {
        'total_trips': len(df),
        'unique_users': df['user_id'].nunique(),
        'regular_routes_count': len(regular_routes),
        'regular_routes_percentage': len(regular_routes) / len(df) * 100 if len(df) > 0 else 0,
        'avg_confidence': regular_routes['confidence'].mean() if len(regular_routes) > 0 and 'confidence' in regular_routes.columns else 0,
        'most_frequent_route': regular_routes.loc[regular_routes['frequency'].idxmax(), 'route_id'] if len(regular_routes) > 0 and 'frequency' in regular_routes.columns else None,
        'processing_timestamp': datetime.now().isoformat()
    }
    return metrics

def main():
    """Основная функция"""
    parser = argparse.ArgumentParser(description='InDrive Regular MVP - Анализ регулярных маршрутов')
    parser.add_argument('zip_path', help='Путь к ZIP архиву с данными')
    parser.add_argument('--output_dir', default='./indrive_regular_outputs', 
                       help='Директория для сохранения результатов')
    
    args = parser.parse_args()
    
    try:
        # Инициализация процессора
        processor = DataProcessor(args.zip_path, args.output_dir)
        
        # Распаковка архива
        data_dir = processor.extract_archive()
        
        # Загрузка и нормализация данных
        unified_trips = processor.load_and_normalize_data(data_dir)
        
        # Обнаружение регулярных маршрутов
        detector = RegularRouteDetector(processor.logger)
        regular_routes = detector.detect_regular_routes(unified_trips)
        
        # Расчет метрик
        metrics = calculate_metrics(unified_trips, regular_routes)
        
        # Сохранение результатов
        saver = ResultsSaver(args.output_dir, processor.logger)
        saver.save_results(regular_routes, unified_trips, metrics)
        
        processor.logger.info("Обработка завершена успешно!")
        processor.logger.info(f"Результаты сохранены в: {args.output_dir}")
        
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
