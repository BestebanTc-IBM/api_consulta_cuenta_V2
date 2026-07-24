import json
import uuid
from datetime import datetime, timezone, timedelta
from flask import Flask, request, Response

app = Flask(__name__)

VET = timezone(timedelta(hours=-4))


def now_vet():
    return datetime.now(VET).strftime("%Y-%m-%d %H:%M:%S VET")


def json_response(data, status=200):
    return Response(
        json.dumps(data, ensure_ascii=False),
        status=status,
        mimetype="application/json"
    )


@app.post("/consultar-cuenta-principal")
def consultar_cuenta_principal():
    """
    Consulta la cuenta bancaria principal del cliente.

    Lee el body como JSON estándar. El éxito depende de que
    infoMsg.personId tenga valor. El campo type determina si
    la consulta es de cuenta principal (type="0") o no.
    """
    body = request.get_json(silent=True) or {}

    info_msg = body.get("infoMsg") or {}
    person_id = info_msg.get("personId", "").strip()
    tarj_or_user = info_msg.get("tarjOrUser", "")
    guid = info_msg.get("guId") or str(uuid.uuid4())
    query_type = str(body.get("type", "")).strip()

    processing_date = now_vet()

    # Validación: personId es requerido
    if not person_id:
        return json_response({
            "requestId": guid,
            "processingDate": processing_date,
            "code": 1,
            "message": "El campo infoMsg.personId es requerido para consultar la cuenta",
            "isPrimaryAccountQuery": False,
            "account": None
        })

    # type != "0": consulta procesada pero no es de cuenta principal
    if query_type != "0":
        return json_response({
            "requestId": guid,
            "processingDate": processing_date,
            "code": 0,
            "message": "Consulta procesada",
            "isPrimaryAccountQuery": False,
            "account": None
        })

    # type == "0": consulta de cuenta principal exitosa
    return json_response({
        "requestId": guid,
        "processingDate": processing_date,
        "code": 0,
        "message": "Consulta exitosa",
        "isPrimaryAccountQuery": True,
        "account": {
            "accountNumber": "1050136961136063536",
            "accountType": "CTCTE",
            "accountName": "CUENTA CORRIENTE B.M.",
            "bankCode": "BM001",
            "availableBalance": 999999999.00,
            "currency": "VES",
            "owner": {
                "personId": person_id,
                "username": tarj_or_user
            }
        }
    })
