'''
GET_MOVIMIENTOS_INFO
El cerebro de Manolo, lee movimientos.json y decide qué tiene que decir.
'''

'''
IMPORTS
'''

import json
import random

'''
CONSTANTES
'''

ARCHIVO = 'movimientos.json'

'''
FUNCIONES
'''

'''
Nombre: cargar_datos
Funcion: Abre movimientos.json y lo pasa a diccionario. Ahí está todo lo que Manolo sabe hacer y decir
Parametros: -
Retorno: Un diccionario con la seguridad, los mensajes y los movimientos
'''

def cargar_datos():
    with open(ARCHIVO, encoding='utf-8') as f:
        datos = json.load(f)
    return datos

'''
Nombre: buscar_movimiento
Funcion: Busca la ficha del movimiento que ha pedido la doctora. Compara en minúsculas para que las mayúsculas no la líen
Parametros: datos: lo que devuelve cargar_datos
            nombre: nombre oficial del movimiento (el del slot type)
Retorno: La ficha del movimiento, o None si no existe
'''

def buscar_movimiento(datos, nombre):
    if nombre is None:
        return None

    for movimiento in datos['movimientos']:
        if movimiento['nombre'].lower() == nombre.lower():
            return movimiento

    return None

'''
Nombre: elegir
Funcion: Coge una frase al azar de la lista, para que Manolo no suene a contestador automático
Parametros: lista: las frases posibles
Retorno: Una de las frases
'''

def elegir(lista):
    return random.choice(lista)

'''
Nombre: convertir_distancia
Funcion: Alexa nos pasa la distancia como texto ("5") y aquí la pasamos a número.
         Si llega algo raro (None o "?") devuelve None en vez de petar
Parametros: distancia: lo que ha entendido Alexa en el slot distancia
Retorno: La distancia como entero, o None si no es un número
'''

def convertir_distancia(distancia):
    try:
        return int(distancia)
    except (TypeError, ValueError):
        return None

'''
Nombre: generar_respuesta
Funcion: El triaje de Manolo. Va mirando qué ha pedido la doctora y decide qué contestar
Parametros: nombre: nombre oficial del movimiento
            distancia: los cm que ha dicho la doctora (puede ser None)
Retorno: Una tupla (texto, esperando_distancia).
         esperando_distancia es True si Manolo se ha quedado preguntando los cm
'''

def generar_respuesta(nombre, distancia):
    datos = cargar_datos()
    movimiento = buscar_movimiento(datos, nombre)

    # no existe ese movimiento
    if movimiento is None:
        return elegir(datos['mensajes']['no_entendido']), False

    # pinza o posición inicial, aquí no pintan nada los cm
    if not movimiento['necesita_distancia']:
        return elegir(movimiento['respuestas']), False

    # falta la distancia, se la preguntamos
    if distancia is None:
        return movimiento['pregunta_distancia'], True

    cm = convertir_distancia(distancia)
    minimo = datos['seguridad']['distancia_minima_cm']
    maximo = datos['seguridad']['distancia_maxima_cm']

    # número raro o por debajo del mínimo
    if cm is None or cm < minimo:
        return elegir(datos['mensajes']['distancia_invalida']), True

    # se pasa del límite de seguridad
    if cm > maximo:
        return elegir(datos['mensajes']['distancia_excesiva']).format(maximo=maximo), True

    # todo ok, a moverse
    return elegir(movimiento['respuestas']).format(distancia=cm), False
