#!/usr/bin/env python3
"""
Тестовый скрипт для демонстрации работы VPN
"""

import threading
import time
import subprocess
import sys
from colorama import init, Fore, Style

init()

def run_server():
    """Запуск сервера в отдельном процессе"""
    print(f"{Fore.GREEN}Запуск тестового сервера...{Style.RESET_ALL}")
    try:
        # Запускаем сервер с предустановленными параметрами
        process = subprocess.Popen([
            sys.executable, 'vpn_server.py'
        ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Отправляем настройки серверу
        config = b"0.0.0.0\n5000\ntest_password\n"
        process.stdin.write(config)
        process.stdin.flush()
        
        return process
    except Exception as e:
        print(f"{Fore.RED}Ошибка запуска сервера: {e}{Style.RESET_ALL}")
        return None

def run_client(nickname):
    """Запуск клиента в отдельном процессе"""
    print(f"{Fore.BLUE}Запуск тестового клиента {nickname}...{Style.RESET_ALL}")
    try:
        # Запускаем клиент с предустановленными параметрами
        process = subprocess.Popen([
            sys.executable, 'vpn_client.py'
        ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Отправляем настройки клиенту
        config = f"127.0.0.1\n5000\ntest_password\n{nickname}\n".encode()
        process.stdin.write(config)
        process.stdin.flush()
        
        return process
    except Exception as e:
        print(f"{Fore.RED}Ошибка запуска клиента {nickname}: {e}{Style.RESET_ALL}")
        return None

def send_client_command(process, command):
    """Отправка команды клиенту"""
    try:
        command_bytes = (command + "\n").encode()
        process.stdin.write(command_bytes)
        process.stdin.flush()
        time.sleep(0.5)  # Небольшая задержка
    except Exception as e:
        print(f"{Fore.RED}Ошибка отправки команды: {e}{Style.RESET_ALL}")

def main():
    """Главная функция тестирования"""
    print(f"{Fore.CYAN}=== Тестирование VPN системы ==={Style.RESET_ALL}")
    print()
    
    # Запуск сервера
    server_process = run_server()
    if not server_process:
        print(f"{Fore.RED}Не удалось запустить сервер{Style.RESET_ALL}")
        return
    
    time.sleep(2)  # Ждем запуска сервера
    
    # Запуск клиентов
    client1_process = run_client("Игрок1")
    client2_process = run_client("Игрок2")
    
    if not client1_process or not client2_process:
        print(f"{Fore.RED}Не удалось запустить клиентов{Style.RESET_ALL}")
        return
    
    time.sleep(3)  # Ждем подключения клиентов
    
    print(f"{Fore.YELLOW}Отправка тестовых команд...{Style.RESET_ALL}")
    
    # Тестовые команды для клиентов
    test_commands = [
        ("Игрок1", "chat Привет всем! Готов к игре в Portal 2"),
        ("Игрок2", "chat Привет! Я тоже готов"),
        ("Игрок1", "game Portal2 \"В главном меню\""),
        ("Игрок2", "game Portal2 \"Загружаю игру\""),
        ("Игрок1", "chat Начинаем игру?"),
        ("Игрок2", "chat Да, начинаем!"),
        ("Игрок1", "game Portal2 \"В игре\""),
        ("Игрок2", "game Portal2 \"В игре\"")
    ]
    
    for nickname, command in test_commands:
        if nickname == "Игрок1":
            send_client_command(client1_process, command)
        else:
            send_client_command(client2_process, command)
        time.sleep(1)
    
    print(f"{Fore.GREEN}Тестирование завершено!{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Для завершения нажмите Ctrl+C{Style.RESET_ALL}")
    
    try:
        # Ждем завершения процессов
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Завершение тестирования...{Style.RESET_ALL}")
        
        # Завершаем процессы
        if client1_process:
            client1_process.terminate()
        if client2_process:
            client2_process.terminate()
        if server_process:
            server_process.terminate()
        
        print(f"{Fore.GREEN}Тестирование завершено{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
