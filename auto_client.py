#!/usr/bin/env python3
"""
Автоматический скрипт для запуска VPN клиента
Проверяет зависимости и подключается автоматически
"""

import sys
import subprocess
import os
import json
import time

# Безопасный импорт colorama
try:
    from colorama import init, Fore, Style
    init()
    COLORAMA_AVAILABLE = True
except ImportError:
    # Заглушки если colorama не установлен
    class ColorStub:
        def __getattr__(self, name):
            return ""
    
    Fore = ColorStub()
    Style = ColorStub()
    COLORAMA_AVAILABLE = False

class AutoVPNClient:
    def __init__(self):
        self.config_file = 'vpn_config.json'
        self.requirements_file = 'requirements.txt'
        self.client_script = 'vpn_client.py'
        
    def check_python_version(self):
        """Проверка версии Python"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 7):
            print(f"{Fore.RED}Ошибка: Требуется Python 3.7 или выше{Style.RESET_ALL}")
            print(f"Текущая версия: {version.major}.{version.minor}.{version.micro}")
            return False
        print(f"{Fore.GREEN}✓ Python версия: {version.major}.{version.minor}.{version.micro}{Style.RESET_ALL}")
        return True
    
    def check_dependencies(self):
        """Проверка и установка зависимостей"""
        print(f"{Fore.CYAN}Проверка зависимостей...{Style.RESET_ALL}")
        
        required_packages = [
            'cryptography',
            'psutil', 
            'netifaces',
            'colorama'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
                print(f"{Fore.GREEN}✓ {package}{Style.RESET_ALL}")
            except ImportError:
                missing_packages.append(package)
                print(f"{Fore.RED}✗ {package} - отсутствует{Style.RESET_ALL}")
        
        if missing_packages:
            print(f"\n{Fore.YELLOW}Установка отсутствующих пакетов...{Style.RESET_ALL}")
            try:
                subprocess.run([
                    sys.executable, '-m', 'pip', 'install', '-r', self.requirements_file
                ], check=True)
                print(f"{Fore.GREEN}✓ Зависимости установлены{Style.RESET_ALL}")
            except subprocess.CalledProcessError as e:
                print(f"{Fore.RED}Ошибка установки зависимостей: {e}{Style.RESET_ALL}")
                return False
        else:
            print(f"{Fore.GREEN}✓ Все зависимости уже установлены{Style.RESET_ALL}")
        
        return True
    
    def check_files(self):
        """Проверка наличия необходимых файлов"""
        print(f"{Fore.CYAN}Проверка файлов...{Style.RESET_ALL}")
        
        required_files = [
            self.client_script,
            self.requirements_file
        ]
        
        for file in required_files:
            if os.path.exists(file):
                print(f"{Fore.GREEN}✓ {file}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}✗ {file} - отсутствует{Style.RESET_ALL}")
                return False
        
        return True
    
    def load_config(self):
        """Загрузка конфигурации из файла"""
        print(f"{Fore.CYAN}Загрузка конфигурации...{Style.RESET_ALL}")
        
        if not os.path.exists(self.config_file):
            print(f"{Fore.YELLOW}Файл конфигурации не найден. Создание нового...{Style.RESET_ALL}")
            return self.create_config()
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Проверка обязательных полей
            required_fields = ['server_host', 'server_port', 'password', 'nickname']
            for field in required_fields:
                if field not in config:
                    print(f"{Fore.RED}Ошибка: Отсутствует поле '{field}' в конфигурации{Style.RESET_ALL}")
                    return None
            
            print(f"{Fore.GREEN}✓ Конфигурация загружена{Style.RESET_ALL}")
            print(f"  Сервер: {config['server_host']}:{config['server_port']}")
            print(f"  Никнейм: {config['nickname']}")
            
            return config
            
        except json.JSONDecodeError as e:
            print(f"{Fore.RED}Ошибка чтения конфигурации: {e}{Style.RESET_ALL}")
            return None
        except Exception as e:
            print(f"{Fore.RED}Ошибка загрузки конфигурации: {e}{Style.RESET_ALL}")
            return None
    
    def create_config(self):
        """Создание новой конфигурации"""
        print(f"{Fore.CYAN}Создание конфигурации...{Style.RESET_ALL}")
        
        config = {}
        
        try:
            config['server_host'] = input("Введите адрес сервера: ").strip()
            if not config['server_host']:
                print(f"{Fore.RED}Адрес сервера обязателен!{Style.RESET_ALL}")
                return None
            
            config['server_port'] = int(input("Введите порт сервера (по умолчанию 5000): ").strip() or '5000')
            config['password'] = input("Введите пароль: ").strip()
            if not config['password']:
                print(f"{Fore.RED}Пароль обязателен!{Style.RESET_ALL}")
                return None
            
            config['nickname'] = input("Введите ваш никнейм: ").strip()
            if not config['nickname']:
                print(f"{Fore.RED}Никнейм обязателен!{Style.RESET_ALL}")
                return None
            
            # Сохранение конфигурации
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}✓ Конфигурация сохранена в {self.config_file}{Style.RESET_ALL}")
            return config
            
        except ValueError:
            print(f"{Fore.RED}Ошибка: Неверный формат порта{Style.RESET_ALL}")
            return None
        except Exception as e:
            print(f"{Fore.RED}Ошибка создания конфигурации: {e}{Style.RESET_ALL}")
            return None
    
    def test_connection(self, config):
        """Тест подключения к серверу"""
        print(f"{Fore.CYAN}Тестирование подключения к серверу...{Style.RESET_ALL}")
        
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((config['server_host'], config['server_port']))
            sock.close()
            
            if result == 0:
                print(f"{Fore.GREEN}✓ Подключение к серверу успешно{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.RED}✗ Не удается подключиться к серверу{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Проверьте:{Style.RESET_ALL}")
                print(f"  - Правильность IP адреса: {config['server_host']}")
                print(f"  - Открыт ли порт: {config['server_port']}")
                print(f"  - Работает ли сервер")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}Ошибка тестирования подключения: {e}{Style.RESET_ALL}")
            return False
    
    def run_client(self, config):
        """Запуск клиента с автоматическим подключением"""
        print(f"{Fore.CYAN}Запуск VPN клиента...{Style.RESET_ALL}")
        
        try:
            # Подготовка входных данных для клиента
            input_data = f"{config['server_host']}\n{config['server_port']}\n{config['password']}\n{config['nickname']}\n"
            
            # Запуск клиента
            process = subprocess.Popen([
                sys.executable, self.client_script
            ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Отправка конфигурации
            process.stdin.write(input_data)
            process.stdin.flush()
            
            print(f"{Fore.GREEN}✓ Клиент запущен{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Для завершения нажмите Ctrl+C{Style.RESET_ALL}")
            
            # Ожидание завершения процесса
            try:
                process.wait()
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Завершение работы клиента...{Style.RESET_ALL}")
                process.terminate()
                process.wait()
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Ошибка запуска клиента: {e}{Style.RESET_ALL}")
            return False
    
    def show_help(self):
        """Показать справку"""
        print(f"{Fore.CYAN}=== Автоматический VPN клиент ==={Style.RESET_ALL}")
        print()
        print("Этот скрипт автоматически:")
        print("1. Проверяет версию Python")
        print("2. Устанавливает зависимости")
        print("3. Загружает конфигурацию")
        print("4. Тестирует подключение")
        print("5. Запускает VPN клиент")
        print()
        print("Файл конфигурации: vpn_config.json")
        print("Формат конфигурации:")
        print("""{
  "server_host": "192.168.1.100",
  "server_port": 5000,
  "password": "your_password",
  "nickname": "YourName"
}""")
        print()
        print("Команды:")
        print("  --help, -h     - показать эту справку")
        print("  --config, -c   - создать новую конфигурацию")
        print("  --test, -t     - только тест подключения")
        print("  --check, -k    - только проверка зависимостей")
    
    def run(self):
        """Основной метод запуска"""
        # Обработка аргументов командной строки
        if len(sys.argv) > 1:
            arg = sys.argv[1].lower()
            if arg in ['--help', '-h']:
                self.show_help()
                return
            elif arg in ['--config', '-c']:
                config = self.create_config()
                if config:
                    print(f"{Fore.GREEN}Конфигурация создана успешно!{Style.RESET_ALL}")
                return
            elif arg in ['--test', '-t']:
                config = self.load_config()
                if config:
                    self.test_connection(config)
                return
            elif arg in ['--check', '-k']:
                self.check_python_version()
                self.check_dependencies()
                self.check_files()
                return
        
        print(f"{Fore.CYAN}=== Автоматический запуск VPN клиента ==={Style.RESET_ALL}")
        print()
        
        # Проверка Python
        if not self.check_python_version():
            return
        
        # Проверка зависимостей
        if not self.check_dependencies():
            return
        
        # Проверка файлов
        if not self.check_files():
            return
        
        # Загрузка конфигурации
        config = self.load_config()
        if not config:
            return
        
        # Тест подключения
        if not self.test_connection(config):
            print(f"{Fore.YELLOW}Продолжить запуск клиента? (y/n): {Style.RESET_ALL}", end='')
            try:
                response = input().lower().strip()
                if response not in ['y', 'yes', 'да', 'д']:
                    print(f"{Fore.YELLOW}Запуск отменен{Style.RESET_ALL}")
                    return
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Запуск отменен{Style.RESET_ALL}")
                return
        
        # Запуск клиента
        self.run_client(config)

def main():
    """Главная функция"""
    client = AutoVPNClient()
    try:
        client.run()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Программа прервана пользователем{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Критическая ошибка: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
