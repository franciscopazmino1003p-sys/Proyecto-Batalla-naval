# juego.py - Punto de entrada: menú (DF1) y partida en modo local.
# Aquí está toda la interacción con el usuario (ventana, input y print).
# Las reglas del juego están en game_logic.py.
# Ejecutar: python juego.py   (en Mac o Linux: python3 juego.py)
#
# Al ejecutarlo se abre una VENTANA con el menú, el modo local y el modo en red (con clic).
# La ventana solo se cierra al elegir "Salir".
# Si la computadora no tiene ventanas (por ejemplo Ubuntu Server), se usa el menú de consola.

import random

import game_logic
import server
import client

# tkinter dibuja las ventanas. Si no está instalado, se usa el menú de consola.
try:
    import tkinter as tk
except ImportError:
    tk = None


def mostrar_tableros(propio, rival):
    """Muestra mi tablero y mis disparos al rival (sin ver sus barcos)."""
    print("Tu tablero:")
    print(game_logic.tablero_a_texto(propio, False))
    print("Tus disparos:")
    print(game_logic.tablero_a_texto(rival, True))


def pasar_computadora(jugador):
    """Tapa la pantalla para que el otro jugador no vea los barcos."""
    print("\n" * 40)
    input("Pasa la computadora al Jugador " + str(jugador) + " y presiona Enter.")


def pedir_barcos(tablero, jugador):
    """Pide los 3 barcos de un jugador y los valida (sirve para los dos jugadores)."""
    colocados = 0
    while colocados < game_logic.TOTAL_BARCOS:
        print(game_logic.tablero_a_texto(tablero, False))
        texto = (
            input(
                "Jugador "
                + str(jugador)
                + ", casilla del barco "
                + str(colocados + 1)
                + " de 3 (ejemplo: B3): "
            )
            .strip()
            .upper()
        )
        resultado = game_logic.validar_barco(tablero, texto)
        if resultado == "OK":
            game_logic.colocar_barco(tablero, texto)
            colocados = colocados + 1
        else:
            print(game_logic.mensaje_error(resultado, texto))
    print(game_logic.tablero_a_texto(tablero, False))


def pedir_disparo(tablero_rival, jugador):
    """Pide un disparo y lo vuelve a pedir mientras sea inválido (DF2).
    Sirve para los dos jugadores. Devuelve la casilla válida, por ejemplo 'B3'."""
    texto = (
        input(
            "Jugador "
            + str(jugador)
            + ", escribe la casilla a disparar (ejemplo: B3): "
        )
        .strip()
        .upper()
    )
    resultado = game_logic.validar_disparo(tablero_rival, texto)
    while resultado != "OK":
        print(game_logic.mensaje_error(resultado, texto))
        texto = (
            input(
                "Jugador "
                + str(jugador)
                + ", escribe la casilla a disparar (ejemplo: B3): "
            )
            .strip()
            .upper()
        )
        resultado = game_logic.validar_disparo(tablero_rival, texto)
    return texto


def jugar_turno(partida, jugador):
    """Un turno completo del modo local (sirve para los dos jugadores)."""
    propio = partida["tableros"][jugador - 1]
    rival = partida["tableros"][
        2 - jugador
    ]  # Jugador 1 -> tablero 2, Jugador 2 -> tablero 1

    pasar_computadora(jugador)
    print(
        "----- Ronda "
        + str(partida["ronda"])
        + " - Turno del Jugador "
        + str(jugador)
        + " -----"
    )
    if jugador == 2 and game_logic.contar_barcos(propio) == 0:
        print(
            "El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar."
        )
    mostrar_tableros(propio, rival)
    print(
        "Barcos restantes del Jugador 1: "
        + str(game_logic.contar_barcos(partida["tableros"][0]))
    )
    print(
        "Barcos restantes del Jugador 2: "
        + str(game_logic.contar_barcos(partida["tableros"][1]))
    )

    casilla = pedir_disparo(rival, jugador)
    resultado = game_logic.disparar(rival, casilla)
    print(game_logic.mensaje_disparo(casilla, resultado))
    input("Presiona Enter para terminar tu turno.")


def jugar_local():
    """Partida completa en la misma computadora."""
    partida = game_logic.crear_partida()

    # 1. Cada jugador esconde sus barcos
    for jugador in [1, 2]:
        pasar_computadora(jugador)
        pedir_barcos(partida["tableros"][jugador - 1], jugador)
        input("Presiona Enter para ocultar tu tablero.")

    # 2. Rondas: dispara el Jugador 1 y después el Jugador 2
    resultado = "CONTINUA"
    while resultado == "CONTINUA":
        for jugador in [1, 2]:
            jugar_turno(partida, jugador)
        # 3. Al final de la ronda se decide el resultado (DF3)
        resultado = game_logic.fin_partida(
            partida["tableros"][0], partida["tableros"][1]
        )
        if resultado == "CONTINUA":
            partida["ronda"] = partida["ronda"] + 1

    print("\n" * 40)
    print(game_logic.mensaje_final(resultado, partida["ronda"]))


def preguntar_otra_partida():
    """Pregunta si se juega otra vez. Solo acepta S o N. Devuelve True o False."""
    respuesta = input("¿Jugar otra partida? (S/N) ").strip().upper()
    while respuesta != "S" and respuesta != "N":
        print("Respuesta inválida. Escribe S o N.")
        respuesta = input("¿Jugar otra partida? (S/N) ").strip().upper()
    return respuesta == "S"


# ======================================================================
# MODO CONSOLA (se usa si no hay ventanas, y para preguntar en el modo en red)
# ======================================================================
def menu_consola():
    """Menú principal en la consola (DF1): se repite hasta elegir Salir."""
    opcion = 0
    while opcion != 2:
        print()
        print("=== BATALLA NAVAL ===  1. Jugar   2. Salir")
        opcion = pedir_numero("Elige una opción: ", 2)

        if opcion == 1:
            print(
                "1. Local (misma computadora)   2. Crear partida en red (Jugador 1)   3. Unirse a partida en red (Jugador 2)"
            )
            modo = pedir_numero("Elige el modo: ", 3)
            if modo == 1:
                otra = True
                while otra:
                    jugar_local()
                    otra = preguntar_otra_partida()
                print("Gracias por jugar.")
            elif modo == 2:
                server.iniciar_servidor()
            else:
                client.iniciar_cliente()
        else:
            print("Saliendo del juego...")
    # pedir_numero (al final del archivo) convierte la opción con int()
    # dentro de try/except ValueError: si escriben letras, nada o un
    # número fuera de rango, dice qué escribir y lo vuelve a pedir,
    # sin cerrar el programa con un error.


# ======================================================================
# MODO VENTANA (tkinter)
# ======================================================================
FONDO = "#0b2545"
BLANCO = "#ffffff"
AZUL_J1 = "#4ea8de"
NARANJA_J2 = "#f4a261"
VERDE = "#2ecc71"
ROJO = "#ff6b6b"
AMARILLO = "#f1c40f"
COLORES_CASILLA = {"~": "#1f6fb2", "B": "#7f8c8d", "X": "#e63946", "O": "#a8dadc"}

FRASES_ACIERTO = [
    "¡Tocado! Tu flota tiene menos defensa que un castillo de arena en marea alta.",
    "¡Directo al blanco! ¿Seguro que no estacionaste tus barcos en fila india?",
    "¡Boom! Otro barco al fondo... ve sacando el snorkel y el flotador de patito.",
    "¡Acierto! Mi radar funciona mejor que tu estrategia para esconder barcos.",
    "¡Impacto confirmado! Ese barco ya es historia... y arrecife artificial.",
    "¡Tocado! Si sigues así, el océano va a quedar desierto y yo sin puntería.",
    "¡En el clavo! ¿Le pusiste GPS a tus barcos para que me digan dónde están?",
    "¡Golpe directo! Tu capitán acaba de renunciar y pidió asilo en una balsa.",
    "¡Boom! Un disparo más y en vez de batalla naval vamos a jugar a los submarinos hundidos.",
    "¡Acerté! Me siento como almirante con puntería láser... y tú como blanco fácil.",
]
FRASES_FALLO = [
    "¡Fallaste! Ni siquiera le atinaste al océano, le diste a un charco.",
    "¡Fallaste! Tu puntería necesita lentes de aumento y un milagro.",
    "¡Fallaste! Ahí no había ni un barco, ni un pez, ni una burbuja.",
    "¡Fallaste! Qué manera tan elegante de regalarme otro turno.",
    "¡Fallaste! Te juro que el agua se quitó para no mancharse con tu tiro.",
    "¡Fallaste! Si así disparas, tus barcos están a salvo... de ti mismo.",
    "¡Fallaste! Hasta el torpedo se devolvió de la vergüenza.",
    "¡Fallaste! Buen intento, casi le das a la nada absoluta.",
    "¡Fallaste! Ya mejor di que estás regando el mar.",
    "¡Fallaste! Otra vez será, campeón de los tiros al aire.",
]

# Todo el estado de la ventana se guarda en este diccionario
estado = {
    "modo": "local",  # "local" o "red"
    "partida": None,  # diccionario de game_logic.crear_partida()
    "jugador": 1,  # local: jugador que tiene la computadora
    "fase": "colocar",  # "colocar" o "disparar"
    "ya_disparo": False,
    "mensaje": "",
    "frase": "",
    "color": BLANCO,
    # Solo para el modo en red:
    "yo": 1,  # 1 = servidor (Jugador 1), 2 = cliente (Jugador 2)
    "mio": None,  # mi tablero
    "rival": None,  # tablero del rival (el cliente solo guarda sus disparos)
    "ronda": 1,
    "mi_turno": False,
    "yo_listo": False,
    "rival_listo": False,
    "servidor": None,  # socket que espera conexiones (solo el Jugador 1)
    "conexion": None,  # conexión con el otro jugador
    "pendiente": b"",  # pedazos de mensajes que todavía no terminan
}
ventana = None
marco = None
caja_ip = None


# ----------------------------------------------------------------------
# DIBUJAR
# ----------------------------------------------------------------------
def color_del_jugador(jugador):
    if jugador == 1:
        return AZUL_J1
    return NARANJA_J2


def borrar_pantalla():
    for elemento in marco.winfo_children():
        elemento.destroy()


def poner_texto(donde, contenido, tamano, color):
    tk.Label(
        donde,
        text=contenido,
        font=("Segoe UI", tamano, "bold"),
        fg=color,
        bg=FONDO,
        wraplength=1000,
    ).pack(pady=4)


def poner_boton(contenido, funcion, color):
    tk.Button(
        marco,
        text=contenido,
        command=funcion,
        font=("Segoe UI", 16, "bold"),
        bg=color,
        fg=FONDO,
        padx=24,
        pady=8,
        width=30,
        cursor="hand2",
    ).pack(pady=8)


def dibujar_tablero(donde, tablero, esconder_barcos, se_puede_clic):
    """Dibuja un tablero de 5 x 5. Si se_puede_clic es True, cada casilla responde al clic."""
    cuadro = tk.Frame(donde, bg=FONDO)
    cuadro.pack(pady=6)
    for j in range(5):
        tk.Label(
            cuadro,
            text=game_logic.NUMEROS[j],
            font=("Segoe UI", 16, "bold"),
            fg=BLANCO,
            bg=FONDO,
        ).grid(row=0, column=j + 1)
    for i in range(5):
        tk.Label(
            cuadro,
            text=game_logic.LETRAS[i],
            font=("Segoe UI", 16, "bold"),
            fg=BLANCO,
            bg=FONDO,
            width=2,
        ).grid(row=i + 1, column=0)
        for j in range(5):
            marca = tablero[i][j]
            if esconder_barcos and marca == "B":
                marca = "~"
            texto = marca
            if marca == "~":
                texto = ""
            casilla = tk.Label(
                cuadro,
                text=texto,
                font=("Segoe UI", 20, "bold"),
                bg=COLORES_CASILLA[marca],
                fg=BLANCO,
                width=4,
                height=2,
                relief="raised",
            )
            casilla.grid(row=i + 1, column=j + 1, padx=2, pady=2)
            if se_puede_clic:
                casilla.nombre = (
                    game_logic.LETRAS[i] + game_logic.NUMEROS[j]
                )  # por ejemplo "B3"
                casilla.configure(cursor="hand2")
                casilla.bind("<Button-1>", clic_en_casilla)


def dos_tableros(
    propio, rival, titulo_rival, color_titulo, se_puede_clic, texto_propio, texto_rival
):
    """Mi tablero a la izquierda y el del rival (con sus barcos escondidos) a la derecha."""
    zona = tk.Frame(marco, bg=FONDO)
    zona.pack(pady=6)
    izquierda = tk.Frame(zona, bg=FONDO)
    izquierda.pack(side="left", padx=30)
    poner_texto(izquierda, "Tu tablero", 18, BLANCO)
    dibujar_tablero(izquierda, propio, False, False)
    poner_texto(izquierda, texto_propio, 14, BLANCO)
    derecha = tk.Frame(zona, bg=FONDO)
    derecha.pack(side="left", padx=30)
    poner_texto(derecha, titulo_rival, 18, color_titulo)
    dibujar_tablero(derecha, rival, True, se_puede_clic)
    poner_texto(derecha, texto_rival, 14, BLANCO)


def mostrar_disparo(quien, casilla, resultado):
    """Guarda el mensaje de un disparo con una frase al azar."""
    estado["mensaje"] = quien + game_logic.mensaje_disparo(casilla, resultado)
    if resultado == "TOCADO":
        estado["frase"] = random.choice(FRASES_ACIERTO)
        estado["color"] = VERDE
    else:
        estado["frase"] = random.choice(FRASES_FALLO)
        estado["color"] = COLORES_CASILLA["O"]


def mostrar_error(texto):
    estado["mensaje"] = texto
    estado["frase"] = ""
    estado["color"] = ROJO


def pantalla_aviso(titulo, color, detalle):
    """Pantalla simple con un aviso y el botón para volver al menú."""
    borrar_pantalla()
    poner_texto(marco, titulo, 30, color)
    poner_texto(marco, detalle, 18, BLANCO)
    poner_boton("Volver al menú", pantalla_menu, AZUL_J1)


def pantalla_final(resultado, ronda, tablero1, tablero2, titulo1, titulo2, es_local):
    """Muestra el ganador o el empate y los dos tableros."""
    borrar_pantalla()
    if resultado == "GANA1":
        color = AZUL_J1
    elif resultado == "GANA2":
        color = NARANJA_J2
    else:
        color = AMARILLO
    poner_texto(marco, game_logic.mensaje_final(resultado, ronda), 36, color)
    poner_texto(marco, estado["mensaje"], 16, estado["color"])
    zona = tk.Frame(marco, bg=FONDO)
    zona.pack(pady=10)
    for datos in [[tablero1, titulo1, AZUL_J1], [tablero2, titulo2, NARANJA_J2]]:
        lado = tk.Frame(zona, bg=FONDO)
        lado.pack(side="left", padx=30)
        poner_texto(lado, datos[1], 16, datos[2])
        dibujar_tablero(lado, datos[0], False, False)
    if es_local:
        poner_boton("Jugar otra partida", empezar_local, VERDE)
    poner_boton("Volver al menú", pantalla_menu, ROJO)


# ----------------------------------------------------------------------
# MENÚ (DF1)
# ----------------------------------------------------------------------
def pantalla_menu():
    cerrar_red()
    borrar_pantalla()
    poner_texto(marco, "BATALLA NAVAL", 48, AZUL_J1)
    poner_texto(marco, "Tablero de 5 x 5 · 3 barcos por jugador", 16, BLANCO)
    poner_boton("Jugar en esta computadora", empezar_local, VERDE)
    poner_boton("Crear partida en red (Jugador 1)", red_crear, AZUL_J1)
    poner_boton("Unirse a partida en red (Jugador 2)", red_unirse, NARANJA_J2)
    poner_boton("Salir", salir, ROJO)


def salir():
    """La ventana solo se cierra aquí (o con la X)."""
    cerrar_red()
    ventana.destroy()


def clic_en_casilla(evento):
    """Todos los clics en el tablero llegan aquí."""
    if estado["modo"] == "local":
        clic_local(evento.widget.nombre)
    else:
        clic_red(evento.widget.nombre)


# ----------------------------------------------------------------------
# MODO LOCAL EN LA VENTANA
# ----------------------------------------------------------------------
def empezar_local():
    estado["modo"] = "local"
    estado["partida"] = game_logic.crear_partida()
    estado["jugador"] = 1
    estado["fase"] = "colocar"
    estado["ya_disparo"] = False
    estado["mensaje"] = ""
    estado["frase"] = ""
    pantalla_pasar()


def pantalla_pasar():
    """Tapa los tableros mientras se pasa la computadora."""
    borrar_pantalla()
    jugador = estado["jugador"]
    poner_texto(marco, "Pasa la computadora al", 26, BLANCO)
    poner_texto(marco, "Jugador " + str(jugador), 54, color_del_jugador(jugador))
    poner_texto(marco, "El otro jugador no debe mirar la pantalla.", 16, BLANCO)
    poner_boton(
        "Soy el Jugador " + str(jugador) + ", continuar",
        continuar,
        color_del_jugador(jugador),
    )


def continuar():
    if estado["fase"] == "colocar":
        pantalla_colocar()
    else:
        pantalla_turno()


def pantalla_colocar():
    """Esconder los 3 barcos (sirve para el modo local y el modo en red)."""
    borrar_pantalla()
    if estado["modo"] == "local":
        jugador = estado["jugador"]
        tablero = estado["partida"]["tableros"][jugador - 1]
    else:
        jugador = estado["yo"]
        tablero = estado["mio"]
    colocados = game_logic.contar_barcos(tablero)
    poner_texto(
        marco,
        "Jugador " + str(jugador) + ": esconde tus 3 barcos",
        26,
        color_del_jugador(jugador),
    )
    poner_texto(marco, "Barcos colocados: " + str(colocados) + " de 3", 18, BLANCO)
    dibujar_tablero(marco, tablero, False, colocados < game_logic.TOTAL_BARCOS)
    poner_texto(marco, estado["mensaje"], 16, estado["color"])
    if colocados == game_logic.TOTAL_BARCOS:
        if estado["modo"] == "local":
            poner_boton(
                "Listo, ocultar mi tablero", barcos_listos, color_del_jugador(jugador)
            )
        else:
            poner_boton("Listo", red_barcos_listos, color_del_jugador(jugador))


def colocar_en(tablero, casilla):
    """Intenta poner un barco con las reglas de game_logic y guarda el mensaje."""
    resultado = game_logic.validar_barco(tablero, casilla)
    if resultado == "OK":
        game_logic.colocar_barco(tablero, casilla)
        estado["mensaje"] = "Barco colocado en " + casilla + "."
        estado["color"] = VERDE
    else:
        mostrar_error(game_logic.mensaje_error(resultado, casilla))


def barcos_listos():
    estado["mensaje"] = ""
    if estado["jugador"] == 1:
        estado["jugador"] = 2
    else:
        estado["jugador"] = 1
        estado["fase"] = "disparar"
    pantalla_pasar()


def pantalla_turno():
    """Turno del modo local: mi tablero y mis disparos."""
    borrar_pantalla()
    jugador = estado["jugador"]
    tableros = estado["partida"]["tableros"]
    propio = tableros[jugador - 1]
    rival = tableros[2 - jugador]
    poner_texto(
        marco,
        "Ronda "
        + str(estado["partida"]["ronda"])
        + "  ·  Turno del Jugador "
        + str(jugador),
        26,
        color_del_jugador(jugador),
    )
    if jugador == 2 and game_logic.contar_barcos(propio) == 0:
        poner_texto(
            marco,
            "El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.",
            16,
            ROJO,
        )
    if estado["ya_disparo"]:
        titulo = "Disparos al rival"
    else:
        titulo = "¡Haz clic aquí para disparar!"
    dos_tableros(
        propio,
        rival,
        titulo,
        color_del_jugador(jugador),
        not estado["ya_disparo"],
        "Barcos restantes del Jugador "
        + str(jugador)
        + ": "
        + str(game_logic.contar_barcos(propio)),
        "Barcos restantes del Jugador "
        + str(3 - jugador)
        + ": "
        + str(game_logic.contar_barcos(rival)),
    )
    poner_texto(marco, estado["mensaje"], 22, estado["color"])
    poner_texto(marco, estado["frase"], 16, BLANCO)
    if estado["ya_disparo"]:
        poner_boton("Terminar mi turno", terminar_turno, color_del_jugador(jugador))


def clic_local(casilla):
    """Clic en el modo local: usa las reglas de game_logic.py."""
    jugador = estado["jugador"]
    tableros = estado["partida"]["tableros"]
    if estado["fase"] == "colocar":
        colocar_en(tableros[jugador - 1], casilla)
        pantalla_colocar()
        return
    rival = tableros[2 - jugador]
    validacion = game_logic.validar_disparo(rival, casilla)
    if validacion == "OK":
        mostrar_disparo("", casilla, game_logic.disparar(rival, casilla))
        estado["ya_disparo"] = True
    else:
        mostrar_error(game_logic.mensaje_error(validacion, casilla))
    pantalla_turno()


def terminar_turno():
    """Pasa el turno. Al final de la ronda decide el resultado (DF3)."""
    estado["mensaje"] = ""
    estado["frase"] = ""
    estado["ya_disparo"] = False
    if estado["jugador"] == 1:
        estado["jugador"] = 2
        pantalla_pasar()
        return
    partida = estado["partida"]
    resultado = game_logic.fin_partida(partida["tableros"][0], partida["tableros"][1])
    if resultado == "CONTINUA":
        partida["ronda"] = partida["ronda"] + 1
        estado["jugador"] = 1
        pantalla_pasar()
    else:
        pantalla_final(
            resultado,
            partida["ronda"],
            partida["tableros"][0],
            partida["tableros"][1],
            "Tablero del Jugador 1",
            "Tablero del Jugador 2",
            True,
        )


# ----------------------------------------------------------------------
# MODO EN RED EN LA VENTANA (usa server.py, client.py y game_logic.py)
# ----------------------------------------------------------------------
def red_crear():
    """Jugador 1: crea el servidor y espera al Jugador 2 sin congelar la ventana."""
    try:
        estado["servidor"] = server.crear_servidor()
    except OSError:
        estado["servidor"] = None
        pantalla_aviso(
            "No se pudo abrir el puerto " + str(game_logic.PUERTO) + ".",
            ROJO,
            "¿Hay otro servidor abierto? En Mac, apaga el Receptor AirPlay.",
        )
        return
    estado["servidor"].setblocking(False)
    borrar_pantalla()
    poner_texto(marco, "Eres el Jugador 1 (servidor)", 30, AZUL_J1)
    poner_texto(marco, "Esperando que el Jugador 2 se conecte...", 20, BLANCO)
    poner_texto(
        marco,
        "Tu IP: " + server.mi_ip() + "   ·   Puerto: " + str(game_logic.PUERTO),
        20,
        AMARILLO,
    )
    poner_boton("Cancelar", pantalla_menu, ROJO)
    ventana.after(200, red_esperar_conexion)


def red_esperar_conexion():
    """Revisa cada 200 ms si el Jugador 2 ya se conectó."""
    if estado["servidor"] is None:  # se canceló
        return
    try:
        conexion, direccion = estado["servidor"].accept()
    except BlockingIOError:
        ventana.after(200, red_esperar_conexion)
        return
    empezar_red(1, conexion)


def red_unirse():
    """Jugador 2: escribir la IP del servidor."""
    global caja_ip
    borrar_pantalla()
    poner_texto(marco, "Eres el Jugador 2 (cliente)", 30, NARANJA_J2)
    poner_texto(marco, "Escribe la IP del servidor:", 20, BLANCO)
    caja_ip = tk.Entry(marco, font=("Segoe UI", 20), width=16, justify="center")
    caja_ip.insert(0, client.IP_SERVIDOR)
    caja_ip.pack(pady=10)
    poner_boton("Conectar", red_conectar, NARANJA_J2)
    poner_boton("Volver al menú", pantalla_menu, ROJO)


def red_conectar():
    ip = caja_ip.get().strip()
    try:
        conexion = client.conectar(ip)
    except OSError:
        pantalla_aviso(
            "No se pudo conectar a " + ip,
            ROJO,
            "Revisa la IP y que el servidor esté esperando.",
        )
        return
    empezar_red(2, conexion)


def empezar_red(yo, conexion):
    """Prepara la partida en red. El Jugador 1 guarda la partida completa (es el árbitro)."""
    conexion.setblocking(False)  # para que la ventana no se congele
    estado["modo"] = "red"
    estado["yo"] = yo
    estado["conexion"] = conexion
    estado["pendiente"] = b""
    estado["ronda"] = 1
    estado["mi_turno"] = False
    estado["yo_listo"] = False
    estado["rival_listo"] = False
    estado["mensaje"] = ""
    estado["frase"] = ""
    if yo == 1:
        estado["partida"] = game_logic.crear_partida()
        estado["mio"] = estado["partida"]["tableros"][0]
        estado["rival"] = estado["partida"]["tableros"][1]
    else:
        estado["mio"] = game_logic.crear_tablero()
        estado["rival"] = game_logic.crear_tablero()
    pantalla_colocar()
    ventana.after(100, revisar_red)


def red_enviar(texto):
    """Envía un mensaje con server.enviar. Devuelve False si se cortó la conexión."""
    try:
        server.enviar(estado["conexion"], texto)
        return True
    except OSError:
        pantalla_desconexion()
        return False


def revisar_red():
    """Cada 100 ms revisa si llegó un mensaje (así la ventana nunca se congela)."""
    if estado["conexion"] is None:
        return
    try:
        datos = estado["conexion"].recv(1024)
        if datos == b"":
            pantalla_desconexion()
            return
        estado["pendiente"] = estado["pendiente"] + datos
    except BlockingIOError:
        pass  # todavía no llegó nada
    except OSError:
        pantalla_desconexion()
        return
    while b"\n" in estado["pendiente"] and estado["conexion"] is not None:
        partes = estado["pendiente"].split(b"\n", 1)
        estado["pendiente"] = partes[1]
        procesar_mensaje(partes[0].decode("utf-8"))
    if estado["conexion"] is not None:
        ventana.after(100, revisar_red)


def cerrar_red():
    if estado["conexion"] is not None:
        estado["conexion"].close()
        estado["conexion"] = None
    if estado["servidor"] is not None:
        estado["servidor"].close()
        estado["servidor"] = None


def pantalla_desconexion():
    cerrar_red()
    pantalla_aviso("El rival se desconectó.", ROJO, "La partida terminó.")


def red_barcos_listos():
    estado["yo_listo"] = True
    estado["mensaje"] = ""
    if estado["yo"] == 2:
        if red_enviar(client.mensaje_barcos(estado["mio"])):
            pantalla_espera("Esperando al Jugador 1...")
    elif estado["rival_listo"]:
        iniciar_rondas()
    else:
        pantalla_espera("Esperando que el Jugador 2 esconda sus barcos...")


def pantalla_espera(texto):
    borrar_pantalla()
    poner_texto(marco, texto, 26, BLANCO)
    dibujar_tablero(marco, estado["mio"], False, False)


def iniciar_rondas():
    """Solo el Jugador 1: los dos ya escondieron sus barcos."""
    if red_enviar("INICIO"):
        estado["mi_turno"] = True
        pantalla_red_turno()


def pantalla_red_turno():
    borrar_pantalla()
    yo = estado["yo"]
    if yo == 1:
        ronda = estado["partida"]["ronda"]
    else:
        ronda = estado["ronda"]
    poner_texto(
        marco,
        "Ronda " + str(ronda) + "  ·  Eres el Jugador " + str(yo),
        26,
        color_del_jugador(yo),
    )
    if (yo == 2 and game_logic.contar_barcos(estado["mio"]) == 0) or (
        yo == 1 and game_logic.contar_barcos(estado["rival"]) == 0
    ):
        poner_texto(
            marco,
            "El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.",
            16,
            ROJO,
        )
    if estado["mi_turno"]:
        titulo = "¡Tu turno! Haz clic para disparar"
    else:
        titulo = "Esperando el disparo del Jugador " + str(3 - yo) + "..."
    dos_tableros(
        estado["mio"],
        estado["rival"],
        titulo,
        color_del_jugador(yo),
        estado["mi_turno"],
        "Tus barcos: " + str(game_logic.contar_barcos(estado["mio"])),
        "Barcos del rival hundidos: "
        + str(game_logic.contar_tocados(estado["rival"]))
        + " de 3",
    )
    poner_texto(marco, estado["mensaje"], 22, estado["color"])
    poner_texto(marco, estado["frase"], 16, BLANCO)


def clic_red(casilla):
    """Clic en el modo en red: colocar un barco o disparar."""
    if not estado["yo_listo"]:  # todavía estoy escondiendo mis barcos
        colocar_en(estado["mio"], casilla)
        pantalla_colocar()
        return
    if not estado["mi_turno"]:
        return
    validacion = game_logic.validar_disparo(estado["rival"], casilla)
    if validacion != "OK":
        mostrar_error(game_logic.mensaje_error(validacion, casilla))
        pantalla_red_turno()
        return
    estado["mi_turno"] = False
    if estado["yo"] == 1:
        mensaje = server.disparo_j1(estado["partida"], casilla)  # JUGADOR1|B3|TOCADO
        mostrar_disparo("Tu disparo: ", casilla, mensaje.split("|")[2])
        if not red_enviar(mensaje):
            return
    else:
        if not red_enviar("DISPARO|" + casilla):
            return
        estado["mensaje"] = "Disparo enviado a " + casilla + "..."
        estado["frase"] = ""
        estado["color"] = BLANCO
    pantalla_red_turno()


def procesar_mensaje(linea):
    """Qué hacer con cada mensaje que llega por la red."""
    partes = linea.split("|")
    comando = partes[0]

    # --- Mensajes que recibe el Jugador 1 (servidor) ---
    if comando == "BARCOS":
        server.guardar_barcos_j2(estado["partida"], linea)
        estado["rival_listo"] = True
        if estado["yo_listo"]:
            iniciar_rondas()

    elif comando == "DISPARO":
        respuesta = server.procesar_disparo_j2(
            estado["partida"], linea
        )  # valida y procesa
        if not red_enviar(respuesta):
            return
        if respuesta.startswith("ERROR"):
            return  # el Jugador 2 dispara otra vez
        datos = respuesta.split("|")  # RESULTADO|C4|AGUA|CONTINUA|1
        mostrar_disparo("Jugador 2: ", datos[1], datos[2])
        if datos[3] == "CONTINUA":
            estado["mi_turno"] = True
            pantalla_red_turno()
        else:
            red_final(datos[3], int(datos[4]))

    # --- Mensajes que recibe el Jugador 2 (cliente) ---
    elif comando == "INICIO":
        pantalla_red_turno()

    elif comando == "JUGADOR1":
        resultado = client.anotar_resultado(estado["mio"], estado["rival"], linea)
        mostrar_disparo("Jugador 1: ", resultado[0], resultado[1])
        estado["mi_turno"] = True
        pantalla_red_turno()

    elif comando == "ERROR":
        mostrar_error(partes[1])
        estado["mi_turno"] = True
        pantalla_red_turno()

    elif comando == "RESULTADO":
        resultado = client.anotar_resultado(estado["mio"], estado["rival"], linea)
        mostrar_disparo("Tu disparo: ", resultado[0], resultado[1])
        if partes[3] == "CONTINUA":
            estado["ronda"] = int(partes[4]) + 1
            pantalla_red_turno()
        else:
            red_final(partes[3], int(partes[4]))


def red_final(resultado, ronda):
    cerrar_red()
    pantalla_final(
        resultado,
        ronda,
        estado["mio"],
        estado["rival"],
        "Tu tablero",
        "Tus disparos",
        False,
    )


# ----------------------------------------------------------------------
# ABRIR LA VENTANA
# ----------------------------------------------------------------------
def abrir_ventana():
    """Abre la ventana del juego. Se queda abierta hasta que el usuario elige Salir.
    Devuelve False si esta computadora no puede abrir ventanas."""
    global ventana, marco
    try:
        ventana = tk.Tk()
    except tk.TclError:
        return False
    ventana.title("Batalla Naval")
    ventana.geometry("1150x800")
    ventana.configure(bg=FONDO)
    try:
        ventana.state("zoomed")  # maximizada en Windows
    except tk.TclError:
        pass
    ventana.protocol("WM_DELETE_WINDOW", salir)  # cerrar con la X también cierra la red
    marco = tk.Frame(ventana, bg=FONDO)
    marco.pack(expand=True)
    pantalla_menu()
    ventana.mainloop()
    print("Gracias por jugar.")
    return True


def pedir_numero(mensaje, maximo):
    """Pide un número del 1 al maximo (lo usa el menú de consola).
    Convierte con int() dentro de try/except ValueError: una letra o
    una entrada vacía no cierran el programa, solo se vuelve a pedir."""
    while True:
        try:
            numero = int(input(mensaje))
            if numero >= 1 and numero <= maximo:
                return numero
            print("Opción inválida. Elige un número del 1 al " + str(maximo) + ".")
        except ValueError:
            print("Escribe un número del 1 al " + str(maximo) + " (sin letras y sin dejarlo vacío).")


if __name__ == "__main__":
    try:
        # Se abre la ventana. Si no hay tkinter o no se puede abrir, se usa el menú de consola.
        if tk is None or abrir_ventana() == False:
            menu_consola()
    except (KeyboardInterrupt, EOFError):
        # Si presionan Ctrl + C, el juego se cierra con un aviso, sin Traceback
        print()
        print("Juego cerrado.")
