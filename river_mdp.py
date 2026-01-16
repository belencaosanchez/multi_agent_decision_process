import random

"""
NOTA: Interpretación de las casillas con islas
He encontrado un poco de ambiguedad en el enunciado respecto a cómo trabajar con las islas (si
deben ser estados terminales o simples obstáculos).Finalmente, esta ha sido la interpretación
que he decicio implementar en mi código:
· Las islas se modelan como celdas obstáculo que nunca serán pisadas
· Si una acción o la corriente apunta a una isla, Willard permanece en su estado actual con probabilidad 1
· La única casilla terminal es la de salida (solo la marcada con "E", no toda la orilla derecha)
· De esta forma, las recompensas -100 nunca llegarán a ser alcanzadas
"""

# =========================================================
# ENTORNO DEL RÍO
# =========================================================

def fijar_semilla():
    """
    Return:
         · seed (int): semilla usada para el generador aleatorio
    Fija una semilla aleatoria en la simulación.
    """
    seed = random.randint(0,10000)
    random.seed(seed)
    return seed


def generar_rio_vacio(filas=7, columnas=6):
    """
    Args:
         · filas (int): número de filas del río
         · columnas (int): número de columnas del río
    Return:
         · rio (list(list)): matriz que representa el río vacío
    Genera el tablero base del río con orillas y casillas seguras
    """
    rio = []
    for i in range(filas):
        fila = []
        for j in range(columnas):
            if j==0 or j==(columnas-1):
                fila.append(" ")
            else:
                fila.append("R")
        rio.append(fila)
    return rio


def colocar_salida(rio):
    """
    Args:
        · filas (int): número de filas del rio
        · columnas (int): número de columnas del rio
    Return:
        · i (int): posicion en el eje x de la casilla salida
        · j (int): posicion en el eje y de la casilla salida
    Genera las coordenadas de la casilla salida en la orilla derecha del río en cada partida
    """
    filas = len(rio)
    columnas = len(rio[0])
    i = random.randint(0, filas-1)
    j = columnas-1
    rio[i][j] = "E"
    return (i,j)


def colocar_islas(rio, islas=2):
    """
    Args:
        · filas (int): número de filas del rio
        · columnas (int): número de columnas del rio
    Return:
        · pcupadas (list(tuple(int))): lista con las coordenadas de las casillas en las que se encuentran las islas
    Genera las coordenadas de las casillas islas en cada partida
    """
    filas = len(rio)
    columnas = len(rio[0])

    ocupadas = []

    for _ in range(islas):

        i = random.randint(1, filas-2)
        j = random.randint(1, columnas-2)

        while (i,j) in ocupadas:
            i = random.randint(1, filas-2)
            j = random.randint(1, columnas-2)

        rio[i][j] = "I"
        ocupadas.append((i,j))
    
    return ocupadas



def colocar_inicio(rio, pos_inicial=(0,0)):
    """
    Args:
        · rio (list(list)): tablero del río
        · pos_inicial (tuple(int)): posición inicial de Willar y Kurtz
    Return:
        · pos_inicial (tuple(int)): coordenadas de la posicion inicial de Willard y Kurtz
    Coloca al Capitán Willard y Kurtz en la posición inicial del rio
    """
    i, j = pos_inicial
    rio[i][j] = "CWCK"
    return pos_inicial


def generar_rio(filas=7, columnas=6, islas=2, pos_inicial=(0,0)):
    """
    Args:
        · filas (int): número de filas
        · columnas (int): número de columnas
        · islas (int): número de islas
        · pos_inicial (tuple(int)): posición inicial de Wilard y Kurtz
    Return:
        · rio (list(list)): tablero generado
        · inicio (tuple(int)): posición inicial
        · salida (tuple(int)): posición de salida
        · islas (list(tuple(int))): coordenadas de las islas
    Genera el entorno completo del rio
    """
    rio = generar_rio_vacio(filas, columnas)
    salida = colocar_salida(rio)
    islas = colocar_islas(rio, islas)
    inicio = colocar_inicio(rio, pos_inicial)
    return rio, inicio, salida, islas


def imprimir_rio(rio, estado):
    """
    Args:
        · rio (list(list)): tablero del rio
        · estado (tuple(int)): posicion actual del agente
    Imprime por terminal el tablero mostrando la posición actual de Willard y Kurtz
    """
    filas = len(rio)
    columnas = len(rio[0])

    for i in range(filas):
        linea = ""
        for j in range(columnas):
            if (i, j) == estado:
                celda= "CWCK"
            else:
                celda = rio[i][j]
                if celda == "CWCK":
                    celda = " "

            linea += "|" + celda.center(6)
        linea += "|"
        print(linea)
    print("")


# =========================================================
# ESTADOS, ACCIONES
# =========================================================

def obtener_estados(rio, islas):
    """
    Args:
        · rio (list(list)): tablero del rio
    Return:
        · estados (list(tuple(int))): lista de todos los estados posibles
    Devuelve todas las posiciones posibles de Willard y Kurtz en el rio
    """
    estados = []
    filas = len(rio)
    columnas = len(rio[0])

    for i in range(filas):
        for j in range(columnas):
            if (i,j) not in islas:
                estados.append((i,j))
    return estados

def obtener_acciones():
    """
    Return:
        · acciones (list(str)): lista de acciones posibles
    Define las acciones permitidas para Willard y Kurtz
    """
    acciones = ["up", "down", "left", "right", "stay"]
    return acciones


def mover(pos_actual, accion):
    """
    Args:
        · pos_actual (tuple(int)): posicion actual del agente
        · accion (str): accion a realizar
    Return:
        · nueva_pos (tuple(int)): nueva posicion calculada tras realizar la accion
    Calcula la posición resultante de realizar una accion determinada
    """
    i,j = pos_actual

    if accion == "up":
        return (i-1, j)
    if accion == "down":
        return (i+1, j)
    if accion == "left":
        return (i, j-1)
    if accion == "right":
        return (i, j+1)
    if accion == "stay":
        return (i, j)
    
    print("Acción no válida")
    return None


# =========================================================
# TRANSICIONES
# =========================================================

def anadir_probabilidad(dic, estado, prob):
    """
    Args:
        · dic (dict): diccionario de probabilidades de cada par de estado y accion
        · estado (tuple(int)): posicion a añadir probabilidades
        · prob (float): probabilidad asociada al estado
    Acumula la probabilidad para cada siguiente estado
    """
    if estado in dic:
        dic[estado] += prob
    else:
        dic[estado] = prob

def construir_corrientes(columnas=6):
    """
    Args:
        · columnas (int): número de columnas del rio
    Return:
        · corrientes (list(int)): fuerza de corriente por columna
    Genera en base al enunciado la fuerza de la corriente para cada columna del río
    """
    corrientes = [0 for _ in range(columnas)]
    for i in range(len(corrientes)):
        if i == 0 or i == (columnas-1):
            corrientes[i] = 0
        else:
            corrientes[i] = round(random.uniform(0.06, 0.94), 1)
    return corrientes 

def river_strength(j, corrientes):
    """
    Args:
        · j (int): indice de columna
        · corrientes (list): fuerzas de corriente
    Return:
        · strength (float): fuerza de la corriente
    Devuelve la fuerza de la corriente en una columna determinada
    """
    strength = corrientes[j]
    return strength


def transiciones(rio, islas, corrientes, estado, accion):
    """
    Args:
        · rio (list(list)): tablero del rio
        · islas (list(tuple(int))): posiciones de las islas
        · corrientes (list(int)): fuerzas de corriente
        · estado (tuple(int)): posicion actual de Willard y Kurtz
        · accion (str): acción realizada
    Return:
        · probabilidades (dict): probabilidades de todos los posibles siguientes estados
    Devuelve la probabilidad de cada posible estado siguiente al realizar la acción pedida,
    mediante la funcion de transicion del MDP
    """
    filas = len(rio)
    columnas = len(rio[0])
    i0,j0 = estado

    probabilidades = {}

    if accion == "stay":
        anadir_probabilidad(probabilidades, estado, 1.0)
        return probabilidades
    
    if accion == "down":
        i,j = mover(estado, "down")
        if (i<0) or (i>=filas) or (j<0) or (j>=columnas) or ((i, j) in islas):
            anadir_probabilidad(probabilidades, estado, 1.0)
        else:
            anadir_probabilidad(probabilidades, (i,j), 1.0)
        return probabilidades

    p_down = river_strength(j0, corrientes)
    p_direccion = 1.0 - p_down

    i,j = mover(estado, accion)
    if (i<0) or (i>=filas) or (j<0) or (j>=columnas) or ((i, j) in islas):
        anadir_probabilidad(probabilidades, estado, p_direccion)
    else:
        anadir_probabilidad(probabilidades, (i,j), p_direccion)

    i_down, j_down = mover(estado, "down")
    if (i_down<0) or (i_down>=filas) or (j_down<0) or (j_down>=columnas) or ((i_down, j_down) in islas):
        anadir_probabilidad(probabilidades, estado, p_down)
    else:
        anadir_probabilidad(probabilidades, (i_down, j_down), p_down)

    return probabilidades


# =========================================================
# RECOMPENSAS
# =========================================================


def recompensa(estado_siguiente, salida, islas):
    """
    Args:
        · estado_siguiente (tuple(oint)): estado alcanzado
        · salida (tuple(int)): estado objetivo
        · islas (list(tuple(int))): coordenadas de las islas (peligro)
    Return:
        · recompensa (int): valor de recompensa
    Asigna la recompensa en función de cada estado alcanzado (+100 si es la salida, -100 si es una isla, -1 en otro caso)
    """
    if estado_siguiente == salida:
        return 100
    if estado_siguiente in islas:
        return -100 # esto en realidad no es necesario, dado que nunca se va a dar el caso de pisar una celda peligrosa
    return -1


# =========================================================
# VALUE ITERATION
# =========================================================


def valor_esperado(rio, corrientes, terminal, islas, V, s, a, gamma=1):
    """
    Args:
        · rio (list(list)): tablero del rio
        · corrientes (list(int)): fuerzas de corriente
        · terminal (tuple(int)): estado terminal (salida)
        · islas (list(tuple(int))): coordenadas de las islas
        · V (dict): función de valor
        · s (tuple(int)): estado actual
        · a (str): accion
        · gamma (float): factor de descuento
    Return:
        · total (float): valor esperado
    Calcula el valor esperado tras ejecutar una acción en un estado
    """
    probabilidades = transiciones(rio, islas, corrientes, s, a)
    total = 0.0
    for el in probabilidades:
        prob = probabilidades[el]
        reward = recompensa(el, terminal, islas)
        total += prob*(reward + gamma*V[el])
    return total

def value_iteration(rio, corrientes, terminal, islas, gamma=1):
    """
    Args:
        · rio (list(list)): tablero del rio
        · corrientes (list(int)): fuerzas de corriente
        · terminal (tuple(int)): estado objetivo (salida)
        · islas (list(tuple(int))): coordenadas de las casillas con islas
        · gamma (float): factor de descuento
    Return:
        · V (dict): función de valor optima
    Aplica Value Iteration para resolver el problema
    """
    estados = obtener_estados(rio, islas)
    acciones = obtener_acciones()

    # Inicializo valores a 0
    V0 = {}
    for estado in estados:
        V0[estado] = 0.0

    variabilidad = float("inf") 

    while variabilidad >= 0.000001:

        V = {}
        # no sabemos si habra un bucle infinito porque la aproximacion converga en el infinito
        # guardaremos la diferencia en cada iteracion y cuando sea lo suficientemente pequeña, saldremos del bucle
        variabilidad = 0.0

        for estado in estados:
            if estado == terminal:
                nuevo_valor = 0.0
            else:
                mejor_valor = None
                for accion in acciones:
                    valor = valor_esperado(rio, corrientes, terminal, islas, V0, estado, accion, gamma)
                    if mejor_valor is None or valor>mejor_valor:
                        mejor_valor = valor
                nuevo_valor = mejor_valor
            V[estado] = nuevo_valor
            diferencia = abs(V[estado] - V0[estado])
            if diferencia > variabilidad:
                variabilidad = diferencia
        
        V0 = V
    
    return V0


def extraer_politica_optima(rio, corrientes, terminal, islas, V, gamma=1):
    """
    Args:
        · rio (list(list)): tablero del rio
        · corrientes (list): fuerzas de corriente
        · terminal (tuple(int)): estado objetivo
        · islas (list(tuple(int))): coordenadas de las islas
        · V (dict): función de valor
        · gamma (float): factor de descuento
    Return:
        · politica (dict): política óptima
    Extrae la política óptima a partir de la función de valor calculada previamente
    """
    estados = obtener_estados(rio, islas)
    acciones = obtener_acciones()

    politica = {}

    for estado in estados:
        if estado == terminal:
            politica[estado] = "stay"
        else:
            mejor_accion = None
            mejor_valor = None

            for accion in acciones:
                valor = valor_esperado(rio, corrientes, terminal, islas, V, estado, accion, gamma)
                if (mejor_valor is None) or (valor>mejor_valor):
                    mejor_valor = valor
                    mejor_accion = accion
            politica[estado] = mejor_accion
    
    return politica

def elegir_movimiento(politica, estado):
    """
    Args:
        · politica (dict): política optima
        · estado (tuple(int)): estado actual
    Return:
        · accion (str): accion seleccionada
    Selecciona la mejor accion posible segun la política optima
    """
    if estado in politica:
        return politica[estado]
    return "stay"


def elegir_sigueinte_estado(probabilidades):
    """
    Args:
        · probabilidades (dict): distribución de probabilidad de los distintos estados
    Return:
        · estado (tuple(int)): coordenadas del estado siguiente
    Selecciona de forma aleatoria el estado siguiente según las probabilidades de transicion
    Simula el comportamiento estocástico del entorno
    """
    k = random.random()
    suma = 0.0
    ult = None
    for estado in probabilidades:
        suma += probabilidades[estado]
        ult = estado
        if suma>=k:
            return estado
    return ult
        
        
# =========================================================
# SIMULAR PARTIDA
# =========================================================

def simulacion(rio, corrientes, terminal, islas, politica, inicio, max_pasos=50):
    """
    Args:
        · rio (list(list)): tablero del rio
        · corrientes (list(int)): fuerzas de corriente
        · terminal (tuple(int)): estado objetivo
        · islas (list(tuple(int))): coordenadas de las islas
        · politica (dict): política optima
        · inicio (tuple(int)): estado inicial
        · max_pasos (int): limite de pasos
    Return:
        · estado_final (tuple(int)): estado final alcanzado
    Simula una partida siguiendo la politica óptima calculada paso a paso
    """
    estado = inicio
    pasos = 0

    print(f"Paso {pasos}: inicio en {estado}")
    imprimir_rio(rio, estado)

    while ((estado!=terminal) and (pasos<max_pasos)):

        accion = elegir_movimiento(politica, estado)
        probabilidades = transiciones(rio, islas, corrientes, estado, accion)
        siguiente = elegir_sigueinte_estado(probabilidades)
        reward = recompensa(siguiente, terminal, islas)
        pasos+=1
    
        print(f"Paso {pasos}: Estado {estado} + Acción ({accion}) -> {siguiente} [{reward}]")
        imprimir_rio(rio, siguiente)
        estado = siguiente
    
    return estado, pasos


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    filas = 7
    columnas = 6
    nislas = 2
    pos_inicial = (0,0)
    gamma = 1
    max_pasos = 50

    seed = fijar_semilla()
    corrientes = construir_corrientes(columnas)
    rio, pos_inicial, terminal, islas = generar_rio(filas, columnas, nislas, pos_inicial)

    print("Corrientes:", corrientes)
    print("Inicio:", pos_inicial)
    print("Salida: ", terminal)
    print("Islas: ", islas)
    print("")

    V = value_iteration(rio, corrientes, terminal, islas, gamma)
    politica = extraer_politica_optima(rio, corrientes, terminal, islas, V, gamma)
    print("Política óptima que usará el agente:")
    print(politica, "\n")

    final, pasos = simulacion(rio, corrientes, terminal, islas, politica, pos_inicial, max_pasos)

    if final == terminal:
        print(f"Willard ha conseguido llegar a la otra orilla con Kurtz en {pasos} pasos")
    elif final in islas:
        print(f"Willard ha caído en la isla {final} con Kurtz")
    else:
        print(f"Willard y Kurtz han sobrepasado el límite de pasos en {final}")