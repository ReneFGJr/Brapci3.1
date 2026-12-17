"""Registro dos identificadores coletados via OAI-PMH."""

from datetime import date
from pathlib import Path

from lib.database import conectar


def registers(ids, jnl, issue=0, progresso=None):
    with conectar() as db, db.cursor() as cursor:
        for atual, (identifier, item) in enumerate(ids.items(), 1):
            _inserir(cursor, identifier, jnl, item["setSpec"], item["date"],
                     item["deleted"], issue)
            if progresso:
                progresso(atual, len(ids))
        db.commit()
    return True


def register(id_reg, jnl, setSpec, stamp, deleted, issue=0):
    with conectar() as db, db.cursor() as cursor:
        if isinstance(setSpec, str):
            cursor.execute(
                "SELECT id_s FROM brapci_oaipmh.oai_setspec "
                "WHERE s_id_jnl = %s AND s_id = %s LIMIT 1", (jnl, setSpec)
            )
            row = cursor.fetchone()
            if not row:
                return False
            setSpec = row[0]
        _inserir(cursor, id_reg, jnl, setSpec, stamp, deleted, issue)
        db.commit()
    return True


def _inserir(cursor, identifier, jnl, spec, stamp, deleted, issue):
    cursor.execute(
        "SELECT id_oai FROM brapci_oaipmh.oai_listidentify "
        "WHERE oai_identifier = %s AND oai_setSpec = %s AND oai_id_jnl = %s LIMIT 1",
        (identifier, spec, jnl),
    )
    if cursor.fetchone():
        return
    cursor.execute(
        "INSERT INTO brapci_oaipmh.oai_listidentify "
        "(oai_update, oai_status, oai_id_jnl, oai_issue, oai_identifier, "
        "oai_datestamp, oai_setSpec, oai_deleted, oai_rdf) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 0)",
        (date.today().strftime("%Y%m%d"), 9 if deleted else 1, jnl, issue,
         identifier, stamp.replace("T", " ").rstrip("Z"), spec, int(deleted)),
    )


def _atualizar(sql, params):
    with conectar() as db, db.cursor() as cursor:
        cursor.execute("UPDATE brapci_oaipmh.oai_listidentify SET " + sql +
                       " WHERE id_oai = %s", params)
        db.commit()


def updateRDF(ID, rdf):
    _atualizar("oai_rdf = %s, oai_update = CURRENT_DATE", (rdf, ID))


def updateIssue(ID, issue):
    _atualizar("oai_issue = %s, oai_update = CURRENT_DATE", (issue, ID))


def updateRDFid(ID, IDC):
    _atualizar("oai_rdf = %s", (IDC, ID))


def updateStatus(ID, status):
    _atualizar("oai_status = %s, oai_update = CURRENT_DATE, oai_collect_again = 0",
               (status, ID))


def directory(id):
    codigo = str(int(id)).zfill(10)
    pasta = Path("../../public/_repository/oai") / codigo[:4] / codigo[4:8]
    pasta.mkdir(parents=True, exist_ok=True)
    return (pasta / codigo).as_posix()
