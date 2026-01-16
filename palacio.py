import random
import numpy as  np

# =========================================================
# ENTORNO DE PALACIO
# =========================================================

def adyacentes(i0, j0, n=6):
    """
    Args: 
        · i0 (int): posición en el eje x
        · j0 (int): posición en el eje y
        · n (int): tamano del tablero
    Return: 
        · validas (list(tuple(int))): lista de tuplas con las coordenadas de las celdas adyacentes
    Encuentra las celdas adyacentes a una posición dada
    """
    coordenadas = [(i0-1,j0),(i0+1,j0),(i0,j0-1),(i0,j0+1)]
    validas = []
    for i, j in coordenadas:
        if i>=0 and i<n and j>=0 and j<n:
            validas.append((i, j))
    return validas


def elegir_celda_aleatoria(n, prohibidas):
    """
    Args: 
        · n (int): tamano del tablero
        · prohibidas (list(tuple(int))): celdas en las que no se puede colocar
    Return: 
        · tuple(int): coordenadas elegidas
    Devuelve una celda aleatoria que cumpla las condiciones pedidas en el enunciado para colocar
    """
    i = random.randint(0, n-1)
    j = random.randint(0, n -1)
    while (i, j) in prohibidas:
        i = random.randint(0, n-1)
        j = random.randint(0, n-1)
    return (i, j)

    
def generar_tablero(n=6):
    """
    Args: 
        · n (int): tamano del tablero
    Return: 
        · tablero (list(list(str))): matriz de tamano n con los elementos del palacio
        · pos_willard: posición inicial de willard (0,0)
    Genera un tablero aleatorio en cada partida acorde a las normas del enunciado
    """
    tablero = [["·" for _ in range(n)] for _ in range(n)]
    pos_willard = (0, 0)

    prohibidas = [pos_willard]

    posF = elegir_celda_aleatoria(n, prohibidas)
    posP = elegir_celda_aleatoria(n, prohibidas)
    posD = elegir_celda_aleatoria(n, prohibidas)

    if tablero[posF[0]][posF[1]] == "·":
        tablero[posF[0]][posF[1]] = "F"
    else:
          tablero[posF[0]][posF[1]] += "|F"

    if tablero[posP[0]][posP[1]] == "·":
        tablero[posP[0]][posP[1]] = "P"
    else:
          tablero[posP[0]][posP[1]] += "|P"

    if tablero[posD[0]][posD[1]] == "·":
        tablero[posD[0]][posD[1]] = "D"
    else:
          tablero[posD[0]][posD[1]] += "|D"


    posibles = []
    for i in range(n):
        for j in range(n):
            i0 = ((i, j) == pos_willard)
            hay_trampa = ("F" in tablero[i][j]) or ("P" in tablero[i][j]) or ("D" in tablero[i][j])

            if (not i0) and (not hay_trampa):
                posibles.append((i, j))

    posM = random.choice(posibles)
    posS = random.choice(posibles)
    posCK = random.choice(posibles)

    if tablero[posM[0]][posM[1]] == "·":
        tablero[posM[0]][posM[1]] = "M"
    else:
          tablero[posM[0]][posM[1]] += "|M"

    if tablero[posS[0]][posS[1]] == "·":
        tablero[posS[0]][posS[1]] = "S"
    else:
          tablero[posS[0]][posS[1]] += "|S"

    if tablero[posCK[0]][posCK[1]] == "·":
        tablero[posCK[0]][posCK[1]] = "CK"
    else:
          tablero[posCK[0]][posCK[1]] += "|CK"

    return tablero, pos_willard


def actualizar_marcas(estado):
    """
    Args: 
        · estado (dict): estado del agente en cada momento
    Actualiza la vista del agente si se ha encontrado la salida
    """
    i,j = estado["pos_willard"]
    celda = estado["tablero"][i][j]

    if "S" in celda:
        estado["salida"] = (i,j)
    
    return


# =========================================================
# CREENCIAS
# =========================================================

def prior(pos_willard, n=6):
    """
    Args: 
        · pos_willard (tuple(int)): posición inicial de willard
        · n (int): tamano del tablero 
    Return: 
        · matriz (np.ndarray): matriz de tamano n inicializada con las creencias previas
    Inicializa un tablero con unas crrencias previas uniformes en todas las celdas
    """
    N = n*n
    p = 1/(N-1)
    matriz = np.zeros((n,n), dtype=float)
    for i in range(n):
        for j in range(n):
            if (i,j) != pos_willard:
                matriz[i][j] = p
    return matriz


def heatmap_probabilidades(estado, n=6):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · n (int): tamaño del tablero
    Imprime una matriz de probabilidades con colores para distinguir mejor los distintos rangos de probabilidades
    """
    prob = estado["vista"]
    pos_willard = estado["pos_willard"]
    kurtz = estado["kurtz"]

    print("----------------------------------------------")

    for i in range(n):

        fila = []
        for j in range(n):

            if (i,j) == pos_willard:
                celda_real = estado["tablero"][i][j]
                marcas = ["W"]
                if "CK" in celda_real or estado["kurtz"]:
                    marcas.append("CK")
                if "S" in celda_real:
                    marcas.append("S")
                texto = ("|".join(marcas)).center(5)
                fila.append("\033[1;34m" + texto + "\033[0m")
            
            elif estado["salida"] is not None and (i,j) == estado["salida"]:
                texto = ("S").center(5)
                fila.append("\033[1;35m" + texto + "\033[0m")
            
            elif (i,j) in estado["visitadas"]:
                fila.append("  -  ")

            else:
                p = prob[i][j]
                texto = f"{p:.2f}".center(5)

                if p <= 0.2:
                    fila.append("\033[1;32m" + texto + "\033[0m")   # Verde
                elif p <= 0.4:
                    fila.append("\033[1;33m" + texto + "\033[0m")   # Amarillo
                elif p <= 0.6:
                    fila.append("\033[0;33m" + texto + "\033[0m")   # Naranja
                elif p <= 0.8:
                    fila.append("\033[1;31m" + texto + "\033[0m")   # Rojo
                else:
                    fila.append("\033[1;97;41m" + texto + "\033[0m")
            
        print( " | ".join(fila))
        print("----------------------------------------------")

    return


# =========================================================
# PRECEPTOS
# =========================================================

def obtener_perceptos(estado, n=6):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · n (int): tamaño del tablero
    Return:
        · perceptos (list(bool)): [eF, eP, eD, eM, eS, par_up, par_down, par_left, par_right, gri]
    Genera los perceptos observados desde la posición actual
    """
    tablero = estado["tablero"]
    i, j = estado["pos_willard"]
    celdas_adyacentes = adyacentes(i, j, n)
    celdas = celdas_adyacentes + [(i,j)]

    eF = False
    for coord in celdas:
        if "F" in tablero[coord[0]][coord[1]]:
            eF = True

    eP = False
    for coord in celdas:
        if "P" in tablero[coord[0]][coord[1]]:
            eP = True

    eD = False
    for coord in celdas:
        if "D" in tablero[coord[0]][coord[1]]:
            eD = True

    eM = False
    for coord in celdas:
        if "M" in tablero[coord[0]][coord[1]] and estado["soldado_vivo"]:
            eM = True

    eS = False
    for coord in celdas:
        if "S" in tablero[coord[0]][coord[1]]:
            eS = True
    if "S" in tablero[i][j]:
        eS = True
    
    par_up = (i==0)
    par_down = (i==n-1)
    par_left = (j==0)
    par_right = (j==n-1)

    gri = estado["grito"]
    
    perceptos = [eF, eP, eD, eM, eS, par_up, par_down, par_left, par_right, gri]

    return perceptos


def imprimir_perceptos(perceptos):
    """
    Args:
        · perceptos (list[bool]): lista de perceptos en el orden definido
    Imprime por pantalla los perceptos detectados
    """
    nombres = ["FUEGO", "PINCHOS", "DARODS", "SOLDADO", "RESPLANDOR", "PARED ARRIBA", "PARED ABAJO", "PARED IZQUIERDA", "PARED DERECHA", "GRITO"]
    for i in range(len(perceptos)):
        if perceptos[i]:
            print(f"\t · Se ha detectado {nombres[i]} en una celda adyacente")
    return

# =========================================================
# ACTUALIZACIONES
# =========================================================

def actualizar_probabilidades(prob, percepto, visitadas, i0, j0, n=6, eliminar_visitadas = True):
    """
    Args:
        · prob (np.ndarray): matriz nxn con la creencia previa (prior o posterior anterior)
        · percepto (bool): percepto observado
        · visitadas (list(tuple(int))): celdas visitadas por Willard
        · i0 (int): posición de willard en el eje x
        · j0 (int): posición de willard en el eje y
        · n (int): tamaño del tablero
        · eliminar_visitadas (bool): prob=0 cuando True
    Actualiza las probabilidades de riesgo de la matriz mediante Bayes, teniendo en cuenta la detección de perceptos
    """
    verosimilitud = np.zeros((n,n), dtype = float)
    celdas = adyacentes(i0, j0, n) + [(i0,j0)]

    for i in range(n):
        for j in range(n):

            if percepto:
                if (i,j) in celdas:
                    verosimilitud[i][j] = 1.0
                else:
                    verosimilitud[i][j] = 0.0
            else:
                if (i,j) in celdas:
                    verosimilitud[i][j] = 0.0
                else:
                    verosimilitud[i][j] = 1.0

    
    verosimilitud[i0][j0] = 0.0

    if eliminar_visitadas:
        for (x,y) in visitadas:
            verosimilitud[x][y] = 0.0
    
    prob = prob *verosimilitud
    # normalizar
    suma = np.sum(prob)
    if suma> 0:
        prob = prob/suma
    
    return prob


def actualizar_creencias(estado, perceptos, n=6):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · n (int): tamaño del tablero
    Actualiza las matrices de creencias con las nuevas probabilidades mediante Bayes
    """
    i,j = estado["pos_willard"]
    visitadas = estado["visitadas"]

    estado["creencia"]["F"] = actualizar_probabilidades(estado["creencia"]["F"], perceptos[0], visitadas, i, j, n)
    estado["creencia"]["P"] = actualizar_probabilidades(estado["creencia"]["P"], perceptos[1], visitadas, i, j, n)
    estado["creencia"]["D"] = actualizar_probabilidades(estado["creencia"]["D"], perceptos[2], visitadas, i, j, n)
    estado["creencia"]["M"] = actualizar_probabilidades(estado["creencia"]["M"], perceptos[3], visitadas, i, j, n)
    estado["creencia"]["S"] = actualizar_probabilidades(estado["creencia"]["S"], perceptos[4], visitadas, i, j, n, eliminar_visitadas=False)


# =========================================================
# CALCULOS RIESGOS
# =========================================================

def mostrar_creencias(estado, n=6):
    """
    Args:
        · estado (dict):  estado del agente en cada momento
        · n (int): tamano del tableros
    Calcula el riesgo total como suma de F + P + D + M y lo imprime con un mapa de calor
    """
    print("\nRiesgo de trampas y soldado total:")
    riesgo_total = estado["creencia"]["F"] + estado["creencia"]["P"] + estado["creencia"]["D"] + estado["creencia"]["M"]
    estado["vista"] = riesgo_total
    heatmap_probabilidades(estado, n)
    return

def riesgo_celda(estado, i, j):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · i (int): posicion en el eje x
        · j (int): posicion en el eje y
    Return:
        · float: riesgo total en la celda (i,j)
    Devuelve el riesgo de morir entrando en una celda como suma de la probabilidad de riesgo de
    trampa más la probabilidad de riesgo de soldado
    """
    riesgo_trampas = estado["creencia"]["F"] + estado["creencia"]["P"] + estado["creencia"]["D"]
    riesgo_soldado = estado["creencia"]["M"]
    return float(riesgo_trampas[i][j] + riesgo_soldado[i][j])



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

    i0, j0 = estado["pos_willard"] 
    i = i0 + movimientos[accion][0] 
    j = j0 + movimientos[accion][1]

    if i < 0 or i >= n or j < 0 or j >= n: 
        return estado
    
    estado["pos_willard"] = (i, j)

    if (i, j) not in estado["visitadas"]:
        estado["visitadas"].append((i, j))

    celda = estado["tablero"][i][j]

    if ("F" in celda) or ("P" in celda) or ("D" in celda):
        estado["vivo"] = False
        estado["fin"] = True
        estado["muerte_en"] = celda
        estado["causa_muerte"] = "trampa"
        return estado
    
    if "M" in celda and estado["soldado_vivo"]:
        estado["vivo"] = False
        estado["fin"] = True
        estado["muerte_en"] = "M"
        estado["causa_muerte"] = "soldado"
        return estado
    
    if "CK" in celda:
        estado["kurtz"] = True
    
    return estado


def arrojar_granada(estado, direccion, n=6):
    """
    Args: 
        · estado (dict): estado del juego en el momento
        · direccion (str): dirección en la que desea arrojar la granada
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
        print("Granada ya usada anteriormente")
        return estado
    
    i0, j0 = estado["pos_willard"]
    i = i0 + movimientos[direccion][0]
    j = j0 + movimientos[direccion][1]
    
    if i<0 or i>=n or j<0 or j>=n:
        return estado
    
    estado["granada_usada"] = True

    celda = estado["tablero"][i][j]

    if estado["soldado_vivo"] and ("M" in celda):
        estado["soldado_vivo"] = False
        estado["grito"] = True

        # Quitamos la M de la celda real (manteniendo el resto de cosas)
        elementos = celda.split("|")
        nuevas = []
        for x in elementos:
            if x != "M" and x != "":
                nuevas.append(x)
        if len(nuevas) == 0:
            estado["tablero"][i][j] = "·"
        else:
            estado["tablero"][i][j] = "|".join(nuevas)

        if "creencia" in estado and "M" in estado["creencia"]:
            estado["creencia"]["M"] = np.zeros((n, n), dtype=float)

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

    i, j = estado["pos_willard"]

    if "S" not in  estado["tablero"][i][j] :
        return estado

    if estado["kurtz"]:
        estado["victoria"] = True
        estado["fin"] = True

    return estado



# =========================================================
# MOVIMIENTOS RECOMENDADOS
# =========================================================

def movimientos_posibles(estado, n=6):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · n (int): tamaño del tablero
    Return:
        · ordenada (list(tuple(float, str, tuple(int)))): lista ordenada de movimientos (riesgo, dirección, celda destino)
    Calcula los movimientos posibles que no salen del tablero, el riesgo de cada celda y devuelve una lista con los movimientos 
    posibles ordenados de menor riesgo a mayor
    """
    i0, j0 = estado["pos_willard"]
    coordenadas = {"U": (i0-1,j0), "D": (i0+1,j0), "L": (i0,j0-1), "R": (i0,j0+1)}

    posibles = []

    for direccion, (x, y) in coordenadas.items():
        if 0<=x<n and 0<=y<n:
            riesgo = riesgo_celda(estado, x, y)
            posibles.append((riesgo, direccion, (x,y)))
    
    ordenada = []
    while len(posibles) > 0:
        minimo = posibles[0]
        for el in posibles:
            if el[0] < minimo[0]:
                minimo = el
        ordenada.append(minimo)
        posibles.remove(minimo)

    return ordenada


def movimientos_sin_riesgo(estado, umbral=0.2, n =6):
    """
    Args:
        · estado (dict): estado del agente en cada momento
        · umbral (float): riesgo máximo permitido para considerar un movimiento "seguro"
        · n (int): tamaño del tablero
    Return:
        · seguros (list(list)): lista (riesgo, direccion, celda) con riesgo menor o igual al umbral
        · posibles (list(tuple)): lista (riesgo, direccion, celda) ordenada de todos los movimientos
    Separa movimientos en "seguros" (por debajo del umbral) y "posibles" (todos),devolviendo ambos para imprimir y decidir.
    """
    posibles = movimientos_posibles(estado,n)

    seguros = []

    for riesgo, direccion, celda in posibles:
        if riesgo <= umbral:
            seguros.append([riesgo, direccion, celda])
    
    return seguros, posibles



# =========================================================
# INTERFAZ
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


def realizar_accion(estado, accion, seguros, n=6):
    """
    Args: 
        · estado (dict): estado actual del agente
        · accion (str/tuple(str)): acción a ejecutar
        · posibles (list(str)): movimientos posibles disponibles
    Returns:
        · dict: nuevo estado
    Ejecuta la acción deseada por el usuario y devuelve el nuevo estado del agente tras la ejecución
    """
    if accion == "EXIT":
        return salir(estado, n)
    
    if type(accion) == tuple and accion[0] == "G":
        return arrojar_granada(estado, accion[1], n)

    permitido = False

    for r, d, c in seguros:
        if d == accion:
            permitido = True
    
    if not permitido:
        print("Movimiento no permitido, por debajo del umbral")
        return estado
    
    return mover(estado, accion, n)



# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    n = 6
    umbral = 0.2

    tablero, pos_willard = generar_tablero(n)

    estado = {
        "tablero": tablero,
        "vista": None,
        "kurtz": False,
        "vivo": True,
        "pos_willard": pos_willard,
        "visitadas": [pos_willard],
        "grito": False,
        "soldado_vivo": True,
        "granada_usada": False, 
        "creencia": {
            "F": prior(pos_willard),
            "P": prior(pos_willard),
            "D": prior(pos_willard),
            "M": prior(pos_willard),
            "S": prior(pos_willard),
            "CK": prior(pos_willard)
        },
        "fin": False,
        "victoria": False,
        "causa_muerte": None,
        "muerte_en": None,
        "salida": None
    }


    while not estado["fin"]:

        perceptos = obtener_perceptos(estado, n)
        i, j = estado["pos_willard"]

        actualizar_creencias(estado, perceptos, n)

        print("Perceptos:")
        imprimir_perceptos(perceptos)

        mostrar_creencias(estado, n)

        seguros, posibles = movimientos_sin_riesgo(estado, umbral, n)

        print(f"\n· Movimientos seguros (riesgo <= {umbral})")
        for r,d,c in seguros:
            print("   ", d, "->", "riesgo =", float(r))

        print(f"· Movimientos posibles (ordenados por riesgo)")
        for r,d,c in posibles:
            print("   ", d, "->", "riesgo =", float(r))
        print("")

        accion = None
        while accion is None:
            accion = leer_accion()

        estado = realizar_accion(estado, accion, seguros, n)
        actualizar_marcas(estado)

        if not estado["vivo"]:
            print("\nHAS MUERTO -> Causa de muerte:", estado["causa_muerte"])
            estado["fin"] = True

        if estado["victoria"]:
            print("\nHAS GANADO")
            estado["fin"] = True

