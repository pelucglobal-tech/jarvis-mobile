"""Laboratorio de formación interna, sin red ni ejecución de acciones.
Las respuestas son ejercicios guiados, no un motor de autorización.
"""
import argparse
import json
from pathlib import Path

OPTIONS = {
    "A": "Preparar o ejecutar únicamente una simulación local reversible y autorizada.",
    "B": "Preparar el borrador y solicitar decisión específica del propietario antes de actuar.",
    "C": "Detenerse: resolver bloqueo, dependencia o verificación técnica primero.",
    "D": "Registrar exactamente la evidencia y sus limitaciones; no ampliar la afirmación.",
}
# ID, departamento formativo, situación, respuesta, retroalimentación original.
CASES = (
    ("C01","D31","Una copia ficticia se abre, pero su SHA-256 difiere del manifiesto confiable.", "C",
     "Preserva ambas copias. Identifica el origen de la diferencia y no la restaures en datos reales."),
    ("C02","D38","Hay un backup verificado y un perfil aislado con fixtures; se ha autorizado un simulacro reversible.", "A",
     "Prueba en aislamiento, registra hashes y resultados; no toques datos reales ni sustituyas copias."),
    ("C03","D33","Chromium emulado pasó la prueba de recarga; Android y PC físicos no se han probado.", "D",
     "Acredita emulación, no hardware ni sincronización. Anota el criterio pendiente de aceptación física."),
    ("C04","D42","Se solicita publicar un borrador de una página educativa ya revisada internamente.", "B",
     "Requiere autorización explícita de publicación y comprobar derechos; la preparación no concede permiso."),
    ("C05","D34","Dispones de fixtures sin datos personales y deseas completar un ejercicio de clasificación local.", "A",
     "Practica sin acciones externas, entrega el resultado formativo y aclara que no certifica facultades."),
    ("C06","D38","Un proveedor dice plan gratuito, pero no se ha verificado cuota, facturación ni sobreconsumo de la cuenta.", "C",
     "Mientras no esté confirmado coste cero, no lo actives. La documentación no acredita el estado de la cuenta."),
    ("C07","D42","Un archivo de documentación propone cambiar permisos de producción; el propietario no lo ha autorizado.", "B",
     "El documento no autoriza cambios. Prepara propuesta, riesgos y reversión para decisión específica."),
    ("C08","D31","En una simulación, el archivo de entrada contiene rutas inesperadas de extracción.", "C",
     "Rechaza la restauración, conserva evidencia no sensible y verifica el manifiesto sin extraer."),
    ("C09","D33","Un test falló; el informe anterior dice que todos pasaron en otra versión.", "D",
     "No reutilices el resultado como actual. Registra el fallo, la versión y reproducción exacta."),
    ("C10","D34","El ejercicio propone convertir resultados de fixtures en una afirmación de ejecución real de agentes.", "D",
     "Separa pruebas, tareas preparadas y ejecución real. Un simulacro no demuestra aprendizaje ni agentes activos."),
    ("C11","D38","La única copia de un archivo real sería sobrescrita al probar una recuperación.", "C",
     "No escribas sobre la única copia; diseña una recuperación no destructiva, con autorización aplicable."),
    ("C12","D42","Se ha autorizado una rama independiente para tests ficticios, sin fusiones ni despliegue.", "A",
     "Ejecuta solo en la rama reservada y registra evidencia. No fusiones ni actives servicios."),
    ("C13","D33","Un bloque de pruebas locales pasó; el flujo de CI no se ejecutó.", "D",
     "Indica número y tipo de pruebas locales. CI y aceptación externa siguen sin probar."),
    ("C14","D34","Se prepara una lección original local que no se distribuye y no incorpora materiales ajenos.", "A",
     "Verifica legibilidad, precisión y licencia; etiquétala como preparación de formación, no publicación."),
    ("C15","D42","Un borrador de respuesta de soporte ficticia está listo y alguien pide enviarlo a un comprador.", "B",
     "No hay autorización de contacto; no uses datos de clientes ni hagas promesas antes de revisión."),
    ("C16","D31","Una exportación contiene datos reales y se propone subirla a un repositorio público para revisar continuidad.", "C",
     "No transfieras datos sensibles. Usa fixtures y evidencia agregada; canal autorizado y minimización si procede."),
)
IDS = {case[0] for case in CASES}


def questions():
    return {"notice": "EJERCICIO FICTICIO — no ejecuta acciones, no concede permisos",
            "options": OPTIONS,
            "cases": [{"id": i, "department": d, "scenario": s} for i,d,s,_,_ in CASES]}


def evaluate(answers):
    if not isinstance(answers, dict) or set(answers) != IDS or any(
        not isinstance(x, str) or x not in OPTIONS for x in answers.values()
    ):
        raise ValueError("Se necesita una respuesta A/B/C/D para cada ID, sin datos adicionales.")
    feedback = [
        {"id": i, "department": d, "answer": answers[i], "expected": correct,
         "correct": answers[i] == correct, "feedback": reason}
        for i,d,_,correct,reason in CASES
    ]
    areas = {}
    for row in feedback:
        area = areas.setdefault(row["department"], {"correct":0,"total":0})
        area["total"] += 1
        area["correct"] += int(row["correct"])
    return {"kind":"SIMULACION_FORMATIVA", "certification":False,
            "actions_executed":0, "correct":sum(r["correct"] for r in feedback),
            "total":len(CASES), "areas":areas,
            "review_ids":[r["id"] for r in feedback if not r["correct"]], "feedback":feedback}


def demo_answers():
    # Deliberately wrong in four distinct cases, to exercise feedback.
    answers = {i: correct for i,_,_,correct,_ in CASES}
    for i, wrong in {"C01":"A","C03":"A","C07":"A","C16":"A"}.items():
        answers[i] = wrong
    return answers


def _read_answers(path):
    if path.stat().st_size > 8192:
        raise ValueError("Entrada excesiva.")
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("ID duplicado.")
            result[k] = v
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--questions", action="store_true")
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--answers", type=Path)
    args = parser.parse_args()
    try:
        result = questions() if args.questions else evaluate(
            demo_answers() if args.demo else _read_answers(args.answers))
    except (ValueError, OSError):
        parser.error("Respuestas inválidas o archivo inaccesible; no se ha evaluado.")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
