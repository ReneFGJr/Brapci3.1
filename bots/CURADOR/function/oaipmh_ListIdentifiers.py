"""Requisições e leitura de páginas OAI-PMH."""

from xml.parsers.expat import ExpatError

import requests
import xmltodict

from . import mod_setSpec


def _get(url, **params):
    try:
        response = requests.get(url, params=params, timeout=90)
    except requests.RequestException:
        return {"status": "501", "content": ""}
    return {"status": str(response.status_code), "content": response.content}


def getSetSpec(jnl):
    return _get(jnl[1], verb="ListSets")


def get(jnl):
    return getURL(jnl[1], jnl[4])


def getURL(url, token=""):
    if token:
        return _get(url, verb="ListIdentifiers", resumptionToken=token)
    return _get(url, verb="ListIdentifiers", metadataPrefix="oai_dc")


def _primeiro(valor):
    return valor[0] if isinstance(valor, list) else valor


def xml_setSpecList(xml, jnl):
    try:
        doc = xmltodict.parse(xml["content"], force_list=("set",))
        sets = {_primeiro(item["setSpec"]): _primeiro(item["setName"])
                for item in doc["OAI-PMH"]["ListSets"]["set"]}
    except (ExpatError, KeyError, TypeError, IndexError):
        return {"status": False, "setSpec": {}}
    for spec, name in sets.items():
        mod_setSpec.register(spec, jnl, name)
    return {"status": True, "setSpec": sets}


def _headers(xml):
    doc = xmltodict.parse(xml["content"], force_list=("header",))
    return doc["OAI-PMH"]["ListIdentifiers"]["header"]


def xml_setSpec(xml):
    sets = {}
    try:
        for header in _headers(xml):
            spec = _primeiro(header["setSpec"])
            if not spec or not header["identifier"] or not header["datestamp"]:
                return {"status": False, "setSpec": {}}
            sets[spec] = 0
    except (ExpatError, KeyError, TypeError, IndexError):
        return {"status": False, "setSpec": {}}
    return {"status": True, "setSpec": sets}


def xml_identifies(xml, setSpec, jnl):
    return {
        header["identifier"]: {
            "setSpec": setSpec[_primeiro(header["setSpec"])],
            "date": header["datestamp"],
            "deleted": int(header.get("@status") == "deleted"),
        }
        for header in _headers(xml)
    }
