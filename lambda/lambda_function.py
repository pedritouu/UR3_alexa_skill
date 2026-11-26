# -*- coding: utf-8 -*-

# This sample demonstrates handling intents from an Alexa skill using the Alexa Skills Kit SDK for Python.
# Please visit https://alexa.design/cookbook for additional examples on implementing slots, dialog management,
# session persistence, api calls, and more.
# This sample is built using the handler classes approach in skill builder.
import logging
import ask_sdk_core.utils as ask_utils
import random

from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler
from ask_sdk_core.dispatch_components import AbstractExceptionHandler
from ask_sdk_core.handler_input import HandlerInput

from ask_sdk_model import Response
from ask_sdk_model.slu.entityresolution import StatusCode

import get_movimientos_info as movimientos

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def obtener_instruccion(slot):
    if slot is None or slot.resolutions is None:
        return None
    for autoridad in slot.resolutions.resolutions_per_authority:
        if autoridad.status.code == StatusCode.ER_SUCCESS_MATCH:
            if len(autoridad.values) > 1:
                return None
            return autoridad.values[0].value.name
    return None

class LaunchRequestHandler(AbstractRequestHandler):
    """Handler for Skill Launch."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool

        return ask_utils.is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        speak_output = "Hola doc. Soy Manolo. Tu brazo medico personal. El resto del cuerpo no entraba en el presupuesto. ¿En que te puedo echar una mano hoy?"

        return (
            handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
        )

class RealizarMovimientoHandler(AbstractRequestHandler):
    """Handler de RealizarMovimiento: aquí es donde Manolo se mueve."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("RealizarMovimiento")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        slots = handler_input.request_envelope.request.intent.slots
        sesion = handler_input.attributes_manager.session_attributes

        instruccion = obtener_instruccion(slots.get("instruccion"))
        distancia = slots["distancia"].value if slots.get("distancia") else None

        # si solo nos dicen los cm, tiramos del movimiento que se quedó a medias
        if instruccion is None and distancia is not None:
            instruccion = sesion.get("pendiente")

        texto, esperando_distancia = movimientos.generar_respuesta(instruccion, distancia)

        if esperando_distancia:
            sesion["pendiente"] = instruccion
            reprompt = texto
        else:
            sesion.pop("pendiente", None)
            reprompt = "¿Algún movimiento más, doc?"

        return (
            handler_input.response_builder
                .speak(texto)
                .ask(reprompt)
                .response
        )

class HelpIntentHandler(AbstractRequestHandler):
    """Handler for Help Intent."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("AMAZON.HelpIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        speak_output = ("Ok, que no cunda el pánico, te explico"
            "Puedo abrir o cerrar la pinza, moverme a la izquierda o a la derecha, subir, bajar "
            "o volver a la posición inicial, específicando los centímetros. Por ejemplo: mueve el brazo cinco centímetros hacia la izquierda. "
            "Mi límite es de veinte centímetros por movimiento, que aquí hay una vida de por medio. "
            "¿En que te ayudo doc?"
        )
        reprompt = "¿Qué movimiento necesitas, doc?"

        return (
            handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
        )


class CancelOrStopIntentHandler(AbstractRequestHandler):
    """Single handler for Cancel and Stop Intent."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return (ask_utils.is_intent_name("AMAZON.CancelIntent")(handler_input) or
                ask_utils.is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        speak_output = "Me alegra que estés satisfecha con mi atención. No me extrañes mucho"

        return (
            handler_input.response_builder
                .speak(speak_output)
                .response
        )

class FallbackIntentHandler(AbstractRequestHandler):
    """Single handler for Fallback Intent."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("AMAZON.FallbackIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        logger.info("In FallbackIntentHandler")
        datos = movimientos.cargar_datos()
        speech = movimientos.elegir(datos['mensajes']['no_entendido'])
        reprompt = "¿Qué movimiento necesitas, doc?"

        return handler_input.response_builder.speak(speech).ask(reprompt).response

class SessionEndedRequestHandler(AbstractRequestHandler):
    """Handler for Session End."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_request_type("SessionEndedRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response

        # Any cleanup logic goes here.

        return handler_input.response_builder.response


class IntentReflectorHandler(AbstractRequestHandler):
    """The intent reflector is used for interaction model testing and debugging.
    It will simply repeat the intent the user said. You can create custom handlers
    for your intents by defining them above, then also adding them to the request
    handler chain below.
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_request_type("IntentRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        intent_name = ask_utils.get_intent_name(handler_input)
        speak_output = "You just triggered " + intent_name + "."

        return (
            handler_input.response_builder
                .speak(speak_output)
                # .ask("add a reprompt if you want to keep the session open for the user to respond")
                .response
        )


class CatchAllExceptionHandler(AbstractExceptionHandler):
    """Generic error handling to capture any syntax or routing errors. If you receive an error
    stating the request handler chain is not found, you have not implemented a handler for
    the intent being invoked or included it in the skill builder below.
    """
    def can_handle(self, handler_input, exception):
        # type: (HandlerInput, Exception) -> bool
        return True

    def handle(self, handler_input, exception):
        # type: (HandlerInput, Exception) -> Response
        logger.error(exception, exc_info=True)

        frases_error = [
            "Error <say-as interpret-as='digits'>404</say-as>: mano no encontrada. ¿Qué me habías pedido?",
            "Manolo punto exe ha dejado de funcionar. Reiniciando… <break time='700ms'/> Listo. ¿En qué estábamos?",
            "Uy, perdón, que me ha dado un cortocircuito. ¿Seguimos? ¿Qué me decías?"
        ]
        speak_output = random.choice(frases_error)

        return (
            handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
        )

# The SkillBuilder object acts as the entry point for your skill, routing all request and response
# payloads to the handlers above. Make sure any new handlers or interceptors you've
# defined are included below. The order matters - they're processed top to bottom.


sb = SkillBuilder()

sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(RealizarMovimientoHandler())
sb.add_request_handler(HelpIntentHandler())
sb.add_request_handler(CancelOrStopIntentHandler())
sb.add_request_handler(FallbackIntentHandler())
sb.add_request_handler(SessionEndedRequestHandler())
sb.add_request_handler(IntentReflectorHandler()) # make sure IntentReflectorHandler is last so it doesn't override your custom intent handlers

sb.add_exception_handler(CatchAllExceptionHandler())

lambda_handler = sb.lambda_handler()