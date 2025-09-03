#!/usr/bin/env python3
"""
Простой VPN сервер на Python
Создает виртуальную локальную сеть для игр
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
        logging.FileHandler('vpn_server.log'),
        logging.StreamHandler()
    ]
)

class VPNServer:
    def __init__(self, host='0.0.0.0', port=5000, password='vpn_password'):
        if not CRYPTOGRAPHY_AVAILABLE:
            raise ImportError("Библиотека cryptography не установлена")
            
        self.host = host
        self.port = port
        self.password = password
        self.clients = {}  # {client_id: (socket, address, nickname)}
        self.client_counter = 0
        self.running = False
        
        # Генерация ключа шифрования
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.password.encode()))
        self.cipher = Fernet(key)
        print(f"{Fore.GREEN}VPN Сервер инициализирован{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Хост: {self.host}:{self.port}{Style.RESET_ALL}")
    
    def start(self):
        """Запуск VPN сервера"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            self.running = True
            print(f"{Fore.GREEN}VPN Сервер запущен на {self.host}:{self.port}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Ожидание подключений...{Style.RESET_ALL}")
            
            # Запуск потока для обработки команд администратора
            admin_thread = threading.Thread(target=self.admin_interface)
            admin_thread.daemon = True
            admin_thread.start()
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.error:
                    if self.running:
                        break
                        
        except Exception as e:
            logging.error(f"Ошибка запуска сервера: {e}")
            print(f"{Fore.RED}Ошибка запуска сервера: {e}{Style.RESET_ALL}")
    
    def handle_client(self, client_socket, address):
        """Обработка подключения клиента"""
        client_id = self.client_counter
        self.client_counter += 1
        
        try:
            # Получение никнейма клиента
            nickname_data = client_socket.recv(1024)
            nickname = self.decrypt_message(nickname_data).decode('utf-8')
            
            self.clients[client_id] = (client_socket, address, nickname)
            
            print(f"{Fore.GREEN}Клиент подключен: {nickname} ({address[0]}:{address[1]}){Style.RESET_ALL}")
            self.broadcast_status()
            
            # Отправка приветственного сообщения
            welcome_msg = f"Добро пожаловать в VPN сеть, {nickname}!"
            client_socket.send(self.encrypt_message(welcome_msg.encode()))
            
            # Основной цикл обработки сообщений от клиента
            while self.running and client_id in self.clients:
                try:
                    data = client_socket.recv(4096)
                    if not data:
                        break
                    
                    # Расшифровка и обработка сообщения
                    decrypted_data = self.decrypt_message(data)
                    message = json.loads(decrypted_data.decode('utf-8'))
                    
                    # Обработка различных типов сообщений
                    self.process_message(client_id, message)
                    
                except Exception as e:
                    logging.error(f"Ошибка обработки сообщения от клиента {client_id}: {e}")
                    break
                    
        except Exception as e:
            logging.error(f"Ошибка обработки клиента {client_id}: {e}")
        finally:
            self.disconnect_client(client_id)
    
    def process_message(self, client_id, message):
        """Обработка сообщений от клиентов"""
        msg_type = message.get('type')
        
        if msg_type == 'chat':
            # Пересылка чат сообщения всем клиентам
            sender_nick = self.clients[client_id][2]
            chat_msg = {
                'type': 'chat',
                'sender': sender_nick,
                'message': message['message']
            }
            self.broadcast_message(chat_msg, exclude_client=client_id)
            print(f"{Fore.CYAN}[ЧАТ] {sender_nick}: {message['message']}{Style.RESET_ALL}")
            
        elif msg_type == 'game_info':
            # Информация об игре (например, Portal 2)
            sender_nick = self.clients[client_id][2]
            game_info = {
                'type': 'game_info',
                'sender': sender_nick,
                'game': message.get('game', 'Unknown'),
                'status': message.get('status', 'Unknown')
            }
            self.broadcast_message(game_info, exclude_client=client_id)
            print(f"{Fore.MAGENTA}[ИГРА] {sender_nick} - {message.get('game')}: {message.get('status')}{Style.RESET_ALL}")
            
        elif msg_type == 'ping':
            # Ответ на пинг
            pong_msg = {'type': 'pong', 'timestamp': time.time()}
            self.send_message(client_id, pong_msg)
    
    def broadcast_message(self, message, exclude_client=None):
        """Отправка сообщения всем клиентам"""
        message_data = self.encrypt_message(json.dumps(message).encode())
        
        for cid, (client_socket, address, nickname) in self.clients.items():
            if cid != exclude_client:
                try:
                    client_socket.send(message_data)
                except Exception as e:
                    logging.error(f"Ошибка отправки сообщения клиенту {cid}: {e}")
                    self.disconnect_client(cid)
    
    def send_message(self, client_id, message):
        """Отправка сообщения конкретному клиенту"""
        if client_id in self.clients:
            try:
                message_data = self.encrypt_message(json.dumps(message).encode())
                self.clients[client_id][0].send(message_data)
            except Exception as e:
                logging.error(f"Ошибка отправки сообщения клиенту {client_id}: {e}")
                self.disconnect_client(client_id)
    
    def disconnect_client(self, client_id):
        """Отключение клиента"""
        if client_id in self.clients:
            client_socket, address, nickname = self.clients[client_id]
            try:
                client_socket.close()
            except:
                pass
            
            del self.clients[client_id]
            print(f"{Fore.RED}Клиент отключен: {nickname} ({address[0]}:{address[1]}){Style.RESET_ALL}")
            self.broadcast_status()
    
    def broadcast_status(self):
        """Отправка статуса подключений всем клиентам"""
        status_msg = {
            'type': 'status',
            'clients': [nickname for _, _, nickname in self.clients.values()],
            'count': len(self.clients)
        }
        self.broadcast_message(status_msg)
    
    def encrypt_message(self, message):
        """Шифрование сообщения"""
        return self.cipher.encrypt(message)
    
    def decrypt_message(self, encrypted_message):
        """Расшифровка сообщения"""
        return self.cipher.decrypt(encrypted_message)
    
    def admin_interface(self):
        """Интерфейс администратора для управления сервером"""
        print(f"{Fore.YELLOW}Команды администратора:{Style.RESET_ALL}")
        print("  'list' - список подключенных клиентов")
        print("  'kick <nickname>' - отключить клиента")
        print("  'broadcast <message>' - отправить сообщение всем")
        print("  'quit' - завершить работу сервера")
        
        while self.running:
            try:
                command = input(f"{Fore.GREEN}VPN> {Style.RESET_ALL}").strip()
                
                if command == 'list':
                    if self.clients:
                        print(f"{Fore.CYAN}Подключенные клиенты:{Style.RESET_ALL}")
                        for cid, (_, address, nickname) in self.clients.items():
                            print(f"  {nickname} ({address[0]}:{address[1]})")
                    else:
                        print(f"{Fore.YELLOW}Нет подключенных клиентов{Style.RESET_ALL}")
                
                elif command.startswith('kick '):
                    nickname = command[5:].strip()
                    for cid, (_, _, nick) in self.clients.items():
                        if nick == nickname:
                            self.disconnect_client(cid)
                            break
                    else:
                        print(f"{Fore.RED}Клиент с никнеймом '{nickname}' не найден{Style.RESET_ALL}")
                
                elif command.startswith('broadcast '):
                    message = command[10:].strip()
                    broadcast_msg = {
                        'type': 'admin_broadcast',
                        'message': message
                    }
                    self.broadcast_message(broadcast_msg)
                    print(f"{Fore.GREEN}Сообщение отправлено всем клиентам{Style.RESET_ALL}")
                
                elif command == 'quit':
                    print(f"{Fore.YELLOW}Завершение работы сервера...{Style.RESET_ALL}")
                    self.stop()
                    break
                    
            except KeyboardInterrupt:
                self.stop()
                break
            except Exception as e:
                print(f"{Fore.RED}Ошибка в админ интерфейсе: {e}{Style.RESET_ALL}")
    
    def stop(self):
        """Остановка сервера"""
        self.running = False
        
        # Отключение всех клиентов
        for client_id in list(self.clients.keys()):
            self.disconnect_client(client_id)
        
        # Закрытие серверного сокета
        try:
            self.server_socket.close()
        except:
            pass
        
        print(f"{Fore.GREEN}VPN Сервер остановлен{Style.RESET_ALL}")

def main():
    """Главная функция"""
    print(f"{Fore.CYAN}=== VPN Сервер для игр ==={Style.RESET_ALL}")
    
    # Настройки сервера
    host = input("Введите хост (по умолчанию 0.0.0.0): ").strip() or '0.0.0.0'
    port = int(input("Введите порт (по умолчанию 5000): ").strip() or '5000')
    password = input("Введите пароль для шифрования (по умолчанию vpn_password): ").strip() or 'vpn_password'
    
    # Создание и запуск сервера
    server = VPNServer(host, port, password)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Получен сигнал прерывания{Style.RESET_ALL}")
        server.stop()

if __name__ == "__main__":
    main()
