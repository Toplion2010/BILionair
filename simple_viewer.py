#!/usr/bin/env python3
"""
Упрощенный просмотрщик результатов InDrive Regular MVP
Работает без Streamlit, используя только основные библиотеки
"""

import pandas as pd
import json
import webbrowser
import os
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

class SimpleResultsViewer:
    """Простой просмотрщик результатов"""
    
    def __init__(self, results_dir="./test_results_new"):
        self.results_dir = Path(results_dir)
        self.regular_routes = None
        self.metrics = None
        self.unified_trips = None
        
    def load_data(self):
        """Загрузка данных из результатов"""
        try:
            # Загрузка регулярных маршрутов
            routes_file = self.results_dir / "regular_routes.csv"
            if routes_file.exists():
                self.regular_routes = pd.read_csv(routes_file)
                print(f"✅ Загружено {len(self.regular_routes)} регулярных маршрутов")
            
            # Загрузка метрик
            metrics_file = self.results_dir / "metrics.json"
            if metrics_file.exists():
                with open(metrics_file, 'r', encoding='utf-8') as f:
                    self.metrics = json.load(f)
                print("✅ Загружены метрики")
            
            # Загрузка поездок
            trips_file = self.results_dir / "unified_trips_sample.csv"
            if trips_file.exists():
                self.unified_trips = pd.read_csv(trips_file)
                print(f"✅ Загружено {len(self.unified_trips)} поездок")
                
            return True
            
        except Exception as e:
            print(f"❌ Ошибка загрузки данных: {e}")
            return False
    
    def show_metrics(self):
        """Отображение метрик"""
        if not self.metrics:
            print("❌ Метрики не загружены")
            return
            
        print("\n" + "="*60)
        print("📊 ОБЩАЯ СТАТИСТИКА")
        print("="*60)
        print(f"Всего поездок: {self.metrics.get('total_trips', 0):,}")
        print(f"Уникальных пользователей: {self.metrics.get('unique_users', 0):,}")
        print(f"Регулярных маршрутов: {self.metrics.get('regular_routes_count', 0):,}")
        print(f"Процент регулярных: {self.metrics.get('regular_routes_percentage', 0):.2f}%")
        print(f"Средняя уверенность: {self.metrics.get('avg_confidence', 0):.3f}")
        print(f"Самый частый маршрут: {self.metrics.get('most_frequent_route', 'N/A')}")
        print(f"Время обработки: {self.metrics.get('processing_timestamp', 'N/A')}")
    
    def show_top_routes(self, n=10):
        """Отображение топ маршрутов"""
        if self.regular_routes is None or len(self.regular_routes) == 0:
            print("❌ Нет данных о регулярных маршрутах")
            return
            
        print(f"\n{'='*60}")
        print(f"🏆 ТОП-{n} РЕГУЛЯРНЫХ МАРШРУТОВ")
        print("="*60)
        
        top_routes = self.regular_routes.nlargest(n, 'frequency')
        
        for i, (_, route) in enumerate(top_routes.iterrows(), 1):
            print(f"{i:2d}. {route['route_id']}")
            print(f"    Пользователь: {route['user_id']}")
            print(f"    Частота: {route['frequency']}")
            print(f"    Уверенность: {route['confidence']:.3f}")
            print(f"    Уникальных дней: {route['unique_days']}")
            print(f"    Координаты: ({route['start_lat']:.3f}, {route['start_lng']:.3f}) -> ({route['end_lat']:.3f}, {route['end_lng']:.3f})")
            print()
    
    def create_simple_map_html(self):
        """Создание простой HTML карты"""
        if self.regular_routes is None or len(self.regular_routes) == 0:
            print("❌ Нет данных для создания карты")
            return
            
        # Создание HTML карты
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>InDrive Regular - Карта маршрутов</title>
    <meta charset="utf-8">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; }}
        #map {{ height: 600px; width: 100%; border: 1px solid #ccc; }}
        .info {{ background: #f0f2f6; padding: 15px; margin-bottom: 20px; border-radius: 5px; }}
        .route-info {{ background: white; padding: 10px; margin: 5px 0; border-radius: 3px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
    </style>
</head>
<body>
    <h1>🚗 InDrive Regular - Карта регулярных маршрутов</h1>
    
    <div class="info">
        <h3>📊 Статистика</h3>
        <p><strong>Всего маршрутов:</strong> {len(self.regular_routes)}</p>
        <p><strong>Уникальных пользователей:</strong> {self.regular_routes['user_id'].nunique()}</p>
        <p><strong>Средняя уверенность:</strong> {self.regular_routes['confidence'].mean():.3f}</p>
    </div>
    
    <div id="map"></div>
    
    <div class="info">
        <h3>🛣️ Детали маршрутов</h3>
        {self._generate_route_details()}
    </div>
    
    <script>
        // Создание карты
        var map = L.map('map').setView([{self.regular_routes['start_lat'].mean():.6f}, {self.regular_routes['start_lng'].mean():.6f}], 12);
        
        // Добавление слоя карты
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '© OpenStreetMap contributors'
        }}).addTo(map);
        
        // Добавление маршрутов
        var routes = {self._generate_js_routes()};
        
        routes.forEach(function(route) {{
            // Цвет в зависимости от уверенности
            var color = route.confidence > 0.7 ? 'red' : route.confidence > 0.4 ? 'orange' : 'blue';
            
            // Маркер начала
            L.marker([route.start_lat, route.start_lng], {{
                icon: L.divIcon({{
                    className: 'custom-div-icon',
                    html: '<div style="background-color:' + color + '; width: 10px; height: 10px; border-radius: 50%; border: 2px solid white;"></div>',
                    iconSize: [14, 14]
                }})
            }}).addTo(map).bindPopup(`
                <b>Начало маршрута</b><br>
                Пользователь: ${{route.user_id}}<br>
                Частота: ${{route.frequency}}<br>
                Уверенность: ${{route.confidence.toFixed(3)}}
            `);
            
            // Маркер конца
            L.marker([route.end_lat, route.end_lng], {{
                icon: L.divIcon({{
                    className: 'custom-div-icon',
                    html: '<div style="background-color:' + color + '; width: 10px; height: 10px; border-radius: 50%; border: 2px solid white;"></div>',
                    iconSize: [14, 14]
                }})
            }}).addTo(map).bindPopup(`
                <b>Конец маршрута</b><br>
                Пользователь: ${{route.user_id}}<br>
                Частота: ${{route.frequency}}<br>
                Уверенность: ${{route.confidence.toFixed(3)}}
            `);
            
            // Линия маршрута
            L.polyline([
                [route.start_lat, route.start_lng],
                [route.end_lat, route.end_lng]
            ], {{
                color: color,
                weight: 3,
                opacity: 0.7
            }}).addTo(map);
        }});
    </script>
</body>
</html>
        """
        
        # Сохранение HTML файла
        html_file = self.results_dir / "routes_map.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ HTML карта создана: {html_file}")
        return html_file
    
    def _generate_route_details(self):
        """Генерация деталей маршрутов для HTML"""
        details = ""
        for _, route in self.regular_routes.head(20).iterrows():
            details += f"""
            <div class="route-info">
                <strong>{route['route_id']}</strong><br>
                Пользователь: {route['user_id']} | 
                Частота: {route['frequency']} | 
                Уверенность: {route['confidence']:.3f}<br>
                Координаты: ({route['start_lat']:.3f}, {route['start_lng']:.3f}) → ({route['end_lat']:.3f}, {route['end_lng']:.3f})
            </div>
            """
        return details
    
    def _generate_js_routes(self):
        """Генерация JavaScript данных маршрутов"""
        routes_data = []
        for _, route in self.regular_routes.iterrows():
            routes_data.append({
                'user_id': route['user_id'],
                'route_id': route['route_id'],
                'start_lat': float(route['start_lat']),
                'start_lng': float(route['start_lng']),
                'end_lat': float(route['end_lat']),
                'end_lng': float(route['end_lng']),
                'frequency': int(route['frequency']),
                'confidence': float(route['confidence'])
            })
        return routes_data
    
    def create_charts(self):
        """Создание графиков"""
        if self.regular_routes is None or len(self.regular_routes) == 0:
            print("❌ Нет данных для создания графиков")
            return
            
        try:
            # Настройка стиля
            plt.style.use('default')
            sns.set_palette("husl")
            
            # Создание фигуры с подграфиками
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('InDrive Regular - Анализ маршрутов', fontsize=16, fontweight='bold')
            
            # 1. Распределение по уверенности
            axes[0, 0].hist(self.regular_routes['confidence'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
            axes[0, 0].set_title('Распределение по уверенности')
            axes[0, 0].set_xlabel('Уверенность')
            axes[0, 0].set_ylabel('Количество маршрутов')
            axes[0, 0].grid(True, alpha=0.3)
            
            # 2. Распределение по частоте
            axes[0, 1].hist(self.regular_routes['frequency'], bins=20, alpha=0.7, color='lightgreen', edgecolor='black')
            axes[0, 1].set_title('Распределение по частоте')
            axes[0, 1].set_xlabel('Частота')
            axes[0, 1].set_ylabel('Количество маршрутов')
            axes[0, 1].grid(True, alpha=0.3)
            
            # 3. Уверенность vs Частота
            scatter = axes[1, 0].scatter(self.regular_routes['frequency'], self.regular_routes['confidence'], 
                                       alpha=0.6, c=self.regular_routes['unique_days'], cmap='viridis')
            axes[1, 0].set_title('Уверенность vs Частота')
            axes[1, 0].set_xlabel('Частота')
            axes[1, 0].set_ylabel('Уверенность')
            axes[1, 0].grid(True, alpha=0.3)
            plt.colorbar(scatter, ax=axes[1, 0], label='Уникальные дни')
            
            # 4. Топ пользователей по количеству маршрутов
            user_counts = self.regular_routes['user_id'].value_counts().head(10)
            axes[1, 1].bar(range(len(user_counts)), user_counts.values, color='coral', alpha=0.7)
            axes[1, 1].set_title('Топ-10 пользователей по количеству маршрутов')
            axes[1, 1].set_xlabel('Пользователи')
            axes[1, 1].set_ylabel('Количество маршрутов')
            axes[1, 1].set_xticks(range(len(user_counts)))
            axes[1, 1].set_xticklabels([f"User {i+1}" for i in range(len(user_counts))], rotation=45)
            axes[1, 1].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            # Сохранение графика
            chart_file = self.results_dir / "analysis_charts.png"
            plt.savefig(chart_file, dpi=300, bbox_inches='tight')
            print(f"✅ Графики сохранены: {chart_file}")
            
            # Показ графика
            plt.show()
            
        except Exception as e:
            print(f"❌ Ошибка создания графиков: {e}")
    
    def run(self):
        """Запуск просмотрщика"""
        print("🚗 InDrive Regular MVP - Простой просмотрщик результатов")
        print("="*60)
        
        # Загрузка данных
        if not self.load_data():
            return
        
        # Отображение метрик
        self.show_metrics()
        
        # Отображение топ маршрутов
        self.show_top_routes(10)
        
        # Создание карты
        html_file = self.create_simple_map_html()
        if html_file:
            print(f"\n🌐 Открытие карты в браузере...")
            webbrowser.open(f"file://{html_file.absolute()}")
        
        # Создание графиков
        print(f"\n📊 Создание графиков...")
        self.create_charts()
        
        print(f"\n✅ Анализ завершен!")
        print(f"📁 Результаты сохранены в: {self.results_dir}")

def main():
    """Главная функция"""
    import sys
    
    # Определение директории с результатами
    if len(sys.argv) > 1:
        results_dir = sys.argv[1]
    else:
        results_dir = "./test_results_new"
    
    # Запуск просмотрщика
    viewer = SimpleResultsViewer(results_dir)
    viewer.run()

if __name__ == "__main__":
    main()
