#(Discovers and controls the Smart Light)
from zeroconf import Zeroconf, ServiceBrowser
import requests, time, socket
#helps convert technical network addresses into readable form

class Listener:    #This class “listens” for any smart devices that introduce themselves on the network.
    def __init__(self):
        self.services = {}

    def add_service(self, zeroconf, service_type, name):
        info = zeroconf.get_service_info(service_type, name)
        if info:
            address = socket.inet_ntoa(info.addresses[0])
            port = info.port
            self.services[name] = (address, port)
            print(f"[+] Found device: {name} at {address}:{port}")

    def update_service(self, zeroconf, service_type, name):  #future work
        pass

    def remove_service(self, zeroconf, service_type, name):   #if a device disappears (gets turned off)
        if name in self.services:
            del self.services[name]
            print(f"[-] Device removed: {name}")

def send_command(address, port, path, data=None):
    url = f"http://{address}:{port}{path}"
    start = time.time()
    resp = requests.post(url, json=data)
    end = time.time()   #latency
    try:
        print(f"[->] {path} -> {resp.json()} (Latency: {round((end-start)*1000, 2)} ms)")   #json format
    except Exception:
        print(f"[!] Non-JSON response from {url}: {resp.text}")

zeroconf = Zeroconf()    
listener = Listener()
ServiceBrowser(zeroconf, "_http._tcp.local.", listener)

print("[i] Scanning for devices for 5 seconds...")   #waiting for repsonse 
time.sleep(5)

if listener.services:
    name, (addr, port) = next(iter(listener.services.items()))
    print(f"[OK] Controlling {name}")
    send_command(addr, port, "/toggle")    #flip the light's current state (on/off)
    time.sleep(2)
    send_command(addr, port, "/set", {"power": "off"})   #explicitly set it to off
else:
    print("[!] No SmartLight devices found.")

zeroconf.close()
