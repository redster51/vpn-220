#!/usr/bin/env python3
"""
Утилита для настройки сетевых параметров VPN
"""

import socket
import subprocess
import platform
import psutil
import netifaces
from colorama import init, Fore, Style

init()

class NetworkSetup:
    def __init__(self):
        self.system = platform.system()
    
    def get_local_ip(self):
        """Получение локального IP адреса"""
        try:
            # Создаем временное соединение для определения IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "127.0.0.1"
    
    def get_public_ip(self):
        """Получение публичного IP адреса"""
        try:
            import urllib.request
            with urllib.request.urlopen('https://api.ipify.org') as response:
                return response.read().decode('utf-8')
        except Exception:
            return "Не удалось определить"
    
    def check_port(self, port):
        """Проверка доступности порта"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            return result != 0  # True если порт свободен
        except Exception:
            return False
    
    def get_network_interfaces(self):
        """Получение списка сетевых интерфейсов"""
        interfaces = []
        try:
            for iface in netifaces.interfaces():
                addrs = netifaces.ifaddresses(iface)
                if netifaces.AF_INET in addrs:
                    for addr_info in addrs[netifaces.AF_INET]:
                        ip = addr_info['addr']
                        if not ip.startswith('127.'):
                            interfaces.append({
                                'name': iface,
                                'ip': ip,
                                'netmask': addr_info.get('netmask', 'Unknown')
                            })
        except Exception as e:
            print(f"{Fore.RED}Ошибка получения сетевых интерфейсов: {e}{Style.RESET_ALL}")
        
        return interfaces
    
    def test_connectivity(self, host, port):
        """Тест подключения к серверу"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    def show_network_info(self):
        """Отображение информации о сети"""
        print(f"{Fore.CYAN}=== Информация о сети ==={Style.RESET_ALL}")
        
        # Локальный IP
        local_ip = self.get_local_ip()
        print(f"{Fore.GREEN}Локальный IP:{Style.RESET_ALL} {local_ip}")
        
        # Публичный IP
        public_ip = self.get_public_ip()
        print(f"{Fore.GREEN}Публичный IP:{Style.RESET_ALL} {public_ip}")
        
        # Сетевые интерфейсы
        print(f"\n{Fore.YELLOW}Сетевые интерфейсы:{Style.RESET_ALL}")
        interfaces = self.get_network_interfaces()
        for iface in interfaces:
            print(f"  {iface['name']}: {iface['ip']}/{iface['netmask']}")
        
        # Проверка портов
        print(f"\n{Fore.YELLOW}Проверка портов:{Style.RESET_ALL}")
        common_ports = [5000, 8080, 9000, 12345]
        for port in common_ports:
            status = "Свободен" if self.check_port(port) else "Занят"
            color = Fore.GREEN if self.check_port(port) else Fore.RED
            print(f"  Порт {port}: {color}{status}{Style.RESET_ALL}")
    
    def setup_firewall_rules(self, port):
        """Настройка правил файрвола (только для Windows)"""
        if self.system != "Windows":
            print(f"{Fore.YELLOW}Настройка файрвола доступна только в Windows{Style.RESET_ALL}")
            return False
        
        try:
            # Добавление правила для входящих подключений
            cmd_in = f'netsh advfirewall firewall add rule name="VPN Server {port}" dir=in action=allow protocol=TCP localport={port}'
            subprocess.run(cmd_in, shell=True, check=True)
            
            # Добавление правила для исходящих подключений
            cmd_out = f'netsh advfirewall firewall add rule name="VPN Server {port}" dir=out action=allow protocol=TCP localport={port}'
            subprocess.run(cmd_out, shell=True, check=True)
            
            print(f"{Fore.GREEN}Правила файрвола добавлены для порта {port}{Style.RESET_ALL}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"{Fore.RED}Ошибка настройки файрвола: {e}{Style.RESET_ALL}")
            return False
    
    def remove_firewall_rules(self, port):
        """Удаление правил файрвола"""
        if self.system != "Windows":
            print(f"{Fore.YELLOW}Удаление правил файрвола доступно только в Windows{Style.RESET_ALL}")
            return False
        
        try:
            # Удаление правил
            cmd = f'netsh advfirewall firewall delete rule name="VPN Server {port}"'
            subprocess.run(cmd, shell=True, check=True)
            
            print(f"{Fore.GREEN}Правила файрвола удалены для порта {port}{Style.RESET_ALL}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"{Fore.RED}Ошибка удаления правил файрвола: {e}{Style.RESET_ALL}")
            return False
    
    def test_server_connection(self, host, port):
        """Тест подключения к серверу"""
        print(f"{Fore.CYAN}Тестирование подключения к {host}:{port}...{Style.RESET_ALL}")
        
        if self.test_connectivity(host, port):
            print(f"{Fore.GREEN}✓ Подключение успешно!{Style.RESET_ALL}")
            return True
        else:
            print(f"{Fore.RED}✗ Подключение не удалось{Style.RESET_ALL}")
            return False
    
    def generate_config(self, server_ip, port, password):
        """Генерация конфигурационного файла"""
        config = f"""
# Конфигурация VPN клиента
SERVER_HOST = "{server_ip}"
SERVER_PORT = {port}
PASSWORD = "{password}"

# Инструкции по использованию:
# 1. Запустите: python vpn_client.py
# 2. Введите данные выше при запросе
# 3. Используйте команды: chat, game, status, quit
"""
        
        with open('vpn_config.txt', 'w', encoding='utf-8') as f:
            f.write(config)
        
        print(f"{Fore.GREEN}Конфигурация сохранена в vpn_config.txt{Style.RESET_ALL}")

def main():
    """Главная функция"""
    print(f"{Fore.CYAN}=== Настройка сети для VPN ==={Style.RESET_ALL}")
    
    setup = NetworkSetup()
    
    while True:
        print(f"\n{Fore.YELLOW}Выберите действие:{Style.RESET_ALL}")
        print("1. Показать информацию о сети")
        print("2. Проверить подключение к серверу")
        print("3. Настроить файрвол (Windows)")
        print("4. Удалить правила файрвола (Windows)")
        print("5. Сгенерировать конфигурацию")
        print("6. Выход")
        
        try:
            choice = input(f"\n{Fore.CYAN}Выберите опцию (1-6): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                setup.show_network_info()
                
            elif choice == '2':
                host = input("Введите адрес сервера: ").strip()
                port = int(input("Введите порт сервера: ").strip() or '5000')
                setup.test_server_connection(host, port)
                
            elif choice == '3':
                port = int(input("Введите порт для настройки файрвола: ").strip() or '5000')
                setup.setup_firewall_rules(port)
                
            elif choice == '4':
                port = int(input("Введите порт для удаления правил файрвола: ").strip() or '5000')
                setup.remove_firewall_rules(port)
                
            elif choice == '5':
                server_ip = input("Введите IP сервера: ").strip()
                port = int(input("Введите порт сервера: ").strip() or '5000')
                password = input("Введите пароль: ").strip()
                setup.generate_config(server_ip, port, password)
                
            elif choice == '6':
                print(f"{Fore.YELLOW}До свидания!{Style.RESET_ALL}")
                break
                
            else:
                print(f"{Fore.RED}Неверный выбор. Попробуйте снова.{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Операция прервана пользователем{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"{Fore.RED}Ошибка: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
