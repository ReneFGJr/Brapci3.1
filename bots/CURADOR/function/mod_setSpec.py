"""Conjuntos OAI-PMH das revistas."""

from lib.database import conectar


def register(id, jnl, name):
    if not id:
        raise ValueError("setSpec não informado.")
    spec = id[:255]
    name = (name or "")[:255]
    with conectar() as db, db.cursor() as cursor:
        cursor.execute(
            "SELECT id_s, s_name FROM brapci_oaipmh.oai_setspec "
            "WHERE s_id = %s AND s_id_jnl = %s LIMIT 1", (spec, jnl)
        )
        row = cursor.fetchone()
        if row:
            if not row[1] and name:
                cursor.execute(
                    "UPDATE brapci_oaipmh.oai_setspec SET s_name = %s WHERE id_s = %s",
                    (name, row[0]),
                )
                db.commit()
            return row[0]
        cursor.execute(
            "INSERT INTO brapci_oaipmh.oai_setspec (s_id, s_id_jnl, s_name, s_ignore) "
            "VALUES (%s, %s, %s, 0)", (spec, jnl, name)
        )
        codigo = cursor.lastrowid
        db.commit()
        return codigo


def getSetSpec(JNL):
    with conectar() as db, db.cursor() as cursor:
        cursor.execute(
            "SELECT s_id_jnl, s_section, s_id, s_name FROM brapci_oaipmh.oai_setspec "
            "WHERE s_id_jnl = %s", (JNL,)
        )
        return cursor.fetchall()


def process(sets, regs):
    if not sets["status"]:
        return {}
    jnl, _, _, name, *_ = regs[0]
    return {spec: register(spec, jnl, name) for spec in sets["setSpec"]}
