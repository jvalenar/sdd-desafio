import json
import os
import subprocess
import sys
from pathlib import Path

from conftest import despesa, entrada_json

RAIZ = Path(__file__).resolve().parents[1]


def _rodar(*args):
    # PYTHONIOENCODING=cp1252 simula o console do Windows (fix T-012).
    env = {**os.environ, "PYTHONPATH": str(RAIZ / "src"), "PYTHONIOENCODING": "cp1252"}
    return subprocess.run([sys.executable, "-m", "reembolso", *args],
                          capture_output=True, text=True, encoding="utf-8", env=env)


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
