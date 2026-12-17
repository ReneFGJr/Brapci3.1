"""Coleta de conjuntos e identificadores de uma revista."""

from . import mod_listidentify, mod_setSpec
from . import oaipmh_ListIdentifiers as oai


def getListIdentifiers(URL, JNL, token, ISSUE):
    xml = oai.getURL(URL, token)
    if xml["status"] != "200":
        return xml["status"]
    dados = oai.xml_setSpec(xml)
    if not dados["status"]:
        return "501"
    sets = {spec: mod_setSpec.register(spec, JNL, "") for spec in dados["setSpec"]}
    ids = oai.xml_identifies(xml, sets, JNL)
    mod_listidentify.registers(ids, JNL, ISSUE)
    return "200"


def getSetSpec(URL, JNL):
    xml = oai.getSetSpec((JNL, URL))
    if xml["status"] != "200":
        return xml["status"]
    return "200" if oai.xml_setSpecList(xml, JNL)["status"] else "501"
