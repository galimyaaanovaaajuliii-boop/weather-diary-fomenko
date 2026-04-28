"""
Модуль для управления записями о погоде
Содержит логику работы с данными и JSON с полной валидацией
Автор: Фоменко Надежда Петровна
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Tuple

class WeatherRecord:
    """Класс для представления записи о погоде"""
    
    def __init__(self, date: str, temperature: float, description: str, precipitation: bool):
        self.date = date
        self.temperature = temperature
        self.description = description.strip()
        self.precipitation = precipitation
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        """Преобразует запись в словарь для JSON"""
        return {
            'date': self.date,
            'temperature': self.temperature,
            'description': self.description,
            'precipitation': self.precipitation,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Создаёт запись из словаря"""
        record = cls(
            data['date'], 
            data['temperature'], 
            data['description'], 
            data['precipitation']
        )
        record.created_at = data.get('created_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return record


class WeatherManager:
    """Класс для управления дневником погоды"""
    
    # Константы для валидации
    MIN_TEMPERATURE = -60
    MAX_TEMPERATURE = 60
    MAX_DESCRIPTION_LENGTH = 200
    
    def __init__(self, filename: str = "weather.json"):
        self.filename = filename
        self.records: List[WeatherRecord] = []
        self.load_records()
    
    def validate_date(self, date: str) -> Tuple[bool, str]:
        """
        Проверяет корректность даты
        
        Returns:
            Tuple[bool, str]: (валидность, сообщение об ошибке)
        """
        if not date or not date.strip():
            return False, "Дата не может быть пустой!"
        
        # Проверка формата ГГГГ-ММ-ДД
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, date):
            return False, "Неверный формат даты! Используйте ГГГГ-ММ-ДД (например, 2024-06-15)"
        
        # Проверка корректности даты (существует ли такой день)
        try:
            year, month, day = map(int, date.split('-'))
            datetime(year, month, day)
            return True, ""
        except ValueError:
            return False, "Неверная дата! Проверьте год, месяц и день."
    
    def validate_temperature(self, temperature: float) -> Tuple[bool, str]:
        """
        Проверяет корректность температуры
        
        Returns:
            Tuple[bool, str]: (валидность, сообщение об ошибке)
        """
        if not isinstance(temperature, (int, float)):
            return False, "Температура должна быть числом!"
        
        if temperature < self.MIN_TEMPERATURE or temperature > self.MAX_TEMPERATURE:
            return False, f"Температура должна быть в диапазоне от {self.MIN_TEMPERATURE}°C до {self.MAX_TEMPERATURE}°C!"
        
        return True, ""
    
    def validate_description(self, description: str) -> Tuple[bool, str]:
        """
        Проверяет корректность описания
        
        Returns:
            Tuple[bool, str]: (валидность, сообщение об ошибке)
        """
        if not description or not description.strip():
            return False, "Описание погоды не может быть пустым!"
        
        if len(description) > self.MAX_DESCRIPTION_LENGTH:
            return False, f"Описание не должно превышать {self.MAX_DESCRIPTION_LENGTH} символов!"
        
        return True, ""
    
    def validate_record(self, date: str, temperature: float, description: str) -> Tuple[bool, str]:
        """
        Полная валидация записи о погоде
        
        Returns:
            Tuple[bool, str]: (валидность, сообщение об ошибке)
        """
        # Проверка даты
        is_valid, error_msg = self.validate_date(date)
        if not is_valid:
            return False, error_msg
        
        # Проверка температуры
        is_valid, error_msg = self.validate_temperature(temperature)
        if not is_valid:
            return False, error_msg
        
        # Проверка описания
        is_valid, error_msg = self.validate_description(description)
        if not is_valid:
            return False, error_msg
        
        return True, ""
    
    def add_record(self, date: str, temperature: float, description: str, precipitation: bool) -> Tuple[bool, str]:
        """
        Добавляет новую запись о погоде с полной валидацией
        
        Returns:
            Tuple[bool, str]: (успех, сообщение)
        """
        # Валидация входных данных
        is_valid, error_msg = self.validate_record(date, temperature, description)
        if not is_valid:
            return False, error_msg
        
        # Проверка на дубликат (одна запись на день)
        for record in self.records:
            if record.date == date:
                return False, f"Запись за дату {date} уже существует!"
        
        # Создание и добавление записи
        record = WeatherRecord(date, temperature, description, precipitation)
        self.records.append(record)
        # Сортируем по дате (новые сверху)
        self.records.sort(key=lambda x: x.date, reverse=True)
        
        # Сохраняем в файл
        if not self.save_records():
            return False, "Ошибка при сохранении данных!"
        
        return True, "Запись успешно добавлена!"
    
    def remove_record(self, index: int) -> Tuple[bool, str]:
        """Удаляет запись по индексу"""
        if 0 <= index < len(self.records):
            deleted_date = self.records[index].date
            del self.records[index]
            if self.save_records():
                return True, f"Запись за {deleted_date} удалена!"
            return False, "Ошибка при сохранении после удаления!"
        return False, "Запись не найдена!"
    
    def get_records(self) -> List[WeatherRecord]:
        """Возвращает список всех записей"""
        return self.records.copy()
    
    def filter_by_date(self, date: str) -> List[WeatherRecord]:
        """Фильтрует записи по точной дате"""
        if not date or date == "Все даты":
            return self.get_records()
        return [record for record in self.records if record.date == date]
    
    def filter_by_temperature(self, min_temp: float) -> List[WeatherRecord]:
        """Фильтрует записи по минимальной температуре"""
        if min_temp is None:
            return self.get_records()
        return [record for record in self.records if record.temperature >= min_temp]
    
    def get_unique_dates(self) -> List[str]:
        """Возвращает список уникальных дат"""
        dates = sorted(set(record.date for record in self.records), reverse=True)
        return dates
    
    def save_records(self) -> bool:
        """Сохраняет записи в JSON файл с обработкой ошибок"""
        try:
            data = [record.to_dict() for record in self.records]
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except PermissionError:
            print(f"Ошибка: Нет прав для записи в файл {self.filename}")
            return False
        except Exception as e:
            print(f"Ошибка при сохранении: {e}")
            return False
    
    def load_records(self):
        """Загружает записи из JSON файла с обработкой ошибок"""
        if not os.path.exists(self.filename):
            self.records = []
            self.add_example_data()
            return
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Валидация загруженных данных
            self.records = []
            for item in data:
                try:
                    if all(k in item for k in ['date', 'temperature', 'description', 'precipitation']):
                        record = WeatherRecord.from_dict(item)
                        self.records.append(record)
                except Exception as e:
                    print(f"Пропущена некорректная запись: {e}")
            
            self.records.sort(key=lambda x: x.date, reverse=True)
        except json.JSONDecodeError:
            print(f"Ошибка: Файл {self.filename} повреждён. Создаётся новый файл.")
            self.records = []
            self.add_example_data()
        except Exception as e:
            print(f"Ошибка при загрузке: {e}")
            self.records = []
            self.add_example_data()
    
    def add_example_data(self):
        """Добавляет примеры записей для демонстрации"""
        example_records = [
            ("2024-06-01", 22.5, "Солнечно, легкий ветерок", False),
            ("2024-06-02", 18.0, "Пасмурно, прохладно", False),
            ("2024-06-03", 15.5, "Дождь, сильный ветер", True),
            ("2024-06-04", 20.0, "Переменная облачность", False),
            ("2024-06-05", 12.0, "Ливень с грозой", True),
            ("2024-06-06", 25.0, "Жарко, солнечно", False),
            ("2024-06-07", 19.5, "Облачно, без осадков", False),
            ("2024-06-08", 21.0, "Тепло, небольшая облачность", False),
            ("2024-06-09", 16.0, "Морось, сыро", True),
            ("2024-06-10", 24.0, "Солнечно, отличная погода", False),
        ]
        for date, temp, desc, precip in example_records:
            self.add_record(date, temp, desc, precip)
    
    def clear_all_records(self):
        """Очищает все записи (для тестирования)"""
        self.records = []
        self.save_records()
    
    def get_statistics(self) -> Dict:
        """Возвращает статистику по записям"""
        if not self.records:
            return {
                'total': 0,
                'avg_temp': 0,
                'max_temp': 0,
                'min_temp': 0,
                'rainy_days': 0
            }
        
        temps = [r.temperature for r in self.records]
        rainy = sum(1 for r in self.records if r.precipitation)
        
        return {
            'total': len(self.records),
            'avg_temp': round(sum(temps) / len(temps), 1),
            'max_temp': max(temps),
            'min_temp': min(temps),
            'rainy_days': rainy
        }
    
    def get_records_count(self) -> int:
        """Возвращает количество записей"""
        return len(self.records)