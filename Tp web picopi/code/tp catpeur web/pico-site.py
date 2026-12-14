import network
import socket
import capteur # Utilise toujours ton fichier capteur.py

# --- CONFIGURATION RÉSEAU ---
SSID_AP = "Pico-Gyro-Bouton"
PASSWORD_AP = "pico12345"

def demarrer_reseau():
    ap = network.WLAN(network.AP_IF)
    ap.ifconfig(('192.168.4.2', '255.255.255.0', '192.168.4.2', '8.8.8.8'))
    ap.config(essid=SSID_AP, password=PASSWORD_AP)
    ap.active(True)
    return ap.ifconfig()[0]

def generer_page_html(gx, gy, gz):
    """ Page HTML avec un bouton de rafraîchissement """
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Pico Gyro Manuel</title>
        <style>
            body {{ background: #1a1a1a; color: white; font-family: sans-serif; text-align: center; padding-top: 50px; }}
            .data-box {{ border: 2px solid #00ffcc; display: inline-block; padding: 20px; border-radius: 15px; background: #222; margin: 10px; min-width: 80px; }}
            .val {{ font-size: 2em; color: #00ffcc; font-weight: bold; display: block; }}
            
            /* Style du bouton */
            .btn {{ 
                display: inline-block; margin-top: 30px; padding: 15px 30px; 
                font-size: 1.2em; color: white; background: #007bff; 
                text-decoration: none; border-radius: 50px; font-weight: bold;
                transition: background 0.3s;
            }}
            .btn:active {{ background: #0056b3; transform: scale(0.98); }}
        </style>
    </head>
    <body>
        <h1>Mesure Manuelle</h1>
        
        <div class="data-box">X<span class="val">{gx:.2f}</span></div>
        <div class="data-box">Y<span class="val">{gy:.2f}</span></div>
        <div class="data-box">Z<span class="val">{gz:.2f}</span></div>
        
        <br>
        <a href="/" class="btn">ACTUALISER LES DONNÉES</a>
        
        <p style="color: #666; margin-top: 30px;">Cliquez pour lire le gyroscope</p>
    </body>
    </html>
    """

# --- INITIALISATION ---
demarrer_reseau()
capteur.initialiser()

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(1)

print("Serveur prêt sur http://192.168.4.2")

while True:
    try:
        client, addr = s.accept()
        request = client.recv(1024)
        
        # On ne lit le capteur QUE lorsqu'une requête arrive (clic sur le bouton)
        gx, gy, gz = capteur.lire_gyro()
        
        response = generer_page_html(gx, gy, gz)
        client.send('HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n')
        client.sendall(response)
        client.close()
        
    except Exception as e:
        print("Erreur :", e)