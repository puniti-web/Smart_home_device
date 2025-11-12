#(Smart Light device – announces itself via Zeroconf & accepts commands)
from flask import Flask, jsonify, request, render_template
from zeroconf import ServiceInfo, Zeroconf
import socket

app = Flask(__name__)
light_state = {"power": "off"}   #we start with off

# Zeroconf registration
def get_local_ip():
    """Get the local IP address"""
    try:
        # Try to get IP by connecting to a remote address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # Doesn't actually connect, just determines the best interface
            s.connect(('8.8.8.8', 80))
            ip = s.getsockname()[0]
        except Exception:
            ip = socket.gethostbyname(socket.gethostname())
        finally:
            s.close()
        return ip
    except Exception as e:
        print(f"Warning: Could not determine local IP: {e}")
        return "127.0.0.1"

zeroconf = Zeroconf()
local_ip = get_local_ip()

try:
    service_info = ServiceInfo(
        "_http._tcp.local.",
        "SmartLight._http._tcp.local.",
        addresses=[socket.inet_aton(local_ip)],
        port=5000,
        properties={b"model": b"FlaskLight"},
    )
    zeroconf.register_service(service_info)
    print(f"[Zeroconf] SmartLight registered at {local_ip}:5000")
except Exception as e:
    print(f"Warning: Zeroconf registration failed: {e}")
    print("Server will still work, but device discovery may not function.")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/toggle", methods=["POST"])
def toggle_light():
    light_state["power"] = "on" if light_state["power"] == "off" else "off"
    return jsonify(light_state)

@app.route("/set", methods=["POST"])
def set_light():
    data = request.get_json(force=True, silent=True) or {}
    if "power" in data:
        light_state["power"] = data["power"]
        return jsonify({"status": f"Light turned {light_state['power']}"})
    else:
        light_state["power"] = "on" if light_state["power"] == "off" else "off"
        return jsonify({"status": f"Light toggled to {light_state['power']}"})

@app.route("/status", methods=["GET"])
def get_status():
    return jsonify(light_state)

if __name__ == "__main__":
    try:
        print("\n" + "="*50)
        print("🚀 Smart Light Server Starting...")
        print("="*50)
        print(f"📍 Server URL: http://127.0.0.1:5000")
        print(f"📍 Network URL: http://{local_ip}:5000")
        print("="*50 + "\n")
        app.run(host="0.0.0.0", port=5000, debug=True)
    finally:
        try:
            zeroconf.unregister_service(service_info)
        except:
            pass
        zeroconf.close()
