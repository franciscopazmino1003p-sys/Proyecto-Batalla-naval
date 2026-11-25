# juego.py
# Batalla Naval - punto de entrada del juego.
# Traduce el menú del diagrama DF1 (Partida completa) de la Fase 2.
# Ejecutar: python juego.py

# RF-01: menú principal que se repite hasta elegir Salir y valida la opción.
opcion_menu = "0"

while opcion_menu != "2":
    print("=== BATALLA NAVAL ===  1. Jugar   2. Salir")
    opcion_menu = input("Elige una opción: ").strip()

    if opcion_menu == "1":
        # La partida completa (bucle de turnos de DF1) se programa en la Fase 4.
        print("La partida completa estará disponible en la Fase 4.")
    elif opcion_menu == "2":
        print("Saliendo del juego...")
    else:
        print("Opción inválida. Elige 1 o 2.")
