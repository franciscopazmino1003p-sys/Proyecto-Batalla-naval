# client.py - CLIENTE del modo multijugador. Lo ejecuta el Jugador 2 (PC2: 192.168.50.11).
# Se conecta al servidor, envía su jugada, recibe el resultado y lo muestra.
# Sus funciones las usan la terminal (iniciar_cliente) y la ventana de juego.py.

import socket

import game_logic
from server import enviar, recibir    # las mismas funciones para enviar y recibir

IP_SERVIDOR = "192.168.50.10"         # IP de la PC1 según nuestro diseño de red


def conectar(ip):
    """Se conecta al servidor. Devuelve la conexión (espera máximo 5 segundos)."""
    conexion = socket.create_connection((ip, game_logic.PUERTO), timeout=5)
    conexion.settimeout(None)
    return conexion


def mensaje_barcos(tablero):
    """Arma el mensaje con mis barcos: 'BARCOS|A2,C5,E1'."""
    barcos = game_logic.lista_barcos(tablero)
    return "BARCOS|" + barcos[0] + "," + barcos[1] + "," + barcos[2]


def anotar_resultado(mi_tablero, disparos, mensaje):
    """Anota en mis tableros un mensaje JUGADOR1|... o RESULTADO|... del servidor.
    Devuelve [casilla, resultado] para mostrarlo."""
    partes = mensaje.split("|")
    if partes[0] == "JUGADOR1":
        game_logic.marcar_resultado(mi_tablero, partes[1], partes[2])     # me dispararon a mí
    else:
        game_logic.marcar_resultado(disparos, partes[1], partes[2])       # fue mi disparo
    return [partes[1], partes[2]]


# ----------------------------------------------------------------------
# PARTIDA EN LA TERMINAL
# ----------------------------------------------------------------------
def jugar_partida(conexion):
    import juego          # reutiliza pedir_barcos, pedir_disparo y mostrar_tableros
    mi_tablero = game_logic.crear_tablero()    # mis barcos y los disparos que recibo
    disparos = game_logic.crear_tablero()      # mis disparos al Jugador 1

    print("=== Eres el Jugador 2: esconde tus 3 barcos ===")
    juego.pedir_barcos(mi_tablero, 2)
    enviar(conexion, mensaje_barcos(mi_tablero))
    print("Esperando al Jugador 1...")
    recibir(conexion)                          # INICIO

    fin = "CONTINUA"
    while fin == "CONTINUA":
        # Recibir el disparo del Jugador 1
        print()
        print("Esperando el disparo del Jugador 1...")
        resultado = anotar_resultado(mi_tablero, disparos, recibir(conexion))
        print("Jugador 1: " + game_logic.mensaje_disparo(resultado[0], resultado[1]))
        if game_logic.contar_barcos(mi_tablero) == 0:
            print("El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.")

        # Mi disparo: si el servidor dice ERROR, vuelvo a disparar
        juego.mostrar_tableros(mi_tablero, disparos)
        enviar(conexion, "DISPARO|" + juego.pedir_disparo(disparos, 2))
        respuesta = recibir(conexion)
        while respuesta.startswith("ERROR"):
            print(respuesta.split("|")[1])
            enviar(conexion, "DISPARO|" + juego.pedir_disparo(disparos, 2))
            respuesta = recibir(conexion)
        resultado = anotar_resultado(mi_tablero, disparos, respuesta)
        print(game_logic.mensaje_disparo(resultado[0], resultado[1]))
        fin = respuesta.split("|")[3]

    print(game_logic.mensaje_final(fin, int(respuesta.split("|")[4])))


def iniciar_cliente():
    """Se conecta al servidor y juega en la terminal. Si alguien se va, no se cae."""
    ip = input("IP del servidor (Enter = " + IP_SERVIDOR + "): ").strip()
    if ip == "":
        ip = IP_SERVIDOR
    conexion = None
    try:
        conexion = conectar(ip)
        print("Conectado al servidor. Eres el Jugador 2.")
        jugar_partida(conexion)
    except (ConnectionError, OSError) as error:
        print("Error de red:", error)
    finally:
        if conexion is not None:
            conexion.close()


if __name__ == "__main__":
    iniciar_cliente()
