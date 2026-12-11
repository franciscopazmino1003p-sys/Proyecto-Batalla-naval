# server.py - SERVIDOR del modo multijugador. Lo ejecuta el Jugador 1 (PC1: 192.168.50.10).
# Crea el socket, espera la conexión, recibe la jugada del cliente,
# la procesa con las funciones de game_logic.py y envía el resultado.
# Sus funciones las usan la terminal (iniciar_servidor) y la ventana de juego.py.
#
# Mensajes (uno por línea, partes separadas con |):
#   Cliente -> Servidor: BARCOS|A2,C5,E1   DISPARO|B3
#   Servidor -> Cliente: INICIO   JUGADOR1|B3|TOCADO   ERROR|texto   RESULTADO|C4|AGUA|CONTINUA|ronda

import socket

import game_logic


# ----------------------------------------------------------------------
# RED: crear el socket, enviar y recibir
# ----------------------------------------------------------------------
def crear_servidor():
    """Crea el socket TCP y lo deja escuchando en el puerto 5000."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("0.0.0.0", game_logic.PUERTO))
    servidor.listen(1)
    return servidor


def mi_ip():
    """Devuelve la IP de esta computadora en la red (para dársela al Jugador 2)."""
    try:
        prueba = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        prueba.connect(("192.168.50.254", 80))
        ip = prueba.getsockname()[0]
        prueba.close()
        return ip
    except OSError:
        return "revisa tu IP con ipconfig o ip a"


def enviar(conexion, texto):
    """Envía un mensaje. El salto de línea marca dónde termina."""
    conexion.sendall((texto + "\n").encode("utf-8"))


def recibir(conexion):
    """Espera un mensaje completo (hasta el salto de línea).
    Si la conexión se cierra, el otro jugador se fue."""
    datos = b""
    letra = conexion.recv(1)
    while letra != b"\n":
        if letra == b"":
            raise ConnectionError("El rival se desconectó")
        datos = datos + letra
        letra = conexion.recv(1)
    return datos.decode("utf-8")


# ----------------------------------------------------------------------
# PROCESAR LAS JUGADAS DEL JUGADOR 2 (con game_logic)
# ----------------------------------------------------------------------
def guardar_barcos_j2(partida, mensaje):
    """Recibe 'BARCOS|A2,C5,E1' y pone esos barcos en el tablero del Jugador 2."""
    for casilla in mensaje.split("|")[1].split(","):
        game_logic.colocar_barco(partida["tableros"][1], casilla)


def disparo_j1(partida, casilla):
    """Procesa el disparo del Jugador 1 (ya validado). Devuelve el mensaje para el cliente."""
    disparo = game_logic.disparar(partida["tableros"][1], casilla)
    return "JUGADOR1|" + casilla + "|" + disparo


def procesar_disparo_j2(partida, mensaje):
    """Recibe 'DISPARO|B3', lo valida (DF2), lo procesa y decide el fin de la ronda (DF3).
    Devuelve el mensaje para el cliente: 'ERROR|...' o 'RESULTADO|...'."""
    casilla = mensaje.split("|")[1]
    tablero1 = partida["tableros"][0]
    validacion = game_logic.validar_disparo(tablero1, casilla)
    if validacion != "OK":
        return "ERROR|" + game_logic.mensaje_error(validacion, casilla)
    disparo = game_logic.disparar(tablero1, casilla)
    fin = game_logic.fin_partida(partida["tableros"][0], partida["tableros"][1])
    respuesta = (
        "RESULTADO|" + casilla + "|" + disparo + "|" + fin + "|" + str(partida["ronda"])
    )
    if fin == "CONTINUA":
        partida["ronda"] = partida["ronda"] + 1
    return respuesta


# ----------------------------------------------------------------------
# PARTIDA EN LA TERMINAL
# ----------------------------------------------------------------------
def jugar_partida(conexion):
    """Partida completa en la terminal. El servidor es el árbitro: guarda los dos tableros."""
    import juego  # reutiliza pedir_barcos, pedir_disparo y mostrar_tableros

    partida = game_logic.crear_partida()
    tablero1 = partida["tableros"][0]
    tablero2 = partida["tableros"][1]

    print("=== Eres el Jugador 1: esconde tus 3 barcos ===")
    juego.pedir_barcos(tablero1, 1)
    print("Esperando los barcos del Jugador 2...")
    guardar_barcos_j2(partida, recibir(conexion))
    enviar(conexion, "INICIO")

    fin = "CONTINUA"
    while fin == "CONTINUA":
        print()
        print("===== RONDA " + str(partida["ronda"]) + " =====")
        juego.mostrar_tableros(tablero1, tablero2)

        # Dispara el Jugador 1 (aquí)
        casilla = juego.pedir_disparo(tablero2, 1)
        mensaje = disparo_j1(partida, casilla)
        print(game_logic.mensaje_disparo(casilla, mensaje.split("|")[2]))
        enviar(conexion, mensaje)

        # Dispara el Jugador 2 (llega por la red)
        print("Esperando el disparo del Jugador 2...")
        respuesta = procesar_disparo_j2(partida, recibir(conexion))
        while respuesta.startswith("ERROR"):
            enviar(conexion, respuesta)
            respuesta = procesar_disparo_j2(partida, recibir(conexion))
        enviar(conexion, respuesta)
        partes = respuesta.split("|")  # RESULTADO|C4|AGUA|CONTINUA|1
        print("Jugador 2: " + game_logic.mensaje_disparo(partes[1], partes[2]))
        fin = partes[3]

    print(game_logic.mensaje_final(fin, int(partes[4])))


def iniciar_servidor():
    """Crea el servidor, espera al Jugador 2 y juega en la terminal. Si alguien se va, no se cae."""
    servidor = None
    conexion = None
    try:
        servidor = crear_servidor()
        print(
            "Tu IP: "
            + mi_ip()
            + " · Esperando al Jugador 2 en el puerto "
            + str(game_logic.PUERTO)
            + "..."
        )
        conexion, direccion = servidor.accept()
        print("Jugador 2 conectado desde " + direccion[0])
        jugar_partida(conexion)
    except (ConnectionError, OSError) as error:
        print("Error de red:", error)
    finally:
        if conexion is not None:
            conexion.close()
        if servidor is not None:
            servidor.close()


if __name__ == "__main__":
    iniciar_servidor()
