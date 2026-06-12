import json
import storage


def obtener_tipo(valor):
    if valor is None:
        return "null"
    return type(valor).__name__


def agregar_error(errores, ruta, esperado, encontrado, descripcion): #agregar errores
    errores.append({
        "ruta": ruta,
        "tipo_esperado": esperado,
        "tipo_encontrado": encontrado,
        "descripcion": descripcion
    })


def validar_boleto(boleto, ruta, errores, min_val, max_val): #validar los boletos

    if not isinstance(boleto.get("id_boleto"), int):
        agregar_error(
            errores,
            f"{ruta}.id_boleto",
            "int",
            obtener_tipo(boleto.get("id_boleto")),
            "Debe ser entero"
        )

    numeros = boleto.get("numeros")

    if not isinstance(numeros, list):
        agregar_error(
            errores,
            f"{ruta}.numeros",
            "list",
            obtener_tipo(numeros),
            "Debe ser una lista"
        )
    else:

        if not all(isinstance(n, int) for n in numeros):
            agregar_error(
                errores,
                f"{ruta}.numeros",
                "lista de enteros",
                "tipos inválidos",
                "Todos los elementos deben ser enteros"
            )

        if len(numeros) != len(set(numeros)):
            agregar_error(
                errores,
                f"{ruta}.numeros",
                "sin repetidos",
                "duplicados",
                "Hay números repetidos"
            )

        for n in numeros:
            if isinstance(n, int):
                if n < min_val or n > max_val:
                    agregar_error(
                        errores,
                        f"{ruta}.numeros",
                        f"entre {min_val} y {max_val}",
                        str(n),
                        "Número fuera del rango"
                    )

    aciertos = boleto.get("aciertos")

    if not isinstance(aciertos, int):
        agregar_error(
            errores,
            f"{ruta}.aciertos",
            "int",
            obtener_tipo(aciertos),
            "Debe ser entero"
        )
    elif aciertos < 0:
        agregar_error(
            errores,
            f"{ruta}.aciertos",
            ">=0",
            str(aciertos),
            "No puede ser negativo"
        )

    premio = boleto.get("premio")

    if premio is not None and not isinstance(premio, str):
        agregar_error(
            errores,
            f"{ruta}.premio",
            "string o null",
            obtener_tipo(premio),
            "Tipo inválido"
        )


def auditar_schema():

    data = storage.load_data()

    errores = []

    loteria = data.get("loteria", {})

    fecha = loteria.get("fecha")

    if not isinstance(fecha, str) or not fecha.strip():
        agregar_error(
            errores,
            "loteria.fecha",
            "string no vacío",
            obtener_tipo(fecha),
            "Fecha inválida"
        )

    rango = loteria.get("rango_numeros", {})

    min_val = rango.get("min")
    max_val = rango.get("max")

    if not isinstance(min_val, int):
        agregar_error(
            errores,
            "loteria.rango_numeros.min",
            "int",
            obtener_tipo(min_val),
            "Debe ser entero"
        )

    if not isinstance(max_val, int):
        agregar_error(
            errores,
            "loteria.rango_numeros.max",
            "int",
            obtener_tipo(max_val),
            "Debe ser entero"
        )

    if isinstance(min_val, int) and isinstance(max_val, int):
        if min_val >= max_val:
            agregar_error(
                errores,
                "loteria.rango_numeros",
                "min < max",
                f"{min_val} >= {max_val}",
                "Rango inválido"
            )

    cantidad = loteria.get("cantidad_numeros")

    if not isinstance(cantidad, int) or cantidad <= 0:
        agregar_error(
            errores,
            "loteria.cantidad_numeros",
            "int > 0",
            obtener_tipo(cantidad),
            "Cantidad inválida"
        )

    ganadores = loteria.get("numeros_ganadores")

    if not isinstance(ganadores, list):
        agregar_error(
            errores,
            "loteria.numeros_ganadores",
            "list",
            obtener_tipo(ganadores),
            "Debe ser lista"
        )
    else:

        if not all(isinstance(n, int) for n in ganadores):
            agregar_error(
                errores,
                "loteria.numeros_ganadores",
                "lista de enteros",
                "tipos inválidos",
                "Elementos inválidos"
            )

        if len(ganadores) != len(set(ganadores)):
            agregar_error(
                errores,
                "loteria.numeros_ganadores",
                "sin repetidos",
                "duplicados",
                "Hay repetidos"
            )

        if isinstance(cantidad, int):
            if len(ganadores) != cantidad:
                agregar_error(
                    errores,
                    "loteria.numeros_ganadores",
                    f"{cantidad} números",
                    f"{len(ganadores)} números",
                    "Cantidad incorrecta"
                )

    boletos = data.get("boletos")

    if isinstance(boletos, list):
        for i, boleto in enumerate(boletos):
            validar_boleto(
                boleto,
                f"boletos[{i}]",
                errores,
                min_val,
                max_val
            )

    historial = data.get("historial_juegos")

    if isinstance(historial, list):

        for i, juego in enumerate(historial):

            if not isinstance(juego.get("fecha"), str):
                agregar_error(
                    errores,
                    f"historial_juegos[{i}].fecha",
                    "string",
                    obtener_tipo(juego.get("fecha")),
                    "Fecha inválida"
                )

            numeros = juego.get("numeros_ganadores")

            if not isinstance(numeros, list):
                agregar_error(
                    errores,
                    f"historial_juegos[{i}].numeros_ganadores",
                    "list",
                    obtener_tipo(numeros),
                    "Lista inválida"
                )

            boletos_hist = juego.get("boletos")

            if isinstance(boletos_hist, list):

                for j, boleto in enumerate(boletos_hist):

                    validar_boleto(
                        boleto,
                        f"historial_juegos[{i}].boletos[{j}]",
                        errores,
                        min_val,
                        max_val
                    )

    reporte = {
        "total_errores": len(errores),
        "errores": errores
    }

    with open(
        "reporte_auditoria_schema.json",
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            reporte,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print("\nAuditoría completada.")
    print("Errores encontrados:", len(errores))
    print("Reporte generado: reporte_auditoria_schema.json")