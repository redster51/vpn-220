#!/usr/bin/env python3
"""
VPN клиент на Python
Подключается к VPN серверу для создания виртуальной локальной сети
"""

import socket
import threading
import json
import time
import logging
import base64
import os

# Безопасный импорт cryptography
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    print("Ошибка: Не установлена библиотека cryptography")
    print("Установите: pip install cryptography")
    CRYPTOGRAPHY_AVAILABLE = False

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

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vpn_client.log'),
        logging.StreamHandler()
    ]
)

class VPNClient:
    def __init__(self, server_host, server_port, password, nickname):
        if not CRYPTOGRAPHY_AVAILABLE:
            raise ImportError("Библиотека cryptography не установлена")
            
        self.server_host = server_host
        self.server_port = server_port
        self.password = password
        self.nickname = nickname
        self.socket = None
        self.running = False
        self.connected = False
        
        # Генерация ключа шифрования (должен совпадать с сервером)
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.password.encode()))
        self.cipher = Fernet(key)
        
        print(f"{Fore.GREEN}VPN Клиент инициализирован{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Сервер: {self.server_host}:{self.server_port}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Никнейм: {self.nickname}{Style.RESET_ALL}")
    
    def connect(self):
        """Подключение к VPN серверу"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_host, self.server_port))
            
            # Отправка никнейма серверу
            self.socket.send(self.encrypt_message(self.nickname.encode()))
            
            # Получение приветственного сообщения
            welcome_data = self.socket.recv(1024)
            welcome_msg = self.decrypt_message(welcome_data).decode('utf-8')
            print(f"{Fore.GREEN}{welcome_msg}{Style.RESET_ALL}")
            
            self.connected = True
            self.running = True
            
            # Запуск потока для приема сообщений
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            # Запуск потока для отправки пингов
            ping_thread = threading.Thread(target=self.ping_server)
            ping_thread.daemon = True
            ping_thread.start()
            
            print(f"{Fore.GREEN}Успешно подключен к VPN серверу!{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            logging.error(f"Ошибка подключения к серверу: {e}")
            print(f"{Fore.RED}Ошибка подключения к серверу: {e}{Style.RESET_ALL}")
            return False
    
    def receive_messages(self):
        """Прием сообщений от сервера"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(4096)
                if not data:
                    break
                
                # Расшифровка и обработка сообщения
                decrypted_data = self.decrypt_message(data)
                message = json.loads(decrypted_data.decode('utf-8'))
                
                # Обработка различных типов сообщений
                self.process_message(message)
                
            except Exception as e:
                if self.running:
                    logging.error(f"Ошибка приема сообщения: {e}")
                    print(f"{Fore.RED}Ошибка приема сообщения: {e}{Style.RESET_ALL}")
                break
        
        self.disconnect()
    
    def process_message(self, message):
        """Обработка сообщений от сервера"""
        msg_type = message.get('type')
        
        if msg_type == 'chat':
            # Отображение чат сообщения
            sender = message.get('sender', 'Unknown')
            msg_text = message.get('message', '')
            print(f"{Fore.CYAN}[{sender}]: {msg_text}{Style.RESET_ALL}")
            
        elif msg_type == 'game_info':
            # Информация об игре
            sender = message.get('sender', 'Unknown')
            game = message.get('game', 'Unknown')
            status = message.get('status', 'Unknown')
            print(f"{Fore.MAGENTA}[ИГРА] {sender} - {game}: {status}{Style.RESET_ALL}")
            
        elif msg_type == 'status':
            # Статус подключений
            clients = message.get('clients', [])
            count = message.get('count', 0)
            print(f"{Fore.YELLOW}[СТАТУС] Подключено клиентов: {count}{Style.RESET_ALL}")
            if clients:
                print(f"{Fore.YELLOW}  Клиенты: {', '.join(clients)}{Style.RESET_ALL}")
            
        elif msg_type == 'admin_broadcast':
            # Сообщение от администратора
            admin_msg = message.get('message', '')
            print(f"{Fore.RED}[АДМИН]: {admin_msg}{Style.RESET_ALL}")
            
        elif msg_type == 'pong':
            # Ответ на пинг
            timestamp = message.get('timestamp', 0)
            latency = time.time() - timestamp
            print(f"{Fore.GREEN}[ПИНГ] Задержка: {latency:.3f}с{Style.RESET_ALL}")
    
    def send_message(self, message):
        """Отправка сообщения на сервер"""
        if self.connected and self.socket:
            try:
                message_data = self.encrypt_message(json.dumps(message).encode())
                self.socket.send(message_data)
                return True
            except Exception as e:
                logging.error(f"Ошибка отправки сообщения: {e}")
                print(f"{Fore.RED}Ошибка отправки сообщения: {e}{Style.RESET_ALL}")
                return False
        return False
    
    def send_chat(self, message):
        """Отправка чат сообщения"""
        chat_msg = {
            'type': 'chat',
            'message': message
        }
        return self.send_message(chat_msg)
    
    def send_game_info(self, game, status):
        """Отправка информации об игре"""
        game_msg = {
            'type': 'game_info',
            'game': game,
            'status': status
        }
        return self.send_message(game_msg)
    
    def ping_server(self):
        """Отправка пингов серверу для проверки соединения"""
        while self.running and self.connected:
            try:
                ping_msg = {
                    'type': 'ping',
                    'timestamp': time.time()
                }
                self.send_message(ping_msg)
                time.sleep(30)  # Пинг каждые 30 секунд
            except Exception as e:
                logging.error(f"Ошибка отправки пинга: {e}")
                break
    
    def encrypt_message(self, message):
        """Шифрование сообщения"""
        return self.cipher.encrypt(message)
    
    def decrypt_message(self, encrypted_message):
        """Расшифровка сообщения"""
        return self.cipher.decrypt(encrypted_message)
    
    def disconnect(self):
        """Отключение от сервера"""
        self.running = False
        self.connected = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print(f"{Fore.YELLOW}Отключен от VPN сервера{Style.RESET_ALL}")
    
    def user_interface(self):
        """Пользовательский интерфейс для взаимодействия"""
        print(f"{Fore.YELLOW}Команды клиента:{Style.RESET_ALL}")
        print("  'chat <message>' - отправить сообщение в чат")
        print("  'game <game_name> <status>' - обновить статус игры")
        print("  'status' - показать текущий статус")
        print("  'quit' - отключиться от сервера")
        print()
        
        while self.running and self.connected:
            try:
                command = input(f"{Fore.BLUE}{self.nickname}> {Style.RESET_ALL}").strip()
                
                if command.startswith('chat '):
                    message = command[5:].strip()
                    if message:
                        self.send_chat(message)
                    else:
                        print(f"{Fore.RED}Сообщение не может быть пустым{Style.RESET_ALL}")
                
                elif command.startswith('game '):
                    parts = command[5:].strip().split(' ', 1)
                    if len(parts) >= 2:
                        game_name, status = parts[0], parts[1]
                        self.send_game_info(game_name, status)
                        print(f"{Fore.GREEN}Статус игры обновлен: {game_name} - {status}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}Использование: game <название_игры> <статус>{Style.RESET_ALL}")
                
                elif command == 'status':
                    print(f"{Fore.CYAN}Статус подключения:{Style.RESET_ALL}")
                    print(f"  Подключен: {'Да' if self.connected else 'Нет'}")
                    print(f"  Сервер: {self.server_host}:{self.server_port}")
                    print(f"  Никнейм: {self.nickname}")
                
                elif command == 'quit':
                    print(f"{Fore.YELLOW}Отключение от сервера...{Style.RESET_ALL}")
                    self.disconnect()
                    break
                    
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Получен сигнал прерывания{Style.RESET_ALL}")
                self.disconnect()
                break
            except Exception as e:
                print(f"{Fore.RED}Ошибка в пользовательском интерфейсе: {e}{Style.RESET_ALL}")

def main():
    """Главная функция"""
    print(f"{Fore.CYAN}=== VPN Клиент для игр ==={Style.RESET_ALL}")
    
    # Настройки подключения
    server_host = input("Введите адрес сервера: ").strip()
    if not server_host:
        print(f"{Fore.RED}Адрес сервера обязателен!{Style.RESET_ALL}")
        return
    
    server_port = int(input("Введите порт сервера (по умолчанию 5000): ").strip() or '5000')
    password = input("Введите пароль для шифрования: ").strip()
    if not password:
        print(f"{Fore.RED}Пароль обязателен!{Style.RESET_ALL}")
        return
    
    nickname = input("Введите ваш никнейм: ").strip()
    if not nickname:
        print(f"{Fore.RED}Никнейм обязателен!{Style.RESET_ALL}")
        return
    
    # Создание и подключение клиента
    client = VPNClient(server_host, server_port, password, nickname)
    
    if client.connect():
        try:
            client.user_interface()
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Получен сигнал прерывания{Style.RESET_ALL}")
            client.disconnect()

if __name__ == "__main__":
    main()
