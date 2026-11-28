import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import despesa, entrada_json

RAIZ = Path(__file__).resolve().parents[1]


def _rodar(*args, cwd=None):
    # PYTHONIOENCODING=cp1252 simula o console do Windows (fix T-012).
    env = {**os.environ, "PYTHONPATH": str(RAIZ / "src"), "PYTHONIOENCODING": "cp1252"}
    return subprocess.run([sys.executable, "-m", "reembolso", *args],
                          capture_output=True, text=True, encoding="utf-8", env=env, cwd=cwd)


def test_cli_calcular_escreve_json_de_saida(tmp_path):
    ent, sai = tmp_path / "e.json", tmp_path / "s.json"
    ent.write_text(entrada_json(despesa(valor=72.5)), encoding="utf-8")
    p = _rodar("calcular", "--input", str(ent), "--output", str(sai))
    assert p.returncode == 0, p.stderr
    assert json.loads(sai.read_text(encoding="utf-8"))["itens"][0]["valor_reembolsavel"] == 60.0


def test_rn013_duas_execucoes_geram_arquivos_identicos(tmp_path):
    ent = tmp_path / "e.json"
    ent.write_text((RAIZ / "exemplos" / "despesas-exemplo.json").read_text(encoding="utf-8"), encoding="utf-8")
    for nome in ("a.json", "b.json"):
        assert _rodar("calcular", "--input", str(ent), "--output", str(tmp_path / nome)).returncode == 0
    assert (tmp_path / "a.json").read_bytes() == (tmp_path / "b.json").read_bytes()


def test_rn014_entrada_invalida_sai_com_2_sem_criar_saida(tmp_path):
    d = despesa(id="d-99")
    del d["valor"]
    ent, sai = tmp_path / "e.json", tmp_path / "s.json"
    ent.write_text(entrada_json(d), encoding="utf-8")
    p = _rodar("calcular", "--input", str(ent), "--output", str(sai))
    assert p.returncode == 2
    assert "d-99" in p.stderr and "valor" in p.stderr
    assert not sai.exists()


def test_rn014_arquivo_inexistente_sai_com_2(tmp_path):
    p = _rodar("calcular", "--input", str(tmp_path / "nao.json"), "--output", str(tmp_path / "s.json"))
    assert p.returncode == 2


def test_cli_sem_argumentos_obrigatorios_falha():
    assert _rodar("calcular").returncode != 0


# ------------------------------------------------------------ T-022 (spec 4.5, AMB-029, AMB-030)
ENVELOPE = RAIZ / "exemplos" / "envelope"


def test_cli_amb029_sem_parametros_usa_politica_v4_de_qualquer_pasta(tmp_path):
    sai = tmp_path / "s.json"
    p = _rodar("calcular", "--input", str(ENVELOPE / "despesas-envelope.json"),
               "--output", str(sai), cwd=tmp_path)
    assert p.returncode == 0, p.stderr
    s = json.loads(sai.read_text(encoding="utf-8"))
    assert (s["politica"], s["centro_custo_aplicado"]) == ("v4", "CC-COMERCIAL")


def test_cli_amb029_politica_indicada_substitui_a_padrao(tmp_path):
    bruto = json.loads((ENVELOPE / "politica-v4.json").read_text(encoding="utf-8"))
    bruto["versao"] = "v4-teste"
    bruto["padrao"]["alimentacao"]["limite"] = 10
    pol, ent, sai = tmp_path / "p.json", tmp_path / "e.json", tmp_path / "s.json"
    pol.write_text(json.dumps(bruto), encoding="utf-8")
    ent.write_text(entrada_json(despesa(valor=50)), encoding="utf-8")
    p = _rodar("calcular", "--input", str(ent), "--output", str(sai), "--politica", str(pol))
    assert p.returncode == 0, p.stderr
    s = json.loads(sai.read_text(encoding="utf-8"))
    assert s["politica"] == "v4-teste"
    assert s["itens"][0]["valor_reembolsavel"] == 10.0


def test_cli_amb029_cambio_indicado_substitui_o_padrao(tmp_path):
    cam, ent, sai = tmp_path / "c.json", tmp_path / "e.json", tmp_path / "s.json"
    cam.write_text(json.dumps({"moeda_base": "BRL", "taxas": {"2026-07-10": {"USD": 2}}}), encoding="utf-8")
    d = despesa(valor=10)
    d["moeda"] = "USD"
    ent.write_text(entrada_json(d), encoding="utf-8")
    assert _rodar("calcular", "--input", str(ent), "--output", str(sai), "--cambio", str(cam)).returncode == 0
    assert json.loads(sai.read_text(encoding="utf-8"))["itens"][0]["valor_solicitado"] == 20.0


@pytest.mark.parametrize("opcao", ["--politica", "--cambio"])
def test_cli_amb030_arquivo_auxiliar_inexistente_sai_com_2_sem_saida(tmp_path, opcao):
    ent, sai = tmp_path / "e.json", tmp_path / "s.json"
    ent.write_text(entrada_json(despesa()), encoding="utf-8")
    p = _rodar("calcular", "--input", str(ent), "--output", str(sai), opcao, str(tmp_path / "x.json"))
    assert p.returncode == 2
    assert "x.json" in p.stderr
    assert not sai.exists()


def test_cli_amb030_politica_malformada_sai_com_2(tmp_path):
    pol, ent, sai = tmp_path / "p.json", tmp_path / "e.json", tmp_path / "s.json"
    pol.write_text("{", encoding="utf-8")
    ent.write_text(entrada_json(despesa()), encoding="utf-8")
    p = _rodar("calcular", "--input", str(ent), "--output", str(sai), "--politica", str(pol))
    assert p.returncode == 2 and "política" in p.stderr and not sai.exists()
