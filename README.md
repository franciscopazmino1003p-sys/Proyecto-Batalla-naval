# Batalla Naval

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo 1 C · **Fase 5: Pruebas**

Juego por turnos para dos jugadores, con modo local (misma computadora) y modo multijugador cliente-servidor en red LAN con sockets TCP.

Cada jugador esconde 3 barcos en un tablero de 5 x 5 (filas A a E, columnas 1 a 5). Por turnos disparan escribiendo una casilla (por ejemplo `B3`) y el juego responde «¡Tocado y hundido en B3!» o «Agua en B3.». El Jugador 1 dispara primero y los turnos siempre se alternan. Al final de cada ronda se revisa el resultado: gana quien hunda los 3 barcos del otro; si los dos lo logran en la misma ronda, es empate.

**Equipo:** Grupo de Batalla Naval

## Integrantes

- Valentina Montoya
- José Pazmiño
- Leslie Yanchapaxi

## Cómo ejecutarlo

Requiere Python 3 (no se instalan librerías). Desde la carpeta del repositorio:

```
python juego.py
```

En Mac o Linux se escribe `python3` en lugar de `python`.

Se abre una **ventana** con el menú (usa `tkinter`, que ya viene con Python):

- **Jugar en esta computadora:** modo local en la ventana. Los jugadores esconden sus barcos y disparan haciendo clic, y la pantalla pide pasar la computadora entre turnos.
- **Crear partida en red (Jugador 1):** esta computadora es el servidor (PC1, IP `192.168.50.10`, puerto TCP `5000`). La ventana muestra su IP y espera al Jugador 2.
- **Unirse a partida en red (Jugador 2):** esta computadora es el cliente. Escribe la IP del servidor (ya viene `192.168.50.10`) y presiona **Conectar**.
- **Salir:** es la única forma de cerrar la ventana.

En red, cada jugador ve su propia ventana: su tablero a la izquierda y sus disparos a la derecha. La ventana no se congela mientras espera al otro jugador, porque revisa la red cada 100 ms. Una computadora con ventana puede jugar contra otra en consola, porque las dos usan los mismos mensajes.

**Sin ventanas** (por ejemplo, en las máquinas virtuales con Ubuntu Server, que no tienen entorno gráfico), `juego.py` muestra el mismo menú en la consola: `1. Jugar / 2. Salir` y después el modo `1` local, `2` servidor o `3` cliente.

Para probar el modo en red en una sola computadora, abre el juego dos veces: en uno elige *Crear partida* y en el otro *Unirse* con la IP `127.0.0.1`.

En Mac, si al crear la partida sale un error con el puerto 5000, hay que apagar el **Receptor AirPlay** (Configuración del Sistema → General → AirDrop y Handoff), porque usa ese puerto.

## Estructura del repositorio

| Archivo | Qué hace |
|---|---|
| `juego.py` | Menú (DF1) y partida en modo local, en una ventana o en la consola. Aquí está toda la interacción (ventana, `input` y `print`); las reglas las toma de `game_logic.py`. |
| `game_logic.py` | Las reglas del juego en funciones, sin `input` ni `print`. |
| `server.py` | Servidor (Jugador 1): crea el socket, espera la conexión, recibe la jugada, la procesa con `game_logic.py` y envía el resultado. Sus funciones las usan la terminal y la ventana. |
| `client.py` | Cliente (Jugador 2): se conecta, envía su jugada, recibe el resultado y lo muestra. Sus funciones las usan la terminal y la ventana. |
| `LICENSE` | Licencia MIT. |

**Estado del juego:** cada tablero es una **lista** de 5 filas con 5 casillas (`"~"` mar, `"B"` barco, `"X"` tocado, `"O"` agua). La partida es un **diccionario**: `{"tableros": [tablero_j1, tablero_j2], "ronda": 1}`.

## Funciones de `game_logic.py`

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `crear_tablero` | `game_logic.py` | nada | lista de 5 x 5 con `"~"` | DF1 (inicializar) |
| `crear_partida` | `game_logic.py` | nada | diccionario con los 2 tableros y la ronda | DF1 (inicializar) |
| `convertir_casilla` | `game_logic.py` | texto (`"B3"`) | `[fila, columna]` o `None` si el formato no es válido | DF2 |
| `validar_barco` | `game_logic.py` | tablero, texto | `"OK"`, `"FORMATO"` o `"REPETIDO_BARCO"` | DF2 |
| `colocar_barco` | `game_logic.py` | tablero, texto | nada (marca `"B"` en el tablero) | DF1 |
| `lista_barcos` | `game_logic.py` | tablero | lista de casillas con barcos (`["A1", "C3", "E5"]`) | DF1 |
| `validar_disparo` | `game_logic.py` | tablero del rival, texto | `"OK"`, `"FORMATO"` o `"REPETIDO_DISPARO"` | DF2 |
| `disparar` | `game_logic.py` | tablero del rival, texto | `"TOCADO"` o `"AGUA"` | DF1 (procesar disparo) |
| `marcar_resultado` | `game_logic.py` | tablero, texto, resultado | nada (marca `"X"` u `"O"`) | DF1 (procesar disparo) |
| `contar_barcos` | `game_logic.py` | tablero | número de barcos sin hundir | DF3 |
| `contar_tocados` | `game_logic.py` | tablero | número de casillas tocadas (X) | DF3 |
| `fin_partida` | `game_logic.py` | tablero J1, tablero J2 | `"EMPATE"`, `"GANA1"`, `"GANA2"` o `"CONTINUA"` | DF3 |
| `mensaje_error` | `game_logic.py` | código de error, texto | mensaje de jugada inválida | DF2 |
| `mensaje_disparo` | `game_logic.py` | texto, resultado | «¡Tocado y hundido en B3!» o «Agua en B3.» | DF1 |
| `mensaje_final` | `game_logic.py` | resultado, ronda | mensaje de ganador o empate | DF3 |
| `tablero_a_texto` | `game_logic.py` | tablero, esconder barcos (True/False) | el tablero como texto para mostrarlo | DF1 |

Funciones de la interacción (usan `input` y `print`), que también reutilizan `server.py` y `client.py`:

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `menu` | `juego.py` | nada | nada (se repite hasta elegir Salir) | DF1 (menú) |
| `pedir_barcos` | `juego.py` | tablero, número de jugador | nada | DF1 |
| `pedir_disparo` | `juego.py` | tablero del rival, número de jugador | casilla válida | DF2 |
| `jugar_turno` | `juego.py` | partida, número de jugador | nada | DF1 (turnos) |
| `jugar_local` | `juego.py` | nada | nada | DF1 (partida completa) |
| `preguntar_otra_partida` | `juego.py` | nada | `True` o `False` | DF1 |
| `pedir_numero` | `juego.py` | mensaje, número máximo | la opción elegida (de 1 al máximo), convertida con `int()` dentro de `try/except ValueError` | DF1 (validar la opción del menú) |

`pedir_barcos`, `pedir_disparo` y `jugar_turno` sirven para **los dos jugadores**: reciben el número de jugador en lugar de repetir el código.

Funciones de la ventana (`juego.py`): `abrir_ventana` abre la ventana; `pantalla_menu`, `pantalla_colocar`, `pantalla_turno`, `pantalla_red_turno` y `pantalla_final` dibujan cada pantalla; `clic_local` y `clic_red` reciben el clic y usan `validar_barco`, `colocar_barco`, `validar_disparo` y `disparar` de `game_logic.py`; `terminar_turno` usa `fin_partida` (DF3); `revisar_red` revisa cada 100 ms si llegó un mensaje y `procesar_mensaje` decide qué hacer con él. Todo el estado de la ventana se guarda en el diccionario `estado`.

Funciones del modo en red:

| Función | Archivo | Recibe | Devuelve |
|---|---|---|---|
| `crear_servidor` | `server.py` | nada | socket TCP escuchando en el puerto 5000 |
| `mi_ip` | `server.py` | nada | la IP de esta computadora |
| `enviar` | `server.py` | conexión, texto | nada (envía el mensaje terminado en salto de línea) |
| `recibir` | `server.py` | conexión | el mensaje recibido (o error si el rival se desconectó) |
| `guardar_barcos_j2` | `server.py` | partida, mensaje `BARCOS|...` | nada (pone los barcos del Jugador 2) |
| `disparo_j1` | `server.py` | partida, casilla | mensaje `JUGADOR1|B3|TOCADO` |
| `procesar_disparo_j2` | `server.py` | partida, mensaje `DISPARO|B3` | mensaje `ERROR|...` o `RESULTADO|...` (valida con DF2 y decide con DF3) |
| `iniciar_servidor` | `server.py` | nada | nada (partida completa en la terminal) |
| `conectar` | `client.py` | IP | conexión con el servidor |
| `mensaje_barcos` | `client.py` | tablero | mensaje `BARCOS|A2,C5,E1` |
| `anotar_resultado` | `client.py` | mi tablero, disparos, mensaje | `[casilla, resultado]` |
| `iniciar_cliente` | `client.py` | nada | nada (partida completa en la terminal) |

Mensajes en red (uno por línea, partes separadas con `|`): el cliente envía `BARCOS|A2,C5,E1` y `DISPARO|B3`; el servidor envía `INICIO`, `JUGADOR1|B3|TOCADO`, `ERROR|texto` y `RESULTADO|C4|AGUA|CONTINUA|1`.

## Cambios desde la Fase 3

- **Tablero de 5 x 5 con 3 barcos** (en la Fase 2 y la Fase 3 era una fila de 5 casillas con 2 barcos), como en nuestra Fase 1 de Lógica. Las casillas se escriben con letra y número (`B3`).
- **La lógica pasó a funciones** en `game_logic.py`, sin `input` ni `print`. La validación de DF2 ahora son `validar_barco` y `validar_disparo`, y la decisión de DF3 es `fin_partida`, que recibe los tableros en lugar de números sueltos.
- **`juego.py`** ahora abre una **ventana** con el menú, la partida completa del modo local (el bucle de turnos de DF1) y el modo en red, con clic, colores y frases. La ventana solo se cierra con *Salir*. Si no hay ventanas, usa el menú de consola.
- **`server.py` y `client.py`** ya funcionan: el servidor procesa las jugadas con las mismas funciones de `game_logic.py` (`procesar_disparo_j2` usa `validar_disparo`, `disparar` y `fin_partida`). La terminal y la ventana usan las mismas funciones de red, y el cliente reutiliza `enviar` y `recibir` de `server.py`.
- **Desconexión:** si un jugador se va, el otro muestra «El rival se desconectó» y vuelve al menú sin cerrarse con error.

## Cambios desde la Fase 4

- **Validación del menú con `try/except ValueError`:** el menú de consola convierte la opción con `int()` dentro de `try/except ValueError` (función `pedir_numero`). Si escriben letras o lo dejan vacío, sale «Escribe un número del 1 al 2 (sin letras y sin dejarlo vacío).»; si escriben un número fuera de rango, «Opción inválida. Elige un número del 1 al 2.».
- **Ctrl + C:** si se presiona Ctrl + C mientras el juego espera una respuesta, el juego se cierra con el aviso «Juego cerrado.», sin Traceback.
- **Red de las máquinas virtuales:** usamos la red `192.168.50.x`: el servidor (Jugador 1) tiene la IP `192.168.50.10` y el cliente (Jugador 2) la IP `192.168.50.11`. `mi_ip()` en `server.py` ahora usa la dirección `192.168.50.254` de esa red para averiguar la IP que muestra el servidor (antes usaba `8.8.8.8`, que no funcionaba en las máquinas virtuales sin internet).

## Pruebas y manejo de errores

El documento de pruebas completo (plan y resultados, registro de errores y manejo de errores) está en el PDF `PI_Fase5_Logica_Grupo-de-Batalla-Naval.pdf` que se entrega en Canvas. Resumen de los casos probados:

| Caso | Entrada | Resultado |
|---|---|---|
| Gana el Jugador 1 | El Jugador 1 hunde los 3 barcos y el Jugador 2 no lo logra en su último disparo | «Ganador: Jugador 1» |
| Gana el Jugador 2 | El Jugador 2 hunde los 3 barcos antes | «Ganador: Jugador 2» |
| Empate | Los dos hunden el tercer barco en la misma ronda | «Empate: ambos jugadores hundieron los 3 barcos en la ronda 3.» |
| Jugada inválida por formato | `F7`, `3B`, `hola`, o letras en el menú | «Coordenada inválida…» o «Escribe un número del 1 al 2…», y se vuelve a pedir |
| Jugada inválida por las reglas | Disparar dos veces a `B5` o repetir un barco en `A1` | «Ya disparaste a B5…» / «Ya tienes un barco en A1…», sin perder el turno |
| Opción de menú inválida | `5` o `0` | «Opción inválida. Elige un número del 1 al 2.» |
| Entrada vacía | Presionar Enter sin escribir | Mensaje de qué escribir y se vuelve a pedir |
| Salir del juego | Opción `2` o el botón **Salir** | «Saliendo del juego...» y el programa termina sin errores |
| Desconexión del cliente | Cerrar el cliente en medio de la partida | El servidor muestra «Error de red: El rival se desconectó» (en la ventana, «El rival se desconectó.») y no colapsa |

**Cómo se manejan los errores en el código:**
- Las jugadas se validan con `validar_barco` y `validar_disparo` de `game_logic.py`, que devuelven un código (`"FORMATO"`, `"REPETIDO_BARCO"`, `"REPETIDO_DISPARO"`) en lugar de cerrar el programa. Un `while` vuelve a pedir la jugada mientras no sea válida.
- Las opciones del menú se convierten con `int()` dentro de `try/except ValueError` (`pedir_numero` en `juego.py`).
- La desconexión se detecta cuando `recv()` devuelve un mensaje vacío: `recibir` en `server.py` lanza `ConnectionError`, y `iniciar_servidor` / `iniciar_cliente` lo atrapan con `try/except (ConnectionError, OSError)` y cierran todo en el `finally`. En la ventana, `revisar_red` muestra la pantalla de desconexión.
- En la ventana, las casillas se eligen con clic, así que no se puede escribir una coordenada mal (prevención de errores).

## Video demostrativo

- **Modo local:** [ver el video](https://drive.google.com/file/d/1Z3SknWq4SZWiCmfIXcw6om_tGBQK22ow/view?usp=sharing). Una partida completa en la misma computadora, con jugadas inválidas y sus mensajes. Participan los tres integrantes.
- **Modo LAN (en red):** [ver el video](https://drive.google.com/file/d/1fIcbAePCZXL5g4lZ8A3UNamXdeNVl6Pw/view?usp=drive_link). La partida en red entre las dos máquinas virtuales: servidor (Jugador 1) y cliente (Jugador 2).

## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo está en el archivo `LICENSE`.

## Declaración de autoría

Declaramos que el código de este repositorio fue escrito por los integrantes del equipo, salvo los recursos citados en la sección «Créditos».

## Créditos

| Recurso (código, librería, imagen…) | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python 3 y su biblioteca estándar (`socket`) | Python Software Foundation | Todo el proyecto | PSF License |
| RAPTOR (diagramas de la Fase 2) | US Air Force Academy | Diseño del juego | Uso libre (freeware) |

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| Claude (Anthropic) | Como apoyo para reorganizar el código en funciones, programar el modo en red y redactar este README. | Definimos las reglas del juego, los mensajes y el diseño de red (IPs y puerto 5000). Escribimos las 20 frases que aparecen en cada disparo. Pedimos los cambios: usar el estilo del juego guía, que el juego se abra en una ventana y que la ventana no se cierre hasta terminar. Probamos el juego en una Mac y en una máquina virtual con Windows, jugamos partidas completas con jugadas inválidas, y encontramos errores que Claude corrigió (el puerto 5000 ocupado por AirPlay en Mac y un cierre de Python al abrir la ventana). Revisamos que `game_logic.py` no tenga `input` ni `print` y que cada función tenga una sola tarea. |
