import random

# =========================================================
# ENTORNO DE PALACIO
# =========================================================

def elegir_celda_libre(ocupadas, n):
    """
    Args: 
        · ocupadas (set): guarda las celdas ya ocupadas con elementos del tablero
        · n (int): tamano del tablero
    Return: 
        · i (int): posición en el eje x del tablero
        · j (int): posicion en el eje y del tablero
    Función que nos permite encontrar una celda libre para colocar un nuevo 
    elemento del tablero sin pisar ningún otro.
    """
    i = 0
    j = 0
    while (i, j) in ocupadas:
        i = random.randint(0, n - 1)
        j = random.randint(0, n - 1)
    ocupadas.add((i, j))
    return i, j


def generar_tablero(n=6):
    """
    Args: 
        · n (int): tamano del tablero
    Return: 
        · tablero (list(list(str))): matriz tablero
        · pos_willard (tuple): posición inicial de willard
        · pos_kurtz (tuple): posicion inicial de kurtz
    Genera un tablero nuevo por cada partida con posiciones nuevas y aleatorias de los
    distintos elementos.
    """
    # creo la matriz tablero inicial
    tablero = [["·" for _ in range(n)] for _ in range(n)]
    pos_willard = (0, 0)
    ocupadas = {pos_willard}

    # coloco 3 precipicios
    for _ in range(3):
        i, j = elegir_celda_libre(ocupadas, n)
        tablero[i][j] = "P"

    # coloco el soldado
    i, j = elegir_celda_libre(ocupadas, n)
    tablero[i][j] = "S"

    # coloco a kurtz
    i, j = elegir_celda_libre(ocupadas, n)
    tablero[i][j] = "CK"
    pos_kurtz = (i, j)

    # coloco la salida
    i, j = elegir_celda_libre(ocupadas, n)
    tablero[i][j] = "E"

    return tablero, pos_willard, pos_kurtz


def imprimir_tablero(estado, n=6):
    """
    Args: 
        · estado (dict): estado del juego en cada momento
        · n (int): tamano del tablero
    Muestra la vista del agente, inicialmente vacía.
    Marca las casillas visitadas con -
    """
    pos_willard = estado["posicion"]
    vista = estado["vista"]
    ancho = 8 #

    for i in range(n):
        fila = []
        for j in range(n):
            if (i, j) == pos_willard:
                # Añadimos la causa de la muerte en la celda
                if estado["fin"] and (not estado["vivo"]):
                    if estado["kurtz"]:
                        celda = (f"W|CK|{estado['muerte_en']}")
                    else:
                        celda = (f"W|{estado['muerte_en']}")
                else:
                    if estado["kurtz"]:
                        celda = "W|CK"
                    else:
                        celda = "W"
            else:
                celda = vista[i][j]
            fila.append(celda.center(ancho))
        print(" ".join(fila))
    print("\n")
    return


# =========================================================
# ACCIONES
# =========================================================

def mover(estado, accion, n=6):
    """
    Args: 
        · estado (dict): estado del juego en cada momento
        · accion (str): dirección en la que desea moverse
        · n (int): tamano del tablero
    Return: 
        · estado (dict): estado del juego actualizado
    Permite a Willard moverse en el tablero
    """
    movimientos = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}

    estado["grito"] = False

    if not estado["vivo"]:
        estado["fin"] = True
        return estado

    i0, j0 = estado["posicion"]
    i = i0 + movimientos[accion][0]
    j = j0 + movimientos[accion][1] 

    if i < 0 or i >= n or j < 0 or j >= n:
        return estado

    estado["posicion"] = (i, j)
    celda = estado["tablero"][i][j]

    if celda == "P":
        estado["vivo"] = False
        estado["fin"] = True
        estado["causa_muerte"] = "precipicio"
        estado["muerte_en"] = "P"
        return estado

    # si el soldado está muerto, puedo pasar por su celda sin morir
    if celda == "S" and estado["soldado_vivo"]:
        estado["vivo"] = False
        estado["fin"] = True
        estado["causa_muerte"] = "soldado"
        estado["muerte_en"] = "S"
        return estado

    if celda == "CK":
        estado["kurtz"] = True

    return estado


def arrojar_granada(estado, direccion, n=6):
    """
    Args: 
        · estado (dict): estado del juego en el momento
        · accion (str): dirección en la que desea arrojar la granada
        · n (int): tamano del tablero
    Return: 
        · estado (dict): estado del juego actualizado
    Permite a Willard lanzar una granada que puede matar al soldado enemigo si acierta
    """
    movimientos = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}

    estado["grito"] = False

    if not estado["vivo"]:
        estado["fin"] = True
        return estado

    if estado["granada_usada"]:
        return estado

    i0, j0 = estado["posicion"]
    i = i0 + movimientos[direccion][0]
    j = j0 + movimientos[direccion][1] 

    if i<0 or i>=n or j<0 or j>=n:
        return estado

    estado["granada_usada"] = True

    if estado["soldado_vivo"] and estado["tablero"][i][j] == "S":
        estado["soldado_vivo"] = False
        estado["grito"] = True

        # Añadimos conocimiento: ya NO hay soldado en (i,j)
        estado["KB"].add((negacion(literal_soldado(i, j)),))

        # Si la vista lo tenía como "S", limpiamos (no lo marcamos como visitado)
        if estado["vista"][i][j] == "S":
            estado["vista"][i][j] = "·"

    return estado


def salir(estado, n=6):
    """
    Args: 
        · estado (dict): estado del juego en el momento
        · n (int): tamano del tablero
    Return: 
        · estado (dict): estado del juego actualizado
    Permite a Willard salir del juego si encuentra la salida y va acompañado de Kurtz
    """
    if not estado["vivo"]:
        return estado

    i, j = estado["posicion"]
    if estado["tablero"][i][j] != "E":
        return estado

    if estado["kurtz"]:
        estado["victoria"] = True
        estado["fin"] = True

    return estado


# =========================================================
# PERCEPTOS
# =========================================================

def adyacentes(i0, j0, n=6):
    """
    Args: 
        · i0 (int): posición en el eje x
        · j0 (int): posición en el eje y
        · n (int): tamano del tablero
    Return: 
        · validas (list(tuple)): lista de tuplas con las coordenadas de las celdas adyacentes
    Encuentra las celdas adyacentes a una posición dada
    """
    coordenadas = [(i0-1,j0),(i0+1,j0),(i0,j0-1),(i0,j0+1)]
    coord_validas = []
    for i, j in coordenadas:
        if i>=0 and i<n and j>=0 and j<n:
            coord_validas.append((i, j))
    return coord_validas


def obtener_perceptos(estado, n=6):
    """
    Args: 
        · estado (dict): estado del juego en el momento
        · n (int): tamano del tablero
    Return: 
        · perceptos (list(bool)): lista de booleanos con los perceptos necesarios para actuar
    """
    tablero = estado["tablero"]
    i, j = estado["posicion"]

    bri = False
    for coord in adyacentes(i,j,n):
        if tablero[coord[0]][coord[1]] == "P":
            bri = True

    ronq = False
    for coord in adyacentes(i,j,n):
        if tablero[coord[0]][coord[1]] == "S" and estado["soldado_vivo"]:
            ronq = True

    respl = False
    for coord in adyacentes(i,j,n):
        if tablero[coord[0]][coord[1]] == "E":
            respl = True
    if tablero[i][j] == "E":
        respl = True
    
    par_up = (i==0)
    par_down = (i==n-1)
    par_left = (j==0)
    par_right = (j==n-1)

    gri = estado["grito"]
    
    perceptos = [bri, ronq, respl, par_up, par_down, par_left, par_right, gri]

    return perceptos


# =========================================================
# LÓGICA PROPOSICIONAL
# =========================================================

def literal_precipicio(i, j):
    """
    Args: 
        · i (int): posicion en el eje x
        · j (int): posicion en el eje y
    Return: 
        · (str): string que represente un literal
    Genera el literal de la existencia de un precipicio
    """
    return f"P({i},{j})"

def literal_soldado(i, j):
    """
    Args: 
        · i (int): posicion en el eje x
        · j (int): posicion en el eje y
    Return: 
        · (str): string que represente un literal
    Genera el literal de la existencia de un soldado
    """
    return f"S({i},{j})"

def KB_clear():
    """
    Returns:
        · kb (set): base de conocimiento vacía
    Genera la base de conocimiento inicial, vacía
    """
    kb = set()
    return kb

def normalizar_clausula(literales):
    """
    Args: 
        · literales (iterable(str)): lista o set de strings literales
    Return: 
        · tuple(str): claúsula normalizada
    Normaliza una claúsula a CNF
    """
    return tuple(sorted(set(literales)))

def negacion(literal):
    """
    Args: 
        · literal (str / tuple(str)): literal unitario
    Return: 
        · str: literal negado
    Devuelve la negación de un literal, ya venga como tupla unitaria ("X", ) o como string
    """
    if type(literal) == tuple:
        if len(literal) == 0:
            raise ValueError("Literal vacío no se puede negar")
        literal = literal[0]

    if literal[0] == "~":
        return literal[1:]
    return "~" + literal


# =========================================================
# Añadir claúsulas a la base de conocimiento
# =========================================================

def anadir_celda_visitada(KB, i, j):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · i (int): posición en el eje x
        · j (int): posición en el eje y  
    Modifica la base de conocimiento añadiendo celdas ya visitadas no peligrosas 
    """
    # donde me encuentro significa que no hay ni precipicio ni soldado
    KB.add((negacion(literal_precipicio(i, j)),))
    KB.add((negacion(literal_soldado(i, j)),))
    return

def anadir_brisa(KB, i, j, hay_brisa, n=6):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · i (int): posición en el eje x
        · j (int): posición en el eje y  
        · hay_brisa (bool): percepto brisa
        · n (int): tamaño del tablero

    Modifica la base de conocimiento añadiendo información sobre precipicios adyacentes usando
    el percepto brisa.
    """
    celdas_adyacentes = adyacentes(i, j, n)
    
    # Si no hay brisa, afirmamos que no hay precipicio en ninguna adyacente
    if not hay_brisa:
        for (x, y) in celdas_adyacentes:
            KB.add((negacion(literal_precipicio(x, y)),))
        return
    # Si hay brisa, al menos una adyacente tiene precipicio
    clausula = [literal_precipicio(x, y) for (x, y) in celdas_adyacentes]
    KB.add(normalizar_clausula(clausula))


def anadir_ronquido(KB, i, j, hay_ronquido, soldado_vivo, n=6):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · i (int): posición en el eje x
        · j (int): posición en el eje y  
        · hay_ronquido (bool): percepto ronquido
        · n (int): tamaño del tablero

    Modifica la base de conocimiento añadiendo información sobre el soldado enemigo en celdas
    adyacentes usando el percepto ronquido.
    """
    celdas_adyacentes = adyacentes(i, j, n)

    # Si el soldado está muerto, marcamos para asegurarnos que en las adyacentes no se encuentra.
    if not soldado_vivo:
        for (x, y) in celdas_adyacentes:
            KB.add((negacion(literal_soldado(x, y)),))
        return

    # Si no hay ronquido, sabemos que en ninguna de las celdas adyacentes se encuentra el soldado
    if not hay_ronquido:
        for (x, y) in celdas_adyacentes:
            KB.add((negacion(literal_soldado(x, y)),))
        return

    # Si hay ronquido, en una adyacente está el soldado
    clausula = [literal_soldado(x, y) for (x, y) in celdas_adyacentes]
    KB.add(normalizar_clausula(clausula))


# =========================================================
# RESOLUCIÓN
# =========================================================

def resolver_clausulas(c1, c2):
    """
    Args:
        · c1 (tuple(str)): claúsula 1
        · c2 (tuple(str)): claúsula 2
    Returns:
        · conclusiones (list(tuple(str))): lista de claúsulas resueltas normalizadas
    Calcula los resolventes entre dos claúsulas sigueindo el método de resolución.
    Puede contener la claúsula vacía, de existir una contradicción
    """
    conclusiones = []
    c1 = set(c1)
    c2 = set(c2)

    for literal in c1:
        neg = negacion(literal)
        if neg in c2:
            sol = set()
            for x in c1:
                if x!=literal:
                    sol.add(x)
            for x in c2:
                if x!=neg:
                    sol.add(x)
            conclusiones.append(normalizar_clausula(sol))

    return conclusiones


def resolution(KB):
    """
    Args:
        · KB (set(tuple(str))): base de conocimiento en CNF
    Returns:
        · bool: dice si la base de conocimiento es contradictoria o no
    Aplica el algoritmo de resolución para determinar si una base de 
    conocimiento es inconsistente o no. Si se puede derivar la claúsula vacía 
    (contradicción) o no. 
    """
    # me aseguro que tiene la forma correcta
    KB = set(KB)
    kb = list(KB)

    while True:
        clausulas_nuevas = set()
        k = len(kb)

        i = 0
        while i < k:
            j = i + 1
            while j < k:
                c1 = kb[i]
                c2 = kb[j]

                conclusiones = resolver_clausulas(c1, c2)
                for c in conclusiones:
                    if len(c) == 0:
                        return True        # contradicción
                    if c not in KB:
                        clausulas_nuevas.add(c)
                j += 1
            i += 1

        # si no se ha generado nada nuevo, no existe contradicción
        if len(clausulas_nuevas) == 0:
            return False
        
        # añado las claúsulas nuevas
        for c in clausulas_nuevas:
            KB.add(c)

        kb = list(KB)


def kb_consistente(KB):
    """
    Args:
        · KB (set(tuple(str))): base de conocimiento en CNF
    Returns:
        · bools: True si no hay contradicción
    Comprueba que la base de conocimiento no tenga ninguna contradicción
    """
    return not resolution(set(KB))


def entail(kb0, alpha):
    """
    Args:
        · kb0 (set(tuple(str))): base de conocimiento inicial en CNF    
        · alpha (str): literal a comprobar si se puede derivar de la base de conocimiento
    Returns:
        · bools: True si la base de conocimiento implica alpha
    Comprueba que la base de conocimiento implica alpha usando resolución
    """
    if not kb_consistente(kb0):
        return False

    copia = set(kb0)
    copia.add((negacion(alpha),))
    return resolution(copia)


# =========================================================
# DEDUCCIONES
# =========================================================

def celda_segura(KB, i, j):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · i (int): posición en el eje x
        · j (int): posición en el eje y 
    Returns:
        · bool: True si la celda es segura
    Comprueba que una celda es completamente segura de atravesar (no contiene con certeza
    ni al soldado ni un precipicio) 
    """
    return entail(KB, negacion(literal_precipicio(i, j))) and entail(KB, negacion(literal_soldado(i, j)))


def celda_posible(KB, i, j):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · i (int): posición en el eje x
        · j (int): posición en el eje y 
    Returns:
        · bool: True si la celda es segura
    Comprueba que una celda puede ser segura de atravesar (no puedo demostrar con certeza que no
    contiene ni al soldado ni un precipicio) 
    """
    if entail(KB, literal_precipicio(i, j)):
        return False
    if entail(KB, literal_soldado(i, j)):
        return False
    return True


def movimientos_seguros(KB, estado, n=6):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · estado (dict): estado actual del agente
        · n (int): tamaño del tablero
    Returns:
        · seguros (list(str)): lista de direcciones seguras
    Devuelve los movimientos que llevan a celdas seguras
    """
    i0, j0 = estado["posicion"]
    coordenadas = {"U": (i0-1,j0), "D": (i0+1,j0), "L": (i0,j0-1), "R": (i0,j0+1)}
    seguros = []
    for direccion, (x, y) in coordenadas.items():
        if 0<=x<n and 0<=y<n and celda_segura(KB, x, y):
            seguros.append(direccion)
    return seguros


def movimientos_posibles(KB, estado, n=6):
    """
    Args: 
        · KB (set(tuple(str))): base de conocimiento en CNF
        · estado (dict): estado actual del agente
        · n (int): tamaño del tablero
    Returns:
        · posibles (list(str)): lista de direcciones posibles
    Devuelve los movimientos que llevan a celdas posibles
    """
    i0, j0 = estado["posicion"]
    coordenadas = {"U": (i0-1,j0), "D": (i0+1,j0), "L": (i0,j0-1), "R": (i0,j0+1)}

    posibles = []
    for d, (x, y) in coordenadas.items():
        if 0<=x<n and 0<=y<n and celda_posible(KB, x, y):
            posibles.append(d)
    return posibles


# =========================================================
# TABLERO VISIBLE PARA EL AGENTE
# =========================================================

def actualizar_vista(estado, n=6):
    """
    Args: 
        · estado (dict): estado actual del agente
        · n (int): tamaño del tablero
    Actualiza la vista del agente según la información que hemos inferido
    Muestra celdas visitadas (-), precipicios (P), soldado (S), salida (E) y a Kurtz (CK), además de 
    la posición actual de Willard (W).2
    """
    tablero = estado["tablero"]
    vista = estado["vista"]
    kb = estado["KB"]

    i, j = estado["posicion"]

    # La anterior se queda con "-"
    vista[i][j] = "-"

    # Al cisitar en E o CK, puedo verlo
    if tablero[i][j] == "E":
        vista[i][j] = "E"
    if tablero[i][j] == "CK":
        vista[i][j] = "CK"

    # Si ya llevas a Kurtz, la celda original de CK pasa a "-"
    if estado["kurtz"]:
        x, y = estado["pos_kurtz"]
        if vista[x][y] == "CK":
            vista[x][y] = "-"

    # Solo actualizo en la celda actual y adyacentes para ser más eficientes
    celdas = [(i, j)] + adyacentes(i, j, n)
    for (x, y) in celdas:
        if vista[x][y] == "·":
            if entail(kb, literal_precipicio(x, y)):
                vista[x][y] = "P"
            elif entail(kb, literal_soldado(x, y)):
                vista[x][y] = "S"


# =========================================================
# TOMA DE DECISIÓN
# =========================================================

def leer_accion():
    """
    Returns:
        · str/tuple(str): acción a realizar
    Lee la acción introducida por el usuario
    """
    accion = (input("Accion (WASD -> mover, G+WASD -> granada, X -> salir): ")).strip().upper()

    if accion == "W":
        return "U"
    if accion == "A":
        return "L"
    if accion == "S":
        return "D"
    if accion == "D":
        return "R"
    if accion == "X":
        return "EXIT"

    if len(accion) == 2 and accion[0] == "G":
        if accion[1] == "W":
            return ("G", "U")
        if accion[1] == "A":
            return ("G", "L")
        if accion[1] == "S":
            return ("G", "D")
        if accion[1] == "D":
            return ("G", "R")

    return None


def realizar_accion(estado, accion, seguros, posibles):
    """
    Args: 
        · estado (dict): estado actual del agente
        · accion (str/tuple(str)): acción a ejecutar
        · seguros (list(str)): movimientos seguros disponibles
        · posibles (list(str)): movimientos posibles disponibles
    Returns:
        · dict: nuevo estado
    Ejecuta la acción deseada por el usuario y devuelve el nuevo estado del agente tras la ejecución
    """
    if accion == "EXIT":
        return salir(estado)

    if type(accion) == tuple and accion[0] == "G":
        return arrojar_granada(estado, accion[1])

    direccion = accion
    if direccion in seguros:
        return mover(estado, direccion)
    if direccion in posibles:
        return mover(estado, direccion)

    print("Movimiento peligroso (deducido).")
    return estado


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    tablero, pos, pos_kurtz = generar_tablero()

    estado = {
        "tablero": tablero,
        "posicion": pos,
        "pos_kurtz": pos_kurtz,
        "vivo": True,
        "kurtz": False,
        "soldado_vivo": True,
        "granada_usada": False,
        "grito": False,
        "victoria": False,
        "fin": False,
        "KB": KB_clear(),
        "vista": [["·" for _ in range(6)] for _ in range(6)],
        "causa_muerte": None,
        "muerte_en": None
    }


    while not estado["fin"]:
        # perceptos
        perceptos = obtener_perceptos(estado)
        i, j = estado["posicion"]

        # actualizo KB y la vista del agente en cada iteración
        anadir_celda_visitada(estado["KB"], i, j)
        anadir_brisa(estado["KB"], i, j, perceptos[0])
        anadir_ronquido(estado["KB"], i, j, perceptos[1], estado["soldado_vivo"])

        actualizar_vista(estado)
        imprimir_tablero(estado)

        # sugerencias de movimiento
        seguros = movimientos_seguros(estado["KB"], estado)
        posibles = [m for m in movimientos_posibles(estado["KB"], estado) if m not in seguros]

        print("\t· Perceptos:", perceptos)
        print("\t· Movimientos seguros:", seguros)
        print("\t· Movimientos posibles:", posibles)
        print("")

        if perceptos[2]:
            print("Resplandor detectado")

        # leo acción
        accion = None
        while accion is None:
            accion = leer_accion()

        # ejecuto acción
        estado = realizar_accion(estado, accion, seguros, posibles)

        # compruebo si he terminado
        if not estado["vivo"]:
            print("HAS MUERTO -> Causa de muerte:", estado["causa_muerte"], "\n")
            estado["fin"] = True

        if estado["victoria"]:
            print("HAS GANADO\n")
            estado["fin"] = True
        

    actualizar_vista(estado)
    imprimir_tablero(estado)

