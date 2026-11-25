# client.py
# Cliente del juego: lo ejecuta el Jugador 2 (PC 2 / máquina virtual 2).
# Se programa en la Fase 4. Por ahora solo describe lo que hará:
#
# 1. Pedir la IP del servidor y conectarse por TCP (puerto 5000).
# 2. Enviar la ubicación de sus 3 barcos (BARCOS:B2,D4,E1).
# 3. Esperar su turno (TU_TURNO / ESPERA).
# 4. Enviar su disparo al servidor (DISPARO:B3).
# 5. Recibir y mostrar el resultado de cada disparo (RESULTADO:...) y el ganador (GANADOR:...).
# 6. Si el servidor se desconecta, mostrar "El rival se desconectó" y cerrar sin errores.
