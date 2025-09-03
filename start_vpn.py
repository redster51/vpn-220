#!/usr/bin/env python3
"""
Универсальный скрипт для запуска VPN сервера или клиента
"""

import sys
import subprocess
import os
from colorama import init, Fore, Style

init()

def main():
    print(f"{Fore.CYAN}=== VPN для игр - Универсальный запуск ==={Style.RESET_ALL}")
    print()
    print("Выберите режим:")
    print(f"{Fore.GREEN}1.{Style.RESET_ALL} Запустить сервер")
    print(f"{Fore.BLUE}2.{Style.RESET_ALL} Запустить клиент")
    print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Установить зависимости")
    print(f"{Fore.RED}4.{Style.RESET_ALL} Выход")
    print()
    
    while True:
        try:
            choice = input(f"{Fore.CYAN}Выберите опцию (1-4): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                print(f"{Fore.GREEN}Запуск сервера...{Style.RESET_ALL}")
                subprocess.run([sys.executable, 'vpn_server.py'])
                break
                
            elif choice == '2':
                print(f"{Fore.BLUE}Запуск клиента...{Style.RESET_ALL}")
                subprocess.run([sys.executable, 'vpn_client.py'])
                break
                
            elif choice == '3':
                print(f"{Fore.YELLOW}Установка зависимостей...{Style.RESET_ALL}")
                try:
                    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
                    print(f"{Fore.GREEN}Зависимости установлены успешно!{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}Ошибка установки зависимостей: {e}{Style.RESET_ALL}")
                break
                
            elif choice == '4':
                print(f"{Fore.YELLOW}До свидания!{Style.RESET_ALL}")
                break
                
            else:
                print(f"{Fore.RED}Неверный выбор. Попробуйте снова.{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Операция прервана пользователем{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"{Fore.RED}Ошибка: {e}{Style.RESET_ALL}")
            break

if __name__ == "__main__":
    main()
