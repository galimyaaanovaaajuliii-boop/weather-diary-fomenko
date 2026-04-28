"""
Модульные тесты для Weather Diary
Тестирование позитивных, негативных и граничных случаев
Автор: Фоменко Надежда Петровна
"""

import unittest
import os
import tempfile
from weather_manager import WeatherRecord, WeatherManager

class TestWeatherRecord(unittest.TestCase):
    """Тесты для класса WeatherRecord"""
    
    def setUp(self):
        self.record = WeatherRecord("2024-06-15", 22.5, "Солнечно, тепло", False)
    
    def test_record_creation(self):
        """Тест создания записи (позитивный)"""
        self.assertEqual(self.record.date, "2024-06-15")
        self.assertEqual(self.record.temperature, 22.5)
        self.assertEqual(self.record.description, "Солнечно, тепло")
        self.assertFalse(self.record.precipitation)
    
    def test_record_to_dict(self):
        """Тест преобразования в словарь"""
        data = self.record.to_dict()
        self.assertEqual(data['date'], "2024-06-15")
        self.assertEqual(data['temperature'], 22.5)
    
    def test_record_from_dict(self):
        """Тест создания записи из словаря"""
        data = {
            'date': '2024-06-16',
            'temperature': 18.0,
            'description': 'Пасмурно',
            'precipitation': True
        }
        record = WeatherRecord.from_dict(data)
        self.assertEqual(record.date, '2024-06-16')
        self.assertTrue(record.precipitation)


class TestWeatherManagerValidation(unittest.TestCase):
    """Тесты валидации в WeatherManager"""
    
    def setUp(self):
        self.manager = WeatherManager()
    
    def test_validate_date_correct(self):
        """Тест корректной даты"""
        is_valid, _ = self.manager.validate_date("2024-06-15")
        self.assertTrue(is_valid)
    
    def test_validate_date_empty(self):
        """Тест пустой даты"""
        is_valid, error = self.manager.validate_date("")
        self.assertFalse(is_valid)
        self.assertIn("не может быть пустой", error)
    
    def test_validate_date_wrong_format(self):
        """Тест неверного формата даты"""
        is_valid, error = self.manager.validate_date("15.06.2024")
        self.assertFalse(is_valid)
        self.assertIn("формат", error)
    
    def test_validate_temperature_correct(self):
        """Тест корректной температуры"""
        is_valid, _ = self.manager.validate_temperature(22.5)
        self.assertTrue(is_valid)
    
    def test_validate_temperature_too_low(self):
        """Тест слишком низкой температуры"""
        is_valid, error = self.manager.validate_temperature(-70)
        self.assertFalse(is_valid)
        self.assertIn("диапазоне", error)
    
    def test_validate_temperature_too_high(self):
        """Тест слишком высокой температуры"""
        is_valid, error = self.manager.validate_temperature(70)
        self.assertFalse(is_valid)
        self.assertIn("диапазоне", error)
    
    def test_validate_description_correct(self):
        """Тест корректного описания"""
        is_valid, _ = self.manager.validate_description("Солнечная погода")
        self.assertTrue(is_valid)
    
    def test_validate_description_empty(self):
        """Тест пустого описания"""
        is_valid, error = self.manager.validate_description("")
        self.assertFalse(is_valid)
        self.assertIn("пустым", error)


class TestWeatherManager(unittest.TestCase):
    """Тесты для класса WeatherManager"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.manager = WeatherManager(self.temp_file.name)
        self.manager.clear_all_records()
    
    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_add_record_positive(self):
        """Тест успешного добавления записи (позитивный)"""
        success, message = self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        self.assertTrue(success)
        self.assertEqual(self.manager.get_records_count(), 1)
    
    def test_add_record_invalid_date(self):
        """Тест добавления с неверной датой (негативный)"""
        success, message = self.manager.add_record("15.06.2024", 22.5, "Солнечно", False)
        self.assertFalse(success)
        self.assertIn("формат", message)
    
    def test_add_record_empty_description(self):
        """Тест добавления с пустым описанием (негативный)"""
        success, message = self.manager.add_record("2024-06-15", 22.5, "", False)
        self.assertFalse(success)
        self.assertIn("пустым", message)
    
    def test_add_record_duplicate(self):
        """Тест предотвращения дубликатов (негативный)"""
        self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        success, message = self.manager.add_record("2024-06-15", 25.0, "Жарко", False)
        self.assertFalse(success)
        self.assertIn("уже существует", message)
    
    def test_filter_by_date(self):
        """Тест фильтрации по дате"""
        self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        self.manager.add_record("2024-06-16", 18.0, "Пасмурно", True)
        
        filtered = self.manager.filter_by_date("2024-06-15")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].date, "2024-06-15")
    
    def test_filter_by_temperature(self):
        """Тест фильтрации по температуре"""
        self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        self.manager.add_record("2024-06-16", 18.0, "Пасмурно", True)
        self.manager.add_record("2024-06-17", 25.0, "Жарко", False)
        
        filtered = self.manager.filter_by_temperature(20.0)
        self.assertEqual(len(filtered), 2)
    
    def test_save_and_load(self):
        """Тест сохранения и загрузки JSON"""
        self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        self.manager.save_records()
        
        new_manager = WeatherManager(self.temp_file.name)
        self.assertEqual(new_manager.get_records_count(), 1)
    
    def test_get_statistics(self):
        """Тест получения статистики"""
        self.manager.add_record("2024-06-15", 22.5, "Солнечно", False)
        self.manager.add_record("2024-06-16", 18.0, "Пасмурно", True)
        self.manager.add_record("2024-06-17", 25.0, "Жарко", False)
        
        stats = self.manager.get_statistics()
        self.assertEqual(stats['total'], 3)
        self.assertEqual(stats['avg_temp'], 21.8)
        self.assertEqual(stats['max_temp'], 25.0)
        self.assertEqual(stats['min_temp'], 18.0)
        self.assertEqual(stats['rainy_days'], 1)


class TestBoundaryCases(unittest.TestCase):
    """Тесты граничных случаев"""
    
    def setUp(self):
        self.manager = WeatherManager()
    
    def test_boundary_min_temperature(self):
        """Тест граничной минимальной температуры (-60°C)"""
        success, _ = self.manager.add_record("2024-06-15", -60, "Экстремальный холод", False)
        self.assertTrue(success)
    
    def test_boundary_max_temperature(self):
        """Тест граничной максимальной температуры (+60°C)"""
        success, _ = self.manager.add_record("2024-06-16", 60, "Экстремальная жара", False)
        self.assertTrue(success)
    
    def test_boundary_leap_year(self):
        """Тест високосного года (29 февраля)"""
        success, _ = self.manager.add_record("2024-02-29", 0, "Високосный день", False)
        self.assertTrue(success)


def run_all_tests():
    """Запуск всех тестов"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherRecord))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherManagerValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherManager))
    suite.addTests(loader.loadTestsFromTestCase(TestBoundaryCases))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*60)
    print(f"📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"✅ Запущено тестов: {result.testsRun}")
    print(f"✅ Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print("="*60)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    run_all_tests()