# game_logic.py
# Lógica del juego Batalla Naval.
# Traduce dos diagramas de la Fase 2:
#   DF2: validación de la jugada
#   DF3: fin de la partida
# Ejecutar: python game_logic.py


# ======================================================================
# DF2: VALIDACIÓN DE LA JUGADA (RF-03 y RF-04)
# Repite la pregunta mientras la jugada sea inválida.
# ======================================================================
def validar_jugada(turno, atacadas):
    valido = 0
    while valido == 0:
        texto = input(f"Jugador {turno}, elige casilla (1-5): ").strip()

        # RF-03: la casilla debe ser un número del 1 al 5
        if texto.isdigit() and int(texto) >= 1 and int(texto) <= 5:
            pos = int(texto)
            # RF-04: no se puede atacar dos veces la misma casilla
            if pos in atacadas:
                print("Opción inválida: casilla ya atacada.")
            else:
                valido = 1
        else:
            print("Error: Número fuera de rango. Elige entre 1 y 5.")

    print(f"Disparo válido en la casilla: {pos}")
    return pos


# ======================================================================
# DF3: FIN DE LA PARTIDA (RF-07)
# Decide uno de los cuatro resultados: empate, gana J1, gana J2 o continúa.
# ======================================================================
def fin_partida(barcos_j1, barcos_j2):
    if barcos_j1 == 0 and barcos_j2 == 0:
        print("¡Empate!")
    elif barcos_j2 == 0:
        print("¡Ganador: Jugador 1!")
    elif barcos_j1 == 0:
        print("¡Ganador: Jugador 2!")
    else:
        print("La partida continúa.")


# ======================================================================
# PRUEBA CON EL ESTADO DE EJEMPLO (como en RAPTOR)
# ======================================================================
if __name__ == "__main__":

    print("----- DF2: validación de la jugada -----")
    # Estado de ejemplo: turno del Jugador 1, que ya atacó la casilla 3
    turno = 1
    atacadas_j1 = [3]
    validar_jugada(turno, atacadas_j1)

    print()
    print("----- DF3: fin de la partida -----")
    # Estado de ejemplo: cambiar para probar cada caso
    #   gana J2  -> barcos_j1 = 0, barcos_j2 = 1
    #   empate   -> barcos_j1 = 0, barcos_j2 = 0
    #   continúa -> barcos_j1 = 1, barcos_j2 = 1
    barcos_j1 = 1
    barcos_j2 = 0
    fin_partida(barcos_j1, barcos_j2)
