# server.py
# Servidor del juego: lo ejecuta el Jugador 1 (PC 1 / máquina virtual 1).
# Se programa en la Fase 4. Por ahora solo describe lo que hará:
#
# 1. Crear un socket TCP y esperar la conexión del cliente (puerto 5000).
# 2. Pedir a los dos jugadores la ubicación de sus 3 barcos (COLOCA_BARCOS / BARCOS:A2,C5,E1).
# 3. Avisar de quién es el turno (TU_TURNO / ESPERA).
# 4. Recibir el disparo del cliente (DISPARO:B3) y validarlo con game_logic.py.
# 5. Decidir Tocado o Agua y enviar el resultado a los dos jugadores (RESULTADO:J2:B3:TOCADO).
# 6. Al final de cada ronda, decidir si hay ganador o empate (GANADOR:J1).
# 7. Si el cliente se desconecta, mostrar "El rival se desconectó" y cerrar sin errores.
