"""
Entrega 3 - Cierre del proyecto

Qué hace:
Partida de ajedrez entre dos jugadores en la consola,
con reglas de movimiento, capturas, jaque, jaque mate, rey ahogado,
guardado y recuperación de partidas, exportación del historial y estadísticas.

Cómo ejecutarlo: python entrega3.py
Requiere Matplotlib: pip install matplotlib

Órdenes disponibles: 'e2 e4' (mover), 'estadisticas', 'exportar', 'salir'.

Archivos utilizados: partida.txt (historial), partida.csv (exportación) y coronaciones.txt (historial de coronaciones).

Retos opcionales implementados:
- Tablas por falta de material.
- Coronación por elección (dama, torre, alfil o caballo).
"""

import csv
import matplotlib.pyplot as plt


# __________ Constantes del tablero __________

TAMANO_TABLERO: int = 8             # El tablero tiene 8 filas y 8 columnas.
LETRAS_VALIDAS: str = "abcdefgh"    # Letras de las columnas.
NUMEROS_VALIDOS: str = "12345678"   # Números de las filas.
CASILLA_VACIA: str = "·"
PIEZAS_CORONACION: tuple[str, ...] = ("dama", "torre", "alfil", "caballo")

# __________ Constantes de los archivos __________

RUTA_PARTIDA: str = "partida.txt"
RUTA_CSV: str = "partida.csv"
RUTA_CORONACIONES: str = "coronaciones.txt"


# __________ Casilla: funciones __________

# ________ Representación de una casilla ________

def convertir_casilla(casilla: str) -> tuple[int, int]:
    """Convierte una casilla "letra número" en una tupla (fila, columna).
    Lanza ValueError si la casilla no es válida."""

    casilla = casilla.strip().lower()   # Permite aceptar mayúsculas y espacios sobrantes.

    if not es_casilla_valida(casilla):
        raise ValueError("Casilla no válida: " + casilla)

    # Conversión de las casillas.
    fila: int = int(casilla[1]) - 1                     # De la numeración del ajedrez a índices internos (0-7).
    columna: int = LETRAS_VALIDAS.index(casilla[0])     # index() busca la letra y devuelve su posición dentro de LETRAS_VALIDAS (0-7).

    return fila, columna    # Devuelve la coordenada.

# ________ Comprobación de una casilla ________

def es_casilla_valida(casilla: str) -> bool:
    """Devuelve True si el texto representa una casilla válida y False en caso contrario."""

    if len(casilla) != 2:   # Debe tener exactamente dos caracteres.
        return False

    if casilla[0] not in LETRAS_VALIDAS:
        return False
    if casilla[1] not in NUMEROS_VALIDOS:
        return False

    return True

# ________ Formato de un movimiento ________

def procesar_movimiento(texto: str) -> tuple[str, str]:
    """Recibe el texto de un movimiento y devuelve una tupla con las casillas de origen y destino normalizadas.
    Lanza ValueError si el formato o las casillas no son válidos."""

    # Normalización y separación de las casillas del movimiento.
    movimiento: str = texto.strip().lower()   # strip() quita espacios al principio y al final; lower() admite mayúsculas.
    partes: list[str] = movimiento.split()    # split() separa las dos casillas, aunque con varios espacios entre ellas.

    if len(partes) != 2:
        raise ValueError("Formato no válido. Escribe origen y destino, por ejemplo: e2 e4.")

    # Identificación y validación de las casillas de origen y destino.
    origen: str = partes[0]
    destino: str = partes[1]

    if not es_casilla_valida(origen):
        raise ValueError("Casilla de origen no válida. Comprueba que pertenezca al tablero.")

    if not es_casilla_valida(destino):
        raise ValueError("Casilla de destino no válida. Comprueba que pertenezca al tablero.")

    return origen, destino


# __________ Pieza: clase, método y subclases __________

class Pieza:
    """Pieza de ajedrez genérica."""

    def __init__(self, color: str, simbolo: str, nombre: str) -> None:
        """Inicializa una pieza con su color, símbolo y nombre."""

        self.color: str = color
        self.simbolo: str = simbolo
        self.nombre: str = nombre

    def es_movimiento_valido(
        self, tablero: "Tablero", origen: tuple[int, int], destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si la pieza puede ir de origen a destino según sus reglas."""

        return False    # Cada subclase definirá este método con sus reglas.

# ________ Subclases: movimientos válidos ________

class Torre(Pieza):
    """Se mueve en línea recta por filas o columnas."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el desplazamiento es horizontal o vertical y el camino está libre."""

        if origen == destino:   # (Después se aplica individualmente a cada pieza para pruebas de movimiento pieza a pieza).
            return False

        if origen[0] != destino[0] and origen[1] != destino[1]:     # No puede cambiar de fila y columna a la vez.
            return False

        return tablero.camino_libre(origen, destino)    # Se comprueba que el trayecto esté vacío.


class Caballo(Pieza):
    """Se mueve en forma de L y puede saltar por encima de otras piezas."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el desplazamiento tiene forma de L."""

        if origen == destino:
            return False

        # Se calculan las distancias independientemente del sentido del movimiento (abs()).
        diferencia_filas: int = abs(destino[0] - origen[0])
        diferencia_columnas: int = abs(destino[1] - origen[1])

        # Las dos combinaciones posibles forman la L del caballo.
        return ((diferencia_filas == 2 and diferencia_columnas == 1) or
                (diferencia_filas == 1 and diferencia_columnas == 2))


class Alfil(Pieza):
    """Se mueve en diagonal."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el desplazamiento es en diagonal y el camino está libre."""

        if origen == destino:
            return False

        # En una diagonal se avanza el mismo número de filas que de columnas independientemente del sentido.
        if abs(destino[0] - origen[0]) != abs(destino[1] - origen[1]):
            return False

        return tablero.camino_libre(origen, destino)


class Dama(Pieza):
    """Se mueve en horizontal, vertical o diagonal."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el desplazamiento es recto o diagonal y el camino está libre."""

        if origen == destino:
            return False

        # Definición de los movimientos permitidos:
        movimiento_recto: bool = (origen[0] == destino[0] or origen[1] == destino[1])
        movimiento_diagonal: bool = (abs(destino[0] - origen[0]) == abs(destino[1] - origen[1]))

        if not movimiento_recto and not movimiento_diagonal:
            return False

        return tablero.camino_libre(origen, destino)


class Rey(Pieza):
    """Se mueve una casilla, en cualquier dirección."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el desplazamiento es de una casilla en cualquier dirección."""

        if origen == destino:
            return False

        # No se puede desplazar más de una casilla en ninguna dirección.
        if abs(destino[0] - origen[0]) > 1 or abs(destino[1] - origen[1]) > 1:
            return False
        else:
            return True


class Peon(Pieza):
    """Se mueve una casilla hacia delante (dos desde su fila inicial) y captura una casilla en diagonal."""

    def es_movimiento_valido(
        self,
        tablero: "Tablero",
        origen: tuple[int, int],
        destino: tuple[int, int]
    ) -> bool:
        """Devuelve True si el avance o la captura respetan las reglas de movimiento del peón."""

        # Dirección de avance y fila según el color:

        if self.color == "blanca":
            direccion: int = 1
            fila_inicial: int = 1
        else:
            direccion = -1
            fila_inicial = 6

        # Cálculo de desplazamientos para distinguir avance y captura.
        diferencia_filas: int = destino[0] - origen[0]
        diferencia_columnas: int = abs(destino[1] - origen[1])

        # Consulta de pieza en la casilla de destino.
        pieza_destino: Pieza | None = tablero.obtener_pieza(destino)

        # CASO GENERAL. Avance de una casilla: el destino debe estar vacío.

        if diferencia_filas == direccion and diferencia_columnas == 0:
            return pieza_destino is None

        # CASO PRIMER MOVIMIENTO. Avance de dos casillas.

        if diferencia_filas == 2 * direccion and diferencia_columnas == 0:
            if origen[0] != fila_inicial:   # Solo si todavía está en su fila inicial.
                return False

            # Se localiza la casilla intermedia en la dirección de avance.
            casilla_intermedia: tuple[int, int] = (origen[0] + direccion, origen[1])
            pieza_intermedia: Pieza | None = tablero.obtener_pieza(casilla_intermedia)

            # El doble avance requiere ambas casillas vacías.
            return pieza_intermedia is None and pieza_destino is None

        # CAPTURA: Solo en diagonal de una pieza rival.

        if diferencia_filas == direccion and diferencia_columnas == 1:
            return pieza_destino is not None and pieza_destino.color != self.color

        # Cualquier otro desplazamiento queda descartado.
        return False


def crear_pieza(color: str, nombre: str) -> Pieza:
    """Crea una pieza del tipo y color indicados.
    Lanza ValueError si el nombre no es válido."""

    # Se crea la pieza de la subclase correspondiente con el símbolo de su color.
    if nombre == "torre":
        return Torre(color, "♖" if color == "blanca" else "♜", nombre)
    if nombre == "caballo":
        return Caballo(color, "♘" if color == "blanca" else "♞", nombre)
    if nombre == "alfil":
        return Alfil(color, "♗" if color == "blanca" else "♝", nombre)
    if nombre == "dama":
        return Dama(color, "♕" if color == "blanca" else "♛", nombre)
    if nombre == "rey":
        return Rey(color, "♔" if color == "blanca" else "♚", nombre)
    if nombre == "peón":
        return Peon(color, "♙" if color == "blanca" else "♟", nombre)

    raise ValueError("Nombre de pieza no válido: " + nombre)


def es_coronacion(pieza: Pieza | None, destino: tuple[int, int]) -> bool:
    """Comprueba si un peón alcanza la última fila de su color."""

    if pieza is None or pieza.nombre != "peón":
        return False

    # Las blancas coronan en la fila 8 (índice 7) y las negras en la fila 1 (índice 0).
    return ((pieza.color == "blanca" and destino[0] == TAMANO_TABLERO - 1)
            or (pieza.color == "negra" and destino[0] == 0))


# __________ Tablero __________

class Tablero:
    """Guarda la posición de las piezas y las operaciones sobre el tablero."""

    def __init__(self) -> None:
        """Inicializa el tablero y coloca las piezas."""

        # Construye una lista de listas: cada lista interior representa una fila y None indica una casilla vacía.
        self.casillas: list[list[Pieza | None]] = [
            [None for _ in range(TAMANO_TABLERO)]
            for _ in range(TAMANO_TABLERO)
        ]

        self.colocar_posicion_inicial() # La rellena con las piezas en su posición inicial.

# _____ Métodos _____

    def colocar_posicion_inicial(self) -> None:
        """Coloca todas las piezas en sus posiciones iniciales."""

        # Se guardan las piezas principales en el orden (columnas a-h) en el que aparecen en el tablero.
        nombres: list[str] = ["torre", "caballo", "alfil", "dama", "rey", "alfil", "caballo", "torre"]

        # Se recorren las columnas para colocar las piezas principales y los peones de ambos colores.
        for columna in range(TAMANO_TABLERO):

            #Piezas principales negras en la primera fila de la matriz (fila 8 del tablero).
            self.casillas[0][columna] = crear_pieza("negra", nombres[columna])

            #Peones negros en la segunda fila de la matriz (fila 7 del tablero).
            self.casillas[1][columna] = crear_pieza("negra", "peón")

            #Peones blancos en la séptima fila de la matriz (fila 2 del tablero).
            self.casillas[6][columna] = crear_pieza("blanca", "peón")

            #Piezas principales blancas en la octava fila de la matriz (fila 1 del tablero).
            self.casillas[7][columna] = crear_pieza("blanca", nombres[columna])

    def obtener_pieza(self, casilla: tuple[int, int]) -> Pieza | None:
        """Devuelve la pieza situada en una casilla, o None si está vacía."""

        # Se convierte la fila de la casilla a su índice en la matriz, ya que ambas se numeran en sentido contrario.
        return self.casillas[TAMANO_TABLERO - 1 - casilla[0]][casilla[1]]

    def imprimir_tablero(self) -> None:
        """Muestra el tablero con sus coordenadas."""

        print("  a b c d e f g h")

        # Se recorren las filas de la matriz mostrando la numeración del 8 al 1.
        for fila in range(TAMANO_TABLERO):
            print(TAMANO_TABLERO - fila, end=" ")

            # Se muestra cada casilla de la fila sin introducir saltos de línea.
            for columna in range(TAMANO_TABLERO):
                pieza: Pieza | None = self.casillas[fila][columna]

                if pieza is None:
                    print(CASILLA_VACIA, end=" ")
                else:
                    print(pieza.simbolo, end=" ")

            print()     # Salto a la línea siguiente al completar la fila.

        print()     # Separación visual del tablero.

    def mover_pieza(
        self,
        origen: tuple[int, int],
        destino: tuple[int, int],
        eleccion: str = "dama",
        anunciar_coronacion: bool = True
    ) -> None:
        """Aplica un movimiento ya validado y gestiona la captura y la coronación.
        Permite activar o desactivar el anuncio de coronación.
        Lanza ValueError si no se puede aplicar el movimiento."""

        # Se separan las coordenadas para acceder a las casillas de la matriz.
        fila_origen: int = origen[0]
        columna_origen: int = origen[1]

        fila_destino: int = destino[0]
        columna_destino: int = destino[1]

        # Conversión de filas a los índices de la matriz.
        fila_origen_tablero: int = TAMANO_TABLERO - 1 - fila_origen
        fila_destino_tablero: int = TAMANO_TABLERO - 1 - fila_destino

        # Comprobaciones previas a la aplicación del movimiento.

        if origen == destino:
            raise ValueError("El origen y el destino son iguales.")

        pieza: Pieza | None = self.casillas[fila_origen_tablero][columna_origen]
        if pieza is None:
            raise ValueError("No hay ninguna pieza en la casilla de origen.")

        if es_coronacion(pieza, destino) and eleccion not in PIEZAS_CORONACION:
            raise ValueError("La pieza elegida para la coronación no es válida.")

        # Una vez superadas estas, se actualizan las casillas.
        self.casillas[fila_destino_tablero][columna_destino] = pieza
        self.casillas[fila_origen_tablero][columna_origen] = None

        # _____ Coronación del peón _____

        if es_coronacion(pieza, destino):

            # Se sustituye el peón por la pieza elegida del mismo color.
            self.casillas[fila_destino_tablero][columna_destino] = crear_pieza(pieza.color, eleccion)

            if anunciar_coronacion:
                print("¡El peón ha coronado a " + eleccion + "!")


    def camino_libre(self, origen: tuple[int, int], destino: tuple[int, int]) -> bool:
        """Devuelve True si el el desplazamiento es recto o diagonal y las casillas intermedias están libres."""

        # Comprobación del tipo de desplazamiento.
        if (origen[0] != destino[0] and origen[1] != destino[1] and abs(destino[0] - origen[0]) != abs(destino[1] - origen[1])):
            return False

        # Se determina el sentido del recorrido por filas.
        diferencia_filas: int = destino[0] - origen[0]
        paso_fila: int

        if diferencia_filas > 0:
            paso_fila = 1
        elif diferencia_filas < 0:
            paso_fila = -1
        else:
            paso_fila = 0

        # Se determina el sentido del recorrido por columnas.
        diferencia_columnas: int = destino[1] - origen[1]
        paso_columna: int

        if diferencia_columnas > 0:
            paso_columna = 1
        elif diferencia_columnas < 0:
            paso_columna = -1
        else:
            paso_columna = 0

        # La comprobación comienza en la primera casilla posterior al origen.
        fila_actual: int = origen[0] + paso_fila
        columna_actual: int = origen[1] + paso_columna

        while (fila_actual, columna_actual) != destino: # El bucle revisa hasta llegar al destino (este puede contener una pieza rival).
            pieza: Pieza | None = self.obtener_pieza((fila_actual, columna_actual))
            if pieza is not None:
                return False        # Si hay una pieza, termina el método.

            # Si está vacía, avanza a la siguiente.
            fila_actual = fila_actual + paso_fila
            columna_actual = columna_actual + paso_columna

        # Si se llega al destino sin encontrar obstáculos, el camino está libre.
        return True

    def validar_movimiento(self, texto: str, color_turno: str) -> tuple[str, str]:
        """Comprueba si un movimiento es válido para el color del turno.
        Devuelve las casillas de origen y destino normalizadas.
        Lanza ValueError indicando el primer motivo de rechazo si el movimiento no es válido."""

        # 1. Validación del formato.
        movimiento: tuple[str, str] = procesar_movimiento(texto)

        # Separación y conversión de las casillas.

        casilla_origen: str = movimiento[0]
        casilla_destino: str = movimiento[1]

        origen: tuple[int, int] = convertir_casilla(casilla_origen)
        destino: tuple[int, int] = convertir_casilla(casilla_destino)

        # 2. Comprobación de que existe desplazamiento.
        if origen == destino:
            raise ValueError("El origen y el destino son iguales. La pieza no se mueve.")

        # 3. Comprobación de que hay una pieza en el origen.
        pieza_origen: Pieza | None = self.obtener_pieza(origen)

        if pieza_origen is None:
            raise ValueError("No hay ninguna pieza en la casilla de origen.")

        # 4. Comprobación de que la pieza pertenece al jugador del turno.
        if pieza_origen.color != color_turno:
            raise ValueError("No es tu turno, es el de las " + color_turno + "s.")

        # 5. Comprobación de que el destino no contiene una pieza propia ni al rey rival.
        pieza_destino: Pieza | None = self.obtener_pieza(destino)

        if pieza_destino is not None:
            if pieza_destino.color == color_turno:
                raise ValueError("La casilla de destino está ocupada por una pieza propia.")
            if pieza_destino.nombre == "rey":
                raise ValueError("No se puede capturar al rey.")

        # 6. Validación de las reglas de movimiento de la pieza.
        movimiento_permitido: bool = pieza_origen.es_movimiento_valido(self, origen, destino)

        if not movimiento_permitido:
            raise ValueError("No es válido para esta pieza (" + pieza_origen.nombre + ").")

        # 7. Comprobación de que el movimiento no deja al rey propio en jaque.

        if self.deja_rey_en_jaque(origen, destino, color_turno):
            raise ValueError("Ese movimiento deja a tu propio rey en jaque.")

        # Superadas todas las comprobaciones, se devuelve el movimiento.
        return casilla_origen, casilla_destino

    def buscar_rey(self, color: str) -> tuple[int, int] | None:
        """Devuelve las coordenadas del rey del color indicado o None si no se encuentra en el tablero."""

        for fila in range(TAMANO_TABLERO):
            for columna in range(TAMANO_TABLERO):
                pieza: Pieza | None = self.casillas[fila][columna]
                if pieza is not None:
                    if pieza.nombre == "rey" and pieza.color == color:
                        # La matriz se recorre de arriba abajo, pero las coordenadas del juego cuentan desde la fila inferior.
                        fila_coordenada: int = TAMANO_TABLERO - 1 - fila

                        return fila_coordenada, columna

        return None

    def casilla_atacada(self, casilla: tuple[int, int], color_atacante: str) -> bool:
        """Comprueba si alguna pieza del color indicado podría atacar cierta casilla."""

        for fila in range(TAMANO_TABLERO):
            for columna in range(TAMANO_TABLERO):
                pieza: Pieza | None = self.casillas[fila][columna]
                if pieza is not None:
                    if pieza.color == color_atacante:

                        # Conversión de los índices de la matriz a coordenadas del juego.
                        fila_origen: int = TAMANO_TABLERO - 1 - fila
                        origen: tuple[int, int] = (fila_origen, columna)

                        # Caso peones: ataque diagonal, desplazamiento de una casilla.
                        if pieza.nombre == "peón":
                            if color_atacante == "blanca":
                                direccion: int = 1
                            else:
                                direccion = -1

                            # Se calcula el desplazamiento vertical teniendo en cuenta la dirección del peón.
                            diferencia_filas: int = casilla[0] - origen[0]
                            # Se calcula la distancia horizontal sin distinguir izquierda y derecha.
                            diferencia_columnas: int = abs(casilla[1] - origen[1])

                            if diferencia_filas == direccion and diferencia_columnas == 1:
                                return True

                        # Otros casos: reglas propias.
                        else:
                            if origen != casilla:
                                if pieza.es_movimiento_valido(self, origen, casilla):
                                    return True

        return False     # Si ninguna pieza puede llegar a esa casilla, no está atacada.

    def esta_en_jaque(self, color: str) -> bool:
        """Comprueba si el rey del color indicado está en jaque."""

        posicion_rey: tuple[int, int] | None = self.buscar_rey(color)
        if posicion_rey is None:
            return False

        # El atacante siempre será el color contrario al del rey.
        if color == "blanca":
            color_atacante: str = "negra"
        else:
            color_atacante = "blanca"

        return self.casilla_atacada(posicion_rey, color_atacante)

    def deja_rey_en_jaque(self, origen: tuple[int, int], destino: tuple[int, int], color: str) -> bool:
        """Simula un movimiento y comprueba si deja al rey propio en jaque."""

        # Conversión de filas a índices de la matriz.
        fila_origen: int = TAMANO_TABLERO - 1 - origen[0]
        fila_destino: int = TAMANO_TABLERO - 1 - destino[0]

        # Se conserva el contenido de ambas casillas para deshacer la simulación.
        pieza_origen: Pieza | None = self.casillas[fila_origen][origen[1]]
        pieza_destino: Pieza | None = self.casillas[fila_destino][destino[1]]

        # Aplicación del movimiento sin registrarlo en el historial.
        self.casillas[fila_destino][destino[1]] = pieza_origen
        self.casillas[fila_origen][origen[1]] = None

        rey_en_jaque: bool = self.esta_en_jaque(color)

        # Se recupera la posición otiginal, independientemente del resultado.
        self.casillas[fila_origen][origen[1]] = pieza_origen
        self.casillas[fila_destino][destino[1]] = pieza_destino

        return rey_en_jaque

    def tiene_movimientos_validos(self, color: str) -> bool:
        """Devuelve True si existe algún movimiento legal para el color indicado y False en caso contrario."""

        for fila in range(TAMANO_TABLERO):
            for columna in range(TAMANO_TABLERO):
                pieza: Pieza | None = self.casillas[fila][columna]
                if pieza is not None:
                    if pieza.color == color:

                        # Conversión de la posición de la pieza al formato letra-número.
                        fila_origen: int = TAMANO_TABLERO - fila
                        casilla_origen: str = (LETRAS_VALIDAS[columna] + str(fila_origen))

                        # Se prueban todas las casillas del tablero como posibles destinos.
                        for fila_destino in range(TAMANO_TABLERO):
                            for columna_destino in range(TAMANO_TABLERO):
                                casilla_destino: str = (
                                    LETRAS_VALIDAS[columna_destino] + str(TAMANO_TABLERO - fila_destino)
                                )

                                movimiento: str = (casilla_origen + " " + casilla_destino)
                                # Se descartan los movimientos rechazados por el validador.
                                try:
                                    self.validar_movimiento(movimiento, color)
                                except ValueError:
                                    pass            # Se captura la excepción y se prueba el siguiente destino.
                                else:
                                    return True

        # Ninguna pieza del color indicado dispone de un movimiento legal.
        return False

    def tablas_falta_material(self) -> bool:
        """Devuelve True si las piezas restantes en el tablero son insuficientes para dar jaque mate y False en caso contrario."""

        piezas_restantes: list[Pieza] = []
        colores_casillas_alfiles: list[int] = []

        for fila in range(TAMANO_TABLERO):
            for columna in range(TAMANO_TABLERO):
                pieza: Pieza | None = self.casillas[fila][columna]
                # Se guardan las piezas restantes, sin contar los reyes.
                if pieza is not None and pieza.nombre != "rey":
                    piezas_restantes.append(pieza)
                    # La paridad de la suma de fila y columna identifica el color de la casilla.
                    if pieza.nombre == "alfil":
                        color_casilla: int = (fila + columna) % 2
                        colores_casillas_alfiles.append(color_casilla)

        # CASO 1: rey contra rey.
        if len(piezas_restantes) == 0:
            return True

        # CASO 2: rey y alfil o rey y caballo contra rey.
        if len(piezas_restantes) == 1:
            if piezas_restantes[0].nombre in ("alfil", "caballo"):
                return True

        # CASO 3: solo quedan reyes y alfiles en casillas del mismo color.
        if len(colores_casillas_alfiles) == len(piezas_restantes):
            # Un único valor en el conjunto lo indica.
            if len(set(colores_casillas_alfiles)) == 1:
                return True

        return False


# __________ Partida: funciones __________

def guardar_historial(movimientos: list[str], ruta: str) -> bool:
    """Guarda el historial de movimientos en la ruta indicada, uno por línea.
    Devuelve True si se guarda correctamente y False si se produce un error de escritura."""

    # Se intenta abrir el fichero en modo escritura y guardar los movimientos del historial.
    try:
        with open(ruta, "w") as fichero:
            for movimiento in movimientos:
                fichero.write(movimiento + "\n")

    except OSError as error:
        print("No se pudo guardar el historial.", error)
        return False    # Se informa al usuario sin interrumpir el programa.

    return True


def cargar_historial(ruta: str) -> list[str]:
    """Devuelve la lista de movimientos recuperados de la ruta indicada.
    Si el fichero no existe, devuelve una lista vacía."""

    # Se inicializa una lista vacía para almacenar los movimientos recuperados.
    movimientos: list[str] = []

    # Se intenta abrir el fichero en modo lectura sin comprobar previamente si existe.
    try:
        with open(ruta, "r") as fichero:
            for linea in fichero:
                movimiento: str = linea.strip()
                # Se descartan las líneas vacías del fichero.
                if movimiento != "":
                    movimientos.append(movimiento)

    except FileNotFoundError:
        print()
        print("No hay partida guardada.")

    return movimientos


def guardar_coronaciones(coronaciones: dict[int, str], ruta: str) -> bool:
    """Guarda el diccionario de coronaciones (número de movimiento y pieza elegida) en la ruta indicada.
    Devuelve True si se guarda correctamente y False si se produce un error de escritura."""

    # Se intenta abrir el fichero en modo escritura, sustituyendo su contenido anterior.
    try:
        with open(ruta, "w") as fichero:
            for numero in coronaciones:
                fichero.write(str(numero) + " " + coronaciones[numero] + "\n")

    except OSError as error:
        print("No se pudieron guardar las coronaciones.", error)
        return False

    return True


def cargar_coronaciones(ruta: str) -> dict[int, str]:
    """Devuelve un diccionario con el número de movimiento y la pieza elegida en cada coronación. Si el fichero no existe, devuelve un diccionario vacío.
    Lanza ValueError si los datos guardados no son válidos."""

    # Se inicializa un diccionario vacío para almacenar las coronaciones recuperadas.
    coronaciones: dict[int, str] = {}

    try:
        with open(ruta, "r") as fichero:
            for linea in fichero:

                # Normalización y separación de los datos del registro.
                partes: list[str] = linea.strip().lower().split()

                # _____ Validación de los datos guardados _____

                # Cada registro debe contener un número de movimiento y una pieza.
                if len(partes) != 2:
                    raise ValueError("Formato inválido: " + linea.strip() + ".")

                for caracter in partes[0]:
                    if caracter not in "0123456789":
                        raise ValueError("Número de movimiento no válido: " + partes[0] + ".")

                # Se obtienen los dos datos de la coronación.
                numero: int = int(partes[0])
                eleccion: str = partes[1]

                # Cada movimiento puede tener una única coronación asociada.
                if numero <= 0:
                    raise ValueError("El número de movimiento debe ser positivo.")

                if numero in coronaciones:
                    raise ValueError("Coronación repetida en el movimiento " + str(numero) + ".")

                if eleccion not in PIEZAS_CORONACION:
                    raise ValueError("Pieza de coronación no válida: " + eleccion + ".")

                # Superadas las comprobaciones, se añade la coronación al diccionario.
                coronaciones[numero] = eleccion

    # El fichero es opcional: una partida puede no contener coronaciones.
    except FileNotFoundError:
        pass

    return coronaciones


def exportar_historial_csv(movimientos: list[str], ruta: str) -> bool:
    """Exporta el historial a la ruta CSV indicada, incluyendo número, turno, origen y destino de cada movimiento.
    Devuelve True si se exporta correctamente y False si se produce un error de escritura."""

    # Se intenta abrir el archivo CSV en modo escritura. Si ya existe, se sustituye su contenido.
    try:
        with open(ruta, "w", newline="") as fichero:                        # newline="" evita líneas vacías adicionales entre los movimientos.
            escritor = csv.writer(fichero)                                  # Se prepara el archivo para escribir los datos organizados.
            escritor.writerow(["numero", "turno", "origen", "destino"])     # Primera fila: cabecera del CSV.

            # Se recorre el historial para exportar cada movimiento en una fila diferente.
            for indice in range(len(movimientos)):
                numero: int = indice + 1            # Se suma 1 al índice para numerar los movimientos desde 1.
                if indice % 2 == 0:
                    turno: str = "blancas"          # Los impares corresponden a las blancas.
                else:
                    turno = "negras"                # Los pares corresponden a las negras,

                # Se separan las casillas del movimiento para exportarlas en columnas distintas.

                origen: str
                destino: str

                origen, destino = movimientos[indice].split()
                escritor.writerow([numero, turno, origen, destino])

    except OSError as error:
        print()
        print("No se pudo exportar el historial.", error)
        print()
        return False

    return True


def reconstruir_tablero(
    tablero: Tablero,
    movimientos: list[str],
    coronaciones: dict[int, str]
) -> str:
    """Reconstruye el tablero a partir del historial y las coronaciones, normalizando los movimientos guardados.
    Devuelve 'valida' si la partida puede continuar o 'terminada' si ha finalizado.
    Lanza ValueError si los datos guardados no son válidos."""

    # Se comprueba que las coronaciones correspondan a movimientos existentes.
    for numero in coronaciones:
        if numero <= 0 or numero > len(movimientos):
            raise ValueError("La coronación no corresponde a un movimiento del historial.")

    # Se recupera cada movimiento en el orden guardado.
    for indice in range(len(movimientos)):
        movimiento: str = movimientos[indice]

        if indice % 2 == 0:
            color_turno: str = "blanca"
            color_siguiente: str = "negra"
        else:
            color_turno = "negra"
            color_siguiente = "blanca"

        # Cada movimiento debe respetar las reglas y el turno correspondiente.
        casillas: tuple[str, str] = tablero.validar_movimiento(movimiento, color_turno)

        origen: tuple[int, int] = convertir_casilla(casillas[0])
        destino: tuple[int, int] = convertir_casilla(casillas[1])

        # Consulta de la pieza que se va a mover.
        pieza: Pieza | None = tablero.obtener_pieza(origen)

        # Identificación de la coronación y elección de la pieza.
        corona: bool = es_coronacion(pieza, destino)
        eleccion: str = "dama"
        numero_movimiento: int = indice + 1

        if not corona and numero_movimiento in coronaciones:
            raise ValueError("Se ha registrado una coronación en un movimiento que no corresponde.")

        if corona:
            if numero_movimiento in coronaciones:
                eleccion = coronaciones[numero_movimiento]

            if eleccion not in PIEZAS_CORONACION:
                raise ValueError("La pieza de coronación guardada no es válida.")

        # Se actualiza el historial con las casillas ya validadas y normalizadas.
        movimientos[indice] = casillas[0] + " " + casillas[1]
        # Se aplica el movimiento respetando la elección original.
        tablero.mover_pieza(origen, destino, eleccion)
        # Se comprueba si ha puesto fin a la partida.
        if not tablero.tiene_movimientos_validos(color_siguiente) or tablero.tablas_falta_material():
            # Si la partida ha terminado, este debe ser el último movimiento del historial.
            if indice != len(movimientos) - 1:
                raise ValueError("El historial contiene movimientos posteriores al final de la partida.")

            return "terminada"

    return "valida"


def contar_movimientos_por_pieza(
    movimientos: list[str],
    coronaciones: dict[int, str]
) -> dict[str, int]:
    """Reproduce el historial y las coronaciones sobre un tablero nuevo.
    Devuelve un diccionario con el número de movimientos por tipo de pieza.
    Lanza ValueError si no se puede reproducir un movimiento del historial."""

    # Tablero nuevo y diccionario vacío para reproducir el historial sin modificar el de la partida.
    tablero: Tablero = Tablero()
    cuenta: dict[str, int] = {}

    # Reproducción cronológica del historial.
    for indice in range(len(movimientos)):
        movimiento: str = movimientos[indice]

        # Conversión de casillas a coordenadas.
        casillas: tuple[str, str] = procesar_movimiento(movimiento)
        origen: tuple[int, int] = convertir_casilla(casillas[0])
        destino: tuple[int, int] = convertir_casilla(casillas[1])

        # Consulta de pieza antes de realizar el movimiento.
        pieza: Pieza | None = tablero.obtener_pieza(origen)
        if pieza is None:
            raise ValueError("No hay ninguna pieza en la casilla de origen.")

        # Si es el primer movimiento de este tipo de pieza, el recuento comienza en cero.
        nombre: str = pieza.nombre
        cuenta[nombre] = cuenta.get(nombre, 0) + 1

        # Se recupera la elección de coronación, si existe.
        eleccion: str = coronaciones.get(indice + 1, "dama")

        # Se aplica el movimiento sin anunciar coronaciones sobre el tablero nuevo para reproducir la partida.
        tablero.mover_pieza(origen, destino, eleccion, False)

    return cuenta


def mostrar_estadisticas(
    movimientos: list[str],
    coronaciones: dict[int, str]
) -> None:
    """Muestra el número de movimientos por color y tipo de pieza a partir del historial y las coronaciones,
    tanto por consola como mediante un gráfico de barras para los tipos de pieza.
    No modifica el estado de la partida."""

    # Se calcula el número de movimientos realizados por cada color.
    total: int = len(movimientos)
    blancas: int = (total + 1) // 2     # Las blancas realizan uno más cuando el total es impar.
    negras: int = total // 2

    # Se recupera el recuento de movimientos mediante la reproducción del historial.
    cuenta: dict[str, int] = contar_movimientos_por_pieza(movimientos, coronaciones)

    # _____ Estadísticas por consola _____

    print()
    print("________________________________")
    print()
    print("ESTADÍSTICAS DE LA PARTIDA")
    print()
    print("Movimientos de las blancas:", blancas)
    print("Movimientos de las negras:", negras)
    print()
    print("Movimientos por tipo de pieza:")

    for nombre in cuenta:                   # Se recorre el diccionario para mostrar el recuento de cada tipo de pieza.
        print(nombre + ":", cuenta[nombre])

    print("________________________________")
    print()

    # _____ Representación gráfica _____

    figura, ejes = plt.subplots()                           # Se crea la figura con sus ejes.

    # Los tipos de pieza forman las categorías y sus recuentos, las alturas.
    ejes.bar(list(cuenta.keys()), list(cuenta.values()))

    ejes.set_title("Movimientos por tipo de pieza")
    ejes.set_xlabel("Tipo de pieza")
    ejes.set_ylabel("Número de movimientos")

    # Se muestra la figura y se libera al cerrar la ventana.
    plt.show()
    plt.close(figura)

def pedir_entrada(mensaje: str) -> str:
    """Pide una entrada. Si se interrumpe, la trata como 'salir' y permite finalizar la partida de forma controlada."""

    # Se intenta leer la entrada introducida por el usuario.
    try:
        return input(mensaje)

    # Las interrupciones y el fin de entrada se convierten en una orden de salida.
    except (EOFError, KeyboardInterrupt):
        print()
        print("Partida interrumpida.")
        return "salir"


def gestionar_turno(tablero: Tablero, color_turno: str, historial: list[str], coronaciones: dict[int, str]) -> str:
    """Solicita una orden al jugador del color indicado y gestiona el movimiento, el historial y las coronaciones.
    Devuelve 'valido', 'invalido', 'estadisticas', 'exportar' o 'salir'."""

    print("Turno de las " + color_turno + "s")

    texto: str = pedir_entrada("Introduce un movimiento (origen destino), 'estadisticas', 'exportar' o 'salir': ")

    # Identificación de órdenes especiales, que no consumen turno:
    orden: str = texto.strip().lower()

    if orden == "salir":
        return "salir"
    if orden == "exportar":
        return "exportar"
    if orden == "estadisticas":
        return "estadisticas"

    # Validación del movimiento introducido:
    try:
        movimiento: tuple[str, str] = tablero.validar_movimiento(
            texto, color_turno
        )

    except ValueError as error:
        print()
        print("Movimiento rechazado:", error)
        print()
        return "invalido"   # Se finaliza la función sin movimiento, conservando el turno.

    # Separación y conversión de casillas.

    casilla_origen: str = movimiento[0]
    casilla_destino: str = movimiento[1]

    origen: tuple[int, int] = convertir_casilla(casilla_origen)
    destino: tuple[int, int] = convertir_casilla(casilla_destino)

    # _____ Coronación del peón _____

    pieza: Pieza | None = tablero.obtener_pieza(origen)
    eleccion: str = "dama"  # Opción de coronación por defecto.

    if es_coronacion(pieza, destino):
        print()
        print("¡Coronación del peón!")

        eleccion = pedir_entrada("Elige en qué pieza se convierte (dama, torre, alfil o caballo): ").strip().lower()
        while eleccion not in PIEZAS_CORONACION:
            if eleccion == "salir":
                return "salir"
            # Se pide una pieza hasta que la elección sea válida.
            eleccion = pedir_entrada("Pieza no válida. Elige dama, torre, alfil o caballo: ").strip().lower()

    # _____ Aplicación y almacenamiento del movimiento _____

    try:
        tablero.mover_pieza(origen, destino, eleccion)

    except ValueError as error:
        print("Movimiento rechazado:", error)
        return "invalido"

    # La coronación se registra únicamente después de aplicar correctamente el movimiento.
    if es_coronacion(pieza, destino):
        numero_movimiento: int = len(historial) + 1
        coronaciones[numero_movimiento] = eleccion

    # Actualización y guardado del historial de la partida.
    historial.append(casilla_origen + " " + casilla_destino)   # Se añade el movimiento al final del historial.
    guardar_historial(historial, RUTA_PARTIDA)
    guardar_coronaciones(coronaciones, RUTA_CORONACIONES)

    print("Movimiento aplicado:", casilla_origen, "->", casilla_destino)

    print()
    print("________________________________")
    print()

    tablero.imprimir_tablero()  # Se imprime el tablero con la nueva posición.

    # Se indica que el movimiento se ha realizado correctamente, lo que permite avanzar de turno si la partida continúa.
    return "valido"


def comprobar_estado_partida(tablero: Tablero, color: str) -> bool:
    """Comprueba la situación del jugador del color indicado y anuncia jaque, jaque mate, rey ahogado o tablas por falta de material.
    Devuelve True si la partida ha terminado y False si continúa."""

    en_jaque: bool = tablero.esta_en_jaque(color)
    tiene_movimientos: bool = tablero.tiene_movimientos_validos(color)

    if en_jaque:
        if not tiene_movimientos:
            print("Jaque mate.")
            if color == "blanca":
                print("Ganan las negras.")
            else:
                print("Ganan las blancas.")
            return True
        print("Jaque a las " + color + "s.")

    elif not tiene_movimientos:
        if color == "blanca":
            print("¡Rey blanco ahogado!")
        else:
            print("¡Rey negro ahogado!")
        # Sin jaque y sin movimientos legales: rey ahogado, que son tablas.
        print("La partida termina en tablas.")
        return True

    if tablero.tablas_falta_material():
        print("La partida termina en tablas por falta de material.")
        return True

    return False


def procesar_turno(
    tablero: Tablero,
    color: str,
    historial: list[str],
    coronaciones: dict[int, str]
) -> str:
    """Procesa el resultado del turno del jugador y devuelve el siguiente estado de la partida:
    'turno_blancas', 'turno_negras' o 'fin_partida'."""

    # Se obtiene el resultado de la acción realizada.
    resultado: str = gestionar_turno(tablero, color, historial, coronaciones)

    # Estado que se conserva cuando no se realiza un movimiento válido.
    estado_actual: str = "turno_" + color + "s"

    # Identificación del color del siguiente turno.
    if color == "blanca":
        color_siguiente: str = "negra"
    else:
        color_siguiente = "blanca"

    # _____ Procesamiento del resultado del turno _____

    # CASO 1: Finalización controlada con salida voluntaria o interrupción de la partida.
    if resultado == "salir":

        # Se guardan los movimientos y las elecciones de coronación antes de finalizar la partida.
        guardar_historial(historial, RUTA_PARTIDA)
        guardar_coronaciones(coronaciones, RUTA_CORONACIONES)

        return "fin_partida"

    # CASO 2: Exportación del historial.
    elif resultado == "exportar":
        exportacion_correcta: bool = exportar_historial_csv(historial, RUTA_CSV)
        if exportacion_correcta:
            print("________________________________")
            print()
            print("Historial exportado a " + RUTA_CSV + ".")
            print("________________________________")
            print()

    # CASO 3: Consulta de estadísticas de la partida.
    elif resultado == "estadisticas":
        try:
            mostrar_estadisticas(historial, coronaciones)

        except ValueError as error:
            print("No se pudieron calcular las estadísticas.", error)

    # CASO 4: Movimiento válido.
    elif resultado == "valido":
        # Tras aplicar el movimiento, se comprueba la situación del jugador rival.
        partida_terminada: bool = comprobar_estado_partida(tablero, color_siguiente)
        if partida_terminada:
            return "fin_partida"

        # Si la partida continúa, se devuelve el estado correspondiente al otro color.
        return "turno_" + color_siguiente + "s"

    # Los movimientos rechazados, la exportación y las estadísticas conservan el turno actual.
    return estado_actual


# __________ Bucle principal: máquina de estados __________

def jugar_partida() -> None:
    """Inicia o recupera una partida de ajedrez y controla la alternancia de turnos
    mediante una máquina de estados hasta que la partida termina o el usuario decide salir."""

    # ________ Tablero e historial inicial ________

    tablero: Tablero = Tablero()
    historial: list[str] = []
    coronaciones: dict[int, str] = {}

    # _____ Elegir partida nueva o cargar una guardada _____

    try:
        movimientos_guardados: list[str] = cargar_historial(RUTA_PARTIDA)

    except ValueError as error:
        print("El archivo guardado no es válido.", error)
        print("Se inicia una partida nueva.")
        movimientos_guardados = []

    except OSError as error:
        print("No se pudo leer la partida guardada.", error)
        print("Se inicia una partida nueva.")
        movimientos_guardados = []

    if len(movimientos_guardados) != 0:
        opcion: str = pedir_entrada("¿Quieres cargar una partida guardada? (s/n): ").strip().lower()

        while opcion not in ("s", "n", "salir"):
            opcion = pedir_entrada("Opción no válida. Escribe s o n: ").strip().lower()

        if opcion == "salir":
            print("Fin de la partida. ¡Hasta la próxima!")
            return  # Se conserva la partida guardada.

        if opcion == "s":
            try:
                historial = movimientos_guardados
                coronaciones = cargar_coronaciones(RUTA_CORONACIONES)

                # Reconstrucción del tablero reproduciendo los movimientos guardados.
                resultado_carga: str = reconstruir_tablero(tablero, historial, coronaciones)

            except ValueError as error:
                print("El archivo guardado no es válido.", error)
                print("Se inicia una partida nueva.")
                tablero = Tablero()
                historial = []
                coronaciones = {}

            except OSError as error:
                print("No se pudo leer la partida guardada.", error)
                print("Se inicia una partida nueva.")
                tablero = Tablero()
                historial = []
                coronaciones = {}

            else:

                # Solo se recuperan partidas que todavía pueden continuar.
                if resultado_carga == "terminada":
                    print()
                    print("La partida guardada ya había terminado. Se inicia una partida nueva.")
                    tablero = Tablero()
                    historial = []
                    coronaciones = {}

                else:
                    print()
                    print("Partida cargada correctamente.")

    # _____ Mostrar tablero y mensaje de inicio _____

    print()

    if len(historial) == 0:
        print("Comienza una nueva partida. ¡Mucha suerte!")
    else:
        print("¡Que continúe la partida!")

    print()
    tablero.imprimir_tablero()

    # _____ Recuperar el turno _____

    estado: str = "turno_blancas"   # Las blancas siempre empiezan una partida nueva.

    if len(historial) % 2 != 0:     # Un historial impar indica que siguen las negras.
        estado = "turno_negras"

    # _____ Máquina de estados _____

    # Cada turno devuelve el estado que debe adoptar la partida.
    while estado != "fin_partida":

        # ________ Turno de las blancas ________
        if estado == "turno_blancas":
            estado = procesar_turno(tablero, "blanca", historial, coronaciones)

        # ________ Turno de las negras ________
        elif estado == "turno_negras":
            estado = procesar_turno(tablero, "negra", historial, coronaciones)

    print()
    print("________________________________")
    print()
    print("Fin de la partida. ¡Hasta la próxima!")
    print()

# La partida comienza cuando se ejecuta directamente el archivo Python.
if __name__ == "__main__":
    jugar_partida()