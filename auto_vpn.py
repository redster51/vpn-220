#!/usr/bin/env python3
"""
Универсальный автоматический скрипт для VPN
Запускает сервер или клиент с автоматической проверкой зависимостей
"""

import sys
import subprocess
import os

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

def show_banner():
    """Показать баннер"""
    print(f"{Fore.CYAN}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                АВТОМАТИЧЕСКИЙ VPN ИЗ ГОВНА И ПАЛОК           ║")
    print("║                для игр с Владом в Портал 2                   ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"{Style.RESET_ALL}")

def show_menu():
    """Показать меню выбора"""
    print(f"\n{Fore.YELLOW}Выберите режим:{Style.RESET_ALL}")
    print(f"{Fore.GREEN}1.{Style.RESET_ALL} Запустить сервер (автоматически)")
    print(f"{Fore.BLUE}2.{Style.RESET_ALL} Запустить клиент (автоматически)")
    print(f"{Fore.MAGENTA}3.{Style.RESET_ALL} Создать конфигурацию сервера")
    print(f"{Fore.MAGENTA}4.{Style.RESET_ALL} Создать конфигурацию клиента")
    print(f"{Fore.YELLOW}5.{Style.RESET_ALL} Проверить систему")
    print(f"{Fore.CYAN}6.{Style.RESET_ALL} Показать справку")
    print(f"{Fore.RED}7.{Style.RESET_ALL} Выход")

def run_command(script, args=None):
    """Запуск команды"""
    try:
        cmd = [sys.executable, script]
        if args:
            cmd.extend(args)
        
        result = subprocess.run(cmd, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Ошибка выполнения команды: {e}{Style.RESET_ALL}")
        return False
    except FileNotFoundError:
        print(f"{Fore.RED}Файл {script} не найден{Style.RESET_ALL}")
        return False

def check_system():
    """Проверка системы"""
    print(f"{Fore.CYAN}=== Проверка системы ==={Style.RESET_ALL}")
    
    # Проверка Python
    version = sys.version_info
    print(f"Python версия: {version.major}.{version.minor}.{version.micro}")
    
    # Проверка файлов
    required_files = [
        'vpn_server.py',
        'vpn_client.py', 
        'auto_server.py',
        'auto_client.py',
        'requirements.txt'
    ]
    
    print(f"\n{Fore.YELLOW}Проверка файлов:{Style.RESET_ALL}")
    for file in required_files:
        if os.path.exists(file):
            print(f"{Fore.GREEN}✓ {file}{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}✗ {file}{Style.RESET_ALL}")
    
    # Проверка зависимостей
    print(f"\n{Fore.YELLOW}Проверка зависимостей:{Style.RESET_ALL}")
    run_command('auto_client.py', ['--check'])

def show_help():
    """Показать справку"""
    print(f"{Fore.CYAN}=== Справка по автоматическому VPN ==={Style.RESET_ALL}")
    print()
    print("Этот скрипт автоматически:")
    print("• Проверяет версию Python")
    print("• Устанавливает зависимости")
    print("• Проверяет сетевые настройки")
    print("• Загружает конфигурацию")
    print("• Запускает сервер или клиент")
    print()
    print("Файлы конфигурации:")
    print("• server_config.json - настройки сервера")
    print("• vpn_config.json - настройки клиента")
    print()
    print("Команды:")
    print("• python3 auto_vpn.py - интерактивный режим")
    print("• python3 auto_vpn.py server - запуск сервера")
    print("• python3 auto_vpn.py client - запуск клиента")
    print("• python3 auto_vpn.py config - создание конфигурации")
    print("• python3 auto_vpn.py check - проверка системы")
    print("• python3 auto_vpn.py help - показать справку")
    print()
    print("Примеры использования:")
    print("1. Первый запуск:")
    print("   python3 auto_vpn.py")
    print("   Выберите '5' для проверки системы")
    print("   Выберите '3' для создания конфигурации сервера")
    print("   Выберите '1' для запуска сервера")
    print()
    print("2. Подключение клиента:")
    print("   python3 auto_vpn.py client")
    print()
    print("3. Быстрый запуск сервера:")
    print("   python3 auto_vpn.py server")

def main():
    """Главная функция"""
    show_banner()
    
    # Обработка аргументов командной строки
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['server', 's']:
            print(f"{Fore.GREEN}Запуск сервера...{Style.RESET_ALL}")
            run_command('auto_server.py')
            return
            
        elif arg in ['client', 'c']:
            print(f"{Fore.BLUE}Запуск клиента...{Style.RESET_ALL}")
            run_command('auto_client.py')
            return
            
        elif arg in ['config', 'conf']:
            print(f"{Fore.MAGENTA}Создание конфигурации...{Style.RESET_ALL}")
            print("Выберите тип конфигурации:")
            print("1. Сервер")
            print("2. Клиент")
            choice = input("Выберите (1-2): ").strip()
            
            if choice == '1':
                run_command('auto_server.py', ['--config'])
            elif choice == '2':
                run_command('auto_client.py', ['--config'])
            else:
                print(f"{Fore.RED}Неверный выбор{Style.RESET_ALL}")
            return
            
        elif arg in ['check', 'test', 'k']:
            check_system()
            return
            
        elif arg in ['help', 'h', '--help']:
            show_help()
            return
            
        else:
            print(f"{Fore.RED}Неизвестная команда: {arg}{Style.RESET_ALL}")
            print("Используйте 'python3 auto_vpn.py help' для справки")
            return
    
    # Интерактивный режим
    while True:
        show_menu()
        
        try:
            choice = input(f"\n{Fore.CYAN}Выберите опцию (1-7): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                print(f"{Fore.GREEN}Запуск сервера...{Style.RESET_ALL}")
                run_command('auto_server.py')
                break
                
            elif choice == '2':
                print(f"{Fore.BLUE}Запуск клиента...{Style.RESET_ALL}")
                run_command('auto_client.py')
                break
                
            elif choice == '3':
                print(f"{Fore.MAGENTA}Создание конфигурации сервера...{Style.RESET_ALL}")
                run_command('auto_server.py', ['--config'])
                
            elif choice == '4':
                print(f"{Fore.MAGENTA}Создание конфигурации клиента...{Style.RESET_ALL}")
                run_command('auto_client.py', ['--config'])
                
            elif choice == '5':
                check_system()
                
            elif choice == '6':
                show_help()
                
            elif choice == '7':
                print(f"{Fore.YELLOW}До свидания!{Style.RESET_ALL}")
                break
                
            else:
                print(f"{Fore.RED}Неверный выбор. Попробуйте снова.{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Программа прервана пользователем{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"{Fore.RED}Ошибка: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
