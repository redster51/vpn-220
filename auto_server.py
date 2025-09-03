#!/usr/bin/env python3
"""
Автоматический скрипт для запуска VPN сервера
Проверяет зависимости и запускает сервер автоматически
"""

import sys
import subprocess
import os
import json
import socket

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

class AutoVPNServer:
    def __init__(self):
        self.config_file = 'server_config.json'
        self.requirements_file = 'requirements.txt'
        self.server_script = 'vpn_server.py'
        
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
            self.server_script,
            self.requirements_file
        ]
        
        for file in required_files:
            if os.path.exists(file):
                print(f"{Fore.GREEN}✓ {file}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}✗ {file} - отсутствует{Style.RESET_ALL}")
                return False
        
        return True
    
    def check_network(self):
        """Проверка сетевых настроек"""
        print(f"{Fore.CYAN}Проверка сети...{Style.RESET_ALL}")
        
        try:
            import socket
            import netifaces
            
            # Получение локального IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            print(f"{Fore.GREEN}✓ Локальный IP: {local_ip}{Style.RESET_ALL}")
            
            # Получение публичного IP
            try:
                import urllib.request
                with urllib.request.urlopen('https://api.ipify.org', timeout=5) as response:
                    public_ip = response.read().decode('utf-8')
                    print(f"{Fore.GREEN}✓ Публичный IP: {public_ip}{Style.RESET_ALL}")
            except:
                print(f"{Fore.YELLOW}⚠ Не удалось определить публичный IP{Style.RESET_ALL}")
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Ошибка проверки сети: {e}{Style.RESET_ALL}")
            return False
    
    def check_ports(self):
        """Проверка доступности портов"""
        print(f"{Fore.CYAN}Проверка портов...{Style.RESET_ALL}")
        
        common_ports = [5000, 8080, 9000, 12345]
        available_ports = []
        
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('127.0.0.1', port))
                sock.close()
                
                if result != 0:  # Порт свободен
                    available_ports.append(port)
                    print(f"{Fore.GREEN}✓ Порт {port} - свободен{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}✗ Порт {port} - занят{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}✗ Порт {port} - ошибка проверки{Style.RESET_ALL}")
        
        if not available_ports:
            print(f"{Fore.RED}Нет свободных портов!{Style.RESET_ALL}")
            return None
        
        return available_ports
    
    def load_config(self):
        """Загрузка конфигурации сервера"""
        print(f"{Fore.CYAN}Загрузка конфигурации сервера...{Style.RESET_ALL}")
        
        if not os.path.exists(self.config_file):
            print(f"{Fore.YELLOW}Файл конфигурации не найден. Создание нового...{Style.RESET_ALL}")
            return self.create_config()
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Проверка обязательных полей
            required_fields = ['host', 'port', 'password']
            for field in required_fields:
                if field not in config:
                    print(f"{Fore.RED}Ошибка: Отсутствует поле '{field}' в конфигурации{Style.RESET_ALL}")
                    return None
            
            print(f"{Fore.GREEN}✓ Конфигурация загружена{Style.RESET_ALL}")
            print(f"  Хост: {config['host']}:{config['port']}")
            
            return config
            
        except json.JSONDecodeError as e:
            print(f"{Fore.RED}Ошибка чтения конфигурации: {e}{Style.RESET_ALL}")
            return None
        except Exception as e:
            print(f"{Fore.RED}Ошибка загрузки конфигурации: {e}{Style.RESET_ALL}")
            return None
    
    def create_config(self):
        """Создание новой конфигурации сервера"""
        print(f"{Fore.CYAN}Создание конфигурации сервера...{Style.RESET_ALL}")
        
        config = {}
        
        try:
            # Проверка доступных портов
            available_ports = self.check_ports()
            if not available_ports:
                return None
            
            config['host'] = input("Введите хост (по умолчанию 0.0.0.0): ").strip() or '0.0.0.0'
            
            # Выбор порта
            if len(available_ports) == 1:
                config['port'] = available_ports[0]
                print(f"Автоматически выбран порт: {config['port']}")
            else:
                print(f"Доступные порты: {', '.join(map(str, available_ports))}")
                port_input = input(f"Введите порт (по умолчанию {available_ports[0]}): ").strip()
                if port_input:
                    try:
                        config['port'] = int(port_input)
                        if config['port'] not in available_ports:
                            print(f"{Fore.YELLOW}Порт {config['port']} может быть занят{Style.RESET_ALL}")
                    except ValueError:
                        config['port'] = available_ports[0]
                        print(f"Используется порт по умолчанию: {config['port']}")
                else:
                    config['port'] = available_ports[0]
            
            config['password'] = input("Введите пароль для шифрования: ").strip()
            if not config['password']:
                print(f"{Fore.RED}Пароль обязателен!{Style.RESET_ALL}")
                return None
            
            # Сохранение конфигурации
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}✓ Конфигурация сохранена в {self.config_file}{Style.RESET_ALL}")
            return config
            
        except Exception as e:
            print(f"{Fore.RED}Ошибка создания конфигурации: {e}{Style.RESET_ALL}")
            return None
    
    def run_server(self, config):
        """Запуск сервера с автоматической конфигурацией"""
        print(f"{Fore.CYAN}Запуск VPN сервера...{Style.RESET_ALL}")
        
        try:
            # Подготовка входных данных для сервера
            input_data = f"{config['host']}\n{config['port']}\n{config['password']}\n"
            
            # Запуск сервера
            process = subprocess.Popen([
                sys.executable, self.server_script
            ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Отправка конфигурации
            process.stdin.write(input_data)
            process.stdin.flush()
            
            print(f"{Fore.GREEN}✓ Сервер запущен{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Для завершения нажмите Ctrl+C{Style.RESET_ALL}")
            
            # Ожидание завершения процесса
            try:
                process.wait()
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Завершение работы сервера...{Style.RESET_ALL}")
                process.terminate()
                process.wait()
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Ошибка запуска сервера: {e}{Style.RESET_ALL}")
            return False
    
    def show_help(self):
        """Показать справку"""
        print(f"{Fore.CYAN}=== Автоматический VPN сервер ==={Style.RESET_ALL}")
        print()
        print("Этот скрипт автоматически:")
        print("1. Проверяет версию Python")
        print("2. Устанавливает зависимости")
        print("3. Проверяет сетевые настройки")
        print("4. Загружает конфигурацию")
        print("5. Запускает VPN сервер")
        print()
        print("Файл конфигурации: server_config.json")
        print("Формат конфигурации:")
        print("""{
  "host": "0.0.0.0",
  "port": 5000,
  "password": "your_password"
}""")
        print()
        print("Команды:")
        print("  --help, -h     - показать эту справку")
        print("  --config, -c   - создать новую конфигурацию")
        print("  --check, -k    - только проверка системы")
        print("  --network, -n  - только проверка сети")
    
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
            elif arg in ['--check', '-k']:
                self.check_python_version()
                self.check_dependencies()
                self.check_files()
                return
            elif arg in ['--network', '-n']:
                self.check_network()
                self.check_ports()
                return
        
        print(f"{Fore.CYAN}=== Автоматический запуск VPN сервера ==={Style.RESET_ALL}")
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
        
        # Проверка сети
        if not self.check_network():
            print(f"{Fore.YELLOW}Продолжить запуск сервера? (y/n): {Style.RESET_ALL}", end='')
            try:
                response = input().lower().strip()
                if response not in ['y', 'yes', 'да', 'д']:
                    print(f"{Fore.YELLOW}Запуск отменен{Style.RESET_ALL}")
                    return
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Запуск отменен{Style.RESET_ALL}")
                return
        
        # Загрузка конфигурации
        config = self.load_config()
        if not config:
            return
        
        # Запуск сервера
        self.run_server(config)

def main():
    """Главная функция"""
    server = AutoVPNServer()
    try:
        server.run()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Программа прервана пользователем{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Критическая ошибка: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
