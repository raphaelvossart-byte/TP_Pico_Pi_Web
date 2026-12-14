# Fichier : capteur.py
from machine import Pin, I2C
import ustruct

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)
ADDR = 0x68

def initialiser():
    """Prépare le matériel"""
    try:
        i2c.writeto_mem(ADDR, 0x6B, b'\x00')
        return True
    except:
        return False

def lire_gyro():
    """Renvoie les données propres"""
    try:
        raw = i2c.readfrom_mem(ADDR, 0x43, 6)
        v = ustruct.unpack('>hhh', raw)
        return (v[0]/131.0, v[1]/131.0, v[2]/131.0)
    except:
        return (0, 0, 0)