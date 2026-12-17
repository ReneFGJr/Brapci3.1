# @Author: Rene Faustino Gabriel Junior <renefgj@gmail.com>
# @Data: 2023-12-24
# @Title: Modulo de Source

import database
import xmltodict
import datetime

from colorama import Fore

table = "brapci.source_source"

def getID(ID):
    qr = f"select * from {table} where id_jnl = {ID}"
    row = database.query(qr)
    if (row != []):
        row = row[0]
    return row

def update(jnl,status,token):
    update = datetime.datetime.now().strftime('%Y%m%d')
    now = datetime.datetime.now().strftime('%Y-%m-%d')

    if not token == '':
        database.update(f"UPDATE {table} SET jnl_oai_token = %s WHERE id_jnl = %s",
                        (token, jnl))
    else:
        qr = f"update {table} set "
        qr += f"jnl_oai_token = '', "
        qr += f"update_at = '{update}', "
        qr += f"jnl_oai_status = '{status}', "
        qr += f"jnl_oai_last_harvesting = '{now}' "
        qr += f" where id_jnl = {jnl}"
        database.update(qr)

def token(xml):
    xml = xml['content']
    doc = xmltodict.parse(xml)
    doc = doc['OAI-PMH']
    doc = doc['ListIdentifiers']

    token = doc.get('resumptionToken')
    if isinstance(token, dict):
        token = token.get('#text')
    return (token or '').strip()
