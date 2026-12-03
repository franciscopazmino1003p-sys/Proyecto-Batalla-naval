# game_logic.py - Lógica del juego Batalla Naval
# Solo funciones con las reglas: aquí NO hay input ni print.
# La usan juego.py (modo local), server.py y client.py (modo en red).
#
# Estado del juego:
#   - Cada tablero es una LISTA de 5 filas (A-E); cada fila es una lista de 5 casillas (1-5).
#     Marcas: "~" = mar, "B" = barco, "X" = tocado, "O" = agua.
#   - La partida es un DICCIONARIO: {"tableros": [tablero_j1, tablero_j2], "ronda": 1}

LETRAS = "ABCDE"
NUMEROS = "12345"
TOTAL_BARCOS = 3
PUERTO = 5000


def crear_tablero():
    """Devuelve un tablero de 5 x 5 lleno de mar."""
    tablero = []
    for i in range(5):
        tablero.append(["~", "~", "~", "~", "~"])
    return tablero


def crear_partida():
    """Devuelve el estado de una partida nueva (DF1: inicializar el juego)."""
    return {"tableros": [crear_tablero(), crear_tablero()], "ronda": 1}


def convertir_casilla(texto):
    """Convierte 'B3' en [1, 2] (fila, columna). Si el formato no es válido, devuelve None."""
    texto = texto.strip().upper()
    if len(texto) != 2 or texto[0] not in LETRAS or texto[1] not in NUMEROS:
        return None
    return [LETRAS.index(texto[0]), NUMEROS.index(texto[1])]


def validar_barco(tablero, texto):
    """Revisa una casilla para poner un barco (DF2).
    Devuelve "OK", "FORMATO" o "REPETIDO_BARCO"."""
    posicion = convertir_casilla(texto)
    if posicion is None:
        return "FORMATO"
    if tablero[posicion[0]][posicion[1]] == "B":
        return "REPETIDO_BARCO"
    return "OK"


def colocar_barco(tablero, texto):
    """Pone un barco en una casilla que ya fue validada."""
    posicion = convertir_casilla(texto)
    tablero[posicion[0]][posicion[1]] = "B"


def lista_barcos(tablero):
    """Devuelve una lista con las casillas donde hay barcos, por ejemplo ['A1', 'C3', 'E5']."""
    casillas = []
    for i in range(5):
        for j in range(5):
            if tablero[i][j] == "B":
                casillas.append(LETRAS[i] + NUMEROS[j])
    return casillas


def validar_disparo(tablero_rival, texto):
    """Revisa un disparo (DF2): formato y casilla repetida.
    Devuelve "OK", "FORMATO" o "REPETIDO_DISPARO"."""
    posicion = convertir_casilla(texto)
    if posicion is None:
        return "FORMATO"
    casilla = tablero_rival[posicion[0]][posicion[1]]
    if casilla == "X" or casilla == "O":
        return "REPETIDO_DISPARO"
    return "OK"


def disparar(tablero_rival, texto):
    """Dispara a una casilla ya validada. Devuelve "TOCADO" o "AGUA"."""
    posicion = convertir_casilla(texto)
    fila = posicion[0]
    columna = posicion[1]
    if tablero_rival[fila][columna] == "B":
        tablero_rival[fila][columna] = "X"
        return "TOCADO"
    tablero_rival[fila][columna] = "O"
    return "AGUA"


def marcar_resultado(tablero, texto, resultado):
    """Anota un disparo cuyo resultado ya se conoce (lo usa el cliente en red)."""
    posicion = convertir_casilla(texto)
    if resultado == "TOCADO":
        tablero[posicion[0]][posicion[1]] = "X"
    else:
        tablero[posicion[0]][posicion[1]] = "O"


def contar_barcos(tablero):
    """Devuelve cuántos barcos quedan sin hundir en un tablero."""
    cantidad = 0
    for fila in tablero:
        for casilla in fila:
            if casilla == "B":
                cantidad = cantidad + 1
    return cantidad


def contar_tocados(tablero):
    """Devuelve cuántas casillas tocadas (X) hay en un tablero."""
    cantidad = 0
    for fila in tablero:
        for casilla in fila:
            if casilla == "X":
                cantidad = cantidad + 1
    return cantidad


def fin_partida(tablero1, tablero2):
    """Decide el resultado al final de cada ronda (DF3).
    Devuelve "EMPATE", "GANA1", "GANA2" o "CONTINUA"."""
    barcos1 = contar_barcos(tablero1)
    barcos2 = contar_barcos(tablero2)
    if barcos1 == 0 and barcos2 == 0:
        return "EMPATE"
    elif barcos2 == 0:
        return "GANA1"
    elif barcos1 == 0:
        return "GANA2"
    else:
        return "CONTINUA"


def mensaje_error(codigo, texto):
    """Devuelve el mensaje que se muestra cuando una jugada no es válida."""
    if codigo == "FORMATO":
        return "Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3)."
    elif codigo == "REPETIDO_BARCO":
        return "Ya tienes un barco en " + texto + ". Elige otra casilla."
    else:
        return "Ya disparaste a " + texto + ". Elige otra casilla."


def mensaje_disparo(texto, resultado):
    """Devuelve el mensaje de un disparo: '¡Tocado y hundido en B3!' o 'Agua en B3.'"""
    if resultado == "TOCADO":
        return "¡Tocado y hundido en " + texto + "!"
    return "Agua en " + texto + "."


def mensaje_final(resultado, ronda):
    """Devuelve el mensaje del final de la partida."""
    if resultado == "EMPATE":
        return "Empate: ambos jugadores hundieron los 3 barcos en la ronda " + str(ronda) + "."
    elif resultado == "GANA1":
        return "Ganador: Jugador 1"
    else:
        return "Ganador: Jugador 2"


def tablero_a_texto(tablero, esconder_barcos):
    """Devuelve el tablero como texto para mostrarlo.
    Si esconder_barcos es True, los barcos se ven como mar (así se ve el tablero del rival)."""
    texto = "    1 2 3 4 5\n"
    for i in range(5):
        texto = texto + "  " + LETRAS[i] + " "
        for j in range(5):
            marca = tablero[i][j]
            if esconder_barcos and marca == "B":
                marca = "~"
            texto = texto + marca + " "
        texto = texto + "\n"
    return texto
