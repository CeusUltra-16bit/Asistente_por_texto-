
import ast
import json
import operator
import random
import urllib.parse
import urllib.request
from datetime import datetime

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


# ---------------------------------------------------------------- HORA Y FECHA
def decir_hora():
    ahora = datetime.now()
    print(f"Son las {ahora.strftime('%H:%M')}.")


def decir_fecha():
    hoy = datetime.now()
    print(f"Hoy es {DIAS[hoy.weekday()]} {hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}.")


# ----------------------------------------------------------------- CALCULADORA
# Operaciones permitidas. Usar ast en vez de eval() evita ejecutar código peligroso.
OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _evaluar(nodo):
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES:
        return OPERADORES[type(nodo.op)](_evaluar(nodo.left), _evaluar(nodo.right))
    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES:
        return OPERADORES[type(nodo.op)](_evaluar(nodo.operand))
    raise ValueError("expresión no permitida")


def calculadora():
    print("Calculadora. Escribe una operación (ej: 5 + 3 * 2, 2 ** 8, 10 / 4).")
    print("Escribe 'salir' para volver al menú.")
    while True:
        texto = input("Calculadora > ").strip().lower()
        if texto in ("salir", "volver", "menu", "menú"):
            break
        if not texto:
            continue
        # Acepta "x" y "," como símbolos comunes
        texto = texto.replace("x", "*").replace(",", ".").replace("^", "**")
        try:
            resultado = _evaluar(ast.parse(texto, mode="eval").body)
            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)
            print(f"Resultado: {resultado}")
        except ZeroDivisionError:
            print("No se puede dividir entre cero.")
        except (ValueError, SyntaxError, OverflowError):
            print("No entendí esa operación. Prueba algo como: 12 * (3 + 4)")


# ----------------------------------------------------------------------- CLIMA
# Usa Open-Meteo (gratis, sin clave de API). Necesita internet.
CODIGOS_CLIMA = {
    0: "despejado", 1: "mayormente despejado", 2: "parcialmente nublado", 3: "nublado",
    45: "niebla", 48: "niebla con escarcha",
    51: "llovizna ligera", 53: "llovizna", 55: "llovizna fuerte",
    61: "lluvia ligera", 63: "lluvia", 65: "lluvia fuerte",
    80: "chubascos ligeros", 81: "chubascos", 82: "chubascos fuertes",
    95: "tormenta eléctrica", 96: "tormenta con granizo", 99: "tormenta fuerte con granizo",
}


def _pedir_json(url):
    with urllib.request.urlopen(url, timeout=10) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


def clima():
    ciudad = input("¿De qué ciudad? (Enter para Guayaquil): ").strip() or "Guayaquil"
    try:
        q = urllib.parse.quote(ciudad)
        geo = _pedir_json(
            f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=es"
        )
        if not geo.get("results"):
            print(f"No encontré la ciudad '{ciudad}'.")
            return
        lugar = geo["results"][0]
        datos = _pedir_json(
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lugar['latitude']}&longitude={lugar['longitude']}"
            "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        )
        actual = datos["current"]
        estado = CODIGOS_CLIMA.get(actual["weather_code"], "condición desconocida")
        pais = lugar.get("country", "")
        print(f"Clima en {lugar['name']}, {pais}:")
        print(f"  Estado: {estado}")
        print(f"  Temperatura: {actual['temperature_2m']} °C")
        print(f"  Humedad: {actual['relative_humidity_2m']} %")
        print(f"  Viento: {actual['wind_speed_10m']} km/h")
    except Exception:
        print("No pude obtener el clima. Revisa tu conexión a internet e intenta de nuevo.")


# ----------------------------------------------------------- PIEDRA PAPEL TIJERA
def piedra_papel_tijera():
    opciones = ["piedra", "papel", "tijera"]
    # Cada opción le gana a la que tiene como valor
    gana_a = {"piedra": "tijera", "papel": "piedra", "tijera": "papel"}
    puntos_jugador = 0
    puntos_asistente = 0

    print("Piedra, papel o tijera. Escribe 'salir' para terminar.")
    while True:
        jugada = input("Tu jugada (piedra/papel/tijera): ").strip().lower()
        if jugada == "salir":
            break
        if jugada not in opciones:
            print("Jugada no válida. Escribe piedra, papel o tijera.")
            continue

        asistente = random.choice(opciones)
        print(f"Yo elegí: {asistente}")

        if jugada == asistente:
            print("¡Empate!")
        elif gana_a[jugada] == asistente:
            puntos_jugador += 1
            print("¡Ganaste esta ronda!")
        else:
            puntos_asistente += 1
            print("Gané yo esta ronda.")
        print(f"Marcador -> Tú: {puntos_jugador} | Yo: {puntos_asistente}")

    print(f"Marcador final -> Tú: {puntos_jugador} | Yo: {puntos_asistente}")


# ------------------------------------------------------------------------ MENÚ
MENU = {
    "1": ("Calculadora", calculadora),
    "2": ("Clima", clima),
    "3": ("¿Qué día es hoy?", decir_fecha),
    "4": ("¿Qué hora es?", decir_hora),
    "5": ("Piedra, papel o tijera", piedra_papel_tijera),
}


def mostrar_menu():
    print("\n¿Qué desea hacer?")
    for clave, (nombre, _) in MENU.items():
        print(f"  {clave}. {nombre}")
    print("  0. Salir")


def main():
    print("=== JARVIS (modo texto) ===")
    while True:
        mostrar_menu()
        opcion = input("> ").strip()
        if opcion == "0":
            print("Hasta luego.")
            break
        if opcion in MENU:
            print()
            MENU[opcion][1]()
        else:
            print("Opción no válida. Elige un número del menú.")


if __name__ == "__main__":
    main()