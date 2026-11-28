"""Núcleo de regras — sem I/O. A ordem dos passos segue a spec, seção 8."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from .cambio import Cambio
from .entrada import Despesa, Entrada
from .normalizacao import (arredondar, diarias_da_descricao, normalizar_categoria,
                           normalizar_fornecedor)
from .politica import Politica

ZERO = Decimal("0.00")

APROVADO, PARCIAL, RECUSADO = "aprovado", "parcial", "recusado"

NOMES = {"alimentacao": "alimentação", "transporte_urbano": "transporte urbano",
         "hospedagem": "hospedagem", "representacao": "representação"}


def brl(v: Decimal) -> str:
    return f"R$ {v:.2f}"


@dataclass
class Avaliacao:
    despesa: Despesa
    categoria: str
    valor_solicitado: Decimal
    valor_reembolsavel: Decimal = ZERO
    status: str | None = None          # None = ainda pendente no pipeline
    motivo: str | None = None
    justificativa: str | None = None
    limite_diario: Decimal | None = None
    em_viagem: bool = False
    duplicata_de: str | None = None
    observacoes: list[str] = field(default_factory=list)
    diarias: int = 1                   # RN-015; só relevante para hospedagem
    moeda: str = "BRL"                 # RN-017
    taxa_cambio: Decimal | None = None
    data_cotacao: object = None        # date | None
    sem_cotacao: bool = False          # RN-017 / AMB-025

    @property
    def pendente(self) -> bool:
        return self.status is None

    def recusar(self, motivo: str, justificativa: str) -> None:
        self.status, self.motivo, self.justificativa = RECUSADO, motivo, justificativa
        self.valor_reembolsavel = ZERO

    @property
    def valor_glosado(self) -> Decimal:
        if self.valor_solicitado <= ZERO:
            return ZERO
        return self.valor_solicitado - self.valor_reembolsavel


# ---------------------------------------------------------------- passo 1
def _em_reais(d: Despesa, cambio: Cambio) -> tuple[Decimal, Decimal, object, bool]:
    """RN-017: (valor exato em reais, taxa, data da cotação, sem_cotacao)."""
    if d.moeda == "BRL":
        return d.valor_informado, None, None, False
    cot = cambio.cotacao(d.moeda, d.data)
    if cot is None:                                  # AMB-025
        return ZERO, None, None, True
    return d.valor_informado * cot.taxa, cot.taxa, cot.data, False


def _normalizar(d: Despesa, politica: Politica, cambio: Cambio) -> Avaliacao:
    exato, taxa, data_cot, sem_cotacao = _em_reais(d, cambio)
    valor = arredondar(exato)                        # RN-001, AMB-026: arredonda uma vez, em reais
    categoria = normalizar_categoria(d.categoria_informada)  # RN-002
    a = Avaliacao(despesa=d, categoria=categoria, valor_solicitado=valor, moeda=d.moeda,
                  taxa_cambio=taxa, data_cotacao=data_cot, sem_cotacao=sem_cotacao)
    if not sem_cotacao and valor != exato:
        a.observacoes.append("VALOR_ARREDONDADO")
    if data_cot is not None and data_cot != d.data:  # AMB-024
        a.observacoes.append("COTACAO_DE_DATA_ANTERIOR")
    if categoria != d.categoria_informada:
        a.observacoes.append("CATEGORIA_NORMALIZADA")
    if categoria in politica.categorias_por_diaria:  # RN-015
        n = diarias_da_descricao(d.descricao)
        if n is not None and n > 1:
            a.diarias = n
            a.observacoes.append("DIARIAS_LIDAS_DA_DESCRICAO")
    return a


# ---------------------------------------------------------------- passo 3.1
def _valor_nao_positivo(fila: list[Avaliacao]) -> None:  # RN-003
    for a in fila:
        # sem cotação o valor em reais é 0; o sinal vem do valor informado (AMB-025)
        base = arredondar(a.despesa.valor_informado) if a.sem_cotacao else a.valor_solicitado
        if a.pendente and base <= ZERO:
            a.recusar("VALOR_NAO_POSITIVO",
                      f"Valor {brl(a.valor_solicitado)} não é positivo; estornos e valores "
                      f"zerados não são reembolsáveis e não abatem outras despesas.")


# ---------------------------------------------------------------- passo 3.2
def _moeda_sem_cotacao(fila: list[Avaliacao]) -> None:  # RN-017 / AMB-025
    for a in fila:
        if a.pendente and a.sem_cotacao:
            a.recusar("MOEDA_SEM_COTACAO",
                      f"Não há cotação de {a.moeda} no arquivo de câmbio em {a.despesa.data} "
                      f"nem antes dessa data; sem o valor em reais a despesa não pode ser avaliada.")


# ---------------------------------------------------------------- passo 3.3
def _categoria_fora(fila: list[Avaliacao], politica: Politica) -> None:  # RN-004
    aceitas = ", ".join(sorted(politica.categorias))
    for a in fila:
        if a.pendente and a.categoria not in politica.categorias:
            a.recusar("CATEGORIA_FORA_DA_POLITICA",
                      f"Categoria '{a.despesa.categoria_informada}' não consta da política "
                      f"{politica.versao} para o centro de custo "
                      f"{politica.centro_custo_aplicado} (aceitas: {aceitas}).")


# ---------------------------------------------------------------- passo 3.4
def _fora_do_periodo(fila: list[Avaliacao], entrada: Entrada) -> None:  # RN-005
    ini, fim = entrada.periodo.inicio, entrada.periodo.fim
    for a in fila:
        if a.pendente and not (ini <= a.despesa.data <= fim):
            a.recusar("FORA_DO_PERIODO",
                      f"Data {a.despesa.data} fora do período de competência "
                      f"{ini} a {fim} (inclusive).")


# ---------------------------------------------------------------- passo 3.5
def _duplicatas(fila: list[Avaliacao]) -> None:  # RN-006 / AMB-008
    originais: dict[tuple, Avaliacao] = {}
    for a in fila:
        if not a.pendente:  # só compara quem passou de 3.1–3.3
            continue
        chave = (a.despesa.data, a.categoria,                     # AMB-027: moeda entra
                 normalizar_fornecedor(a.despesa.fornecedor), a.moeda, a.valor_solicitado)
        original = originais.get(chave)
        if original is None:
            originais[chave] = a
            continue
        a.duplicata_de = original.despesa.id
        a.recusar("DUPLICATA",
                  f"Mesma data, categoria, fornecedor, moeda e valor ({brl(a.valor_solicitado)}) "
                  f"da despesa '{original.despesa.id}', que foi considerada a original.")


# ---------------------------------------------------------------- passo 4
def _marcar_dias_em_viagem(fila: list[Avaliacao], politica: Politica) -> None:  # RN-010
    # Hospedagens que passaram do passo 3; nota fiscal e limite 0 não importam
    # (AMB-007, AMB-021). Cada uma cobre a sua data e as noites seguintes (AMB-032).
    dias = {a.despesa.data + timedelta(days=k) for a in fila
            if a.pendente and a.categoria == politica.categoria_que_caracteriza_viagem
            for k in range(a.diarias)}
    for a in fila:
        a.em_viagem = a.despesa.data in dias


# ---------------------------------------------------------------- passo 5
def _nao_reembolsavel(fila: list[Avaliacao], politica: Politica) -> None:  # RN-018 / AMB-020
    for a in fila:
        if a.pendente and politica.limites_diarios[a.categoria] == ZERO:
            a.recusar("NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO",
                      f"A tabela do centro de custo {politica.centro_custo_aplicado} "
                      f"(política {politica.versao}) não reembolsa "
                      f"{NOMES.get(a.categoria, a.categoria)}: limite R$ 0.00.")


# ---------------------------------------------------------------- passo 6
def _nota_fiscal(fila: list[Avaliacao], politica: Politica) -> None:  # RN-007
    limiar = politica.limiar_nota_fiscal
    for a in fila:
        if a.pendente and a.valor_solicitado > limiar and not a.despesa.tem_nota_fiscal:
            a.recusar("NOTA_FISCAL_AUSENTE",
                      f"Valor {brl(a.valor_solicitado)} acima de {brl(limiar)} sem nota "
                      f"fiscal; nota é obrigatória e a despesa é recusada integralmente.")


# ---------------------------------------------------------------- passo 7


def _limite_do_dia(categoria: str, em_viagem: bool, politica: Politica,
                   diarias: int = 1) -> Decimal:
    base = politica.limites_diarios[categoria]
    if categoria in politica.categorias_por_diaria:  # RN-015
        return base * diarias
    if em_viagem and categoria in politica.categorias_ampliadas_em_viagem:  # RN-010
        return arredondar(base * politica.fator_viagem)
    return base


def _nota_viagem(a: Avaliacao, politica: Politica) -> str:
    if not a.em_viagem:
        return ""
    if a.categoria in politica.categorias_ampliadas_em_viagem:
        pct = (politica.fator_viagem - 1) * 100
        return f" (dia em viagem: limite ampliado em {pct:.0f}%)"
    return " (dia em viagem; hospedagem não tem limite ampliado)"


def _limite_diario(fila: list[Avaliacao], politica: Politica) -> None:  # RN-008, RN-009
    saldos: dict[tuple, Decimal] = {}
    # RN-015: diárias da data = maior quantidade entre as hospedagens que chegaram aqui
    diarias: dict[tuple, int] = {}
    for a in fila:
        if a.pendente:
            chave = (a.despesa.data, a.categoria)
            diarias[chave] = max(diarias.get(chave, 1), a.diarias)
    for a in fila:  # fila já está na ordem de processamento (AMB-003)
        if not a.pendente:
            continue  # recusadas antes não consomem saldo (AMB-014)
        chave = (a.despesa.data, a.categoria)
        n = diarias[chave] if a.categoria in politica.categorias_por_diaria else 1
        limite = _limite_do_dia(a.categoria, a.em_viagem, politica, n)
        por_diaria = (f" ({n} diárias × {brl(politica.limites_diarios[a.categoria])})"
                      if n > 1 else "")
        saldo = saldos.setdefault(chave, limite)
        pago = min(a.valor_solicitado, saldo)
        saldos[chave] = saldo - pago
        a.limite_diario = limite
        if a.categoria in politica.categorias_do_padrao:  # RN-016 / AMB-017
            a.observacoes.append("LIMITE_DO_PADRAO")
        a.valor_reembolsavel = pago
        contexto = (f"Limite diário de {NOMES.get(a.categoria, a.categoria)} {brl(limite)}{por_diaria} em {a.despesa.data}"
                    f"{_nota_viagem(a, politica)}; "
                    f"saldo disponível {brl(saldo)}")
        if pago == a.valor_solicitado:
            a.status, a.motivo = APROVADO, "DENTRO_DO_LIMITE"
            a.justificativa = f"{contexto}; reembolsado integralmente {brl(pago)}."
        elif pago > ZERO:
            a.status, a.motivo = PARCIAL, "LIMITE_DIARIO_PARCIAL"
            a.justificativa = (f"{contexto}; reembolsado {brl(pago)} de "
                               f"{brl(a.valor_solicitado)}.")
        else:
            a.status, a.motivo = RECUSADO, "LIMITE_DIARIO_ESGOTADO"
            a.justificativa = (f"{contexto}; limite do dia já consumido por despesas "
                               f"anteriores; nada a reembolsar de {brl(a.valor_solicitado)}.")


def _texto_valor(v: Decimal) -> str:
    return str(v) if v.as_tuple().exponent < -2 else f"{v:.2f}"


def _prefixar_conversao(avaliacoes: list[Avaliacao]) -> None:  # RN-017 / RN-012
    for a in avaliacoes:
        if a.taxa_cambio is not None:
            a.justificativa = (f"Convertido {_texto_valor(a.despesa.valor_informado)} {a.moeda} × "
                               f"{a.taxa_cambio} (cotação de {a.data_cotacao}) = "
                               f"{brl(a.valor_solicitado)}. {a.justificativa}")


def avaliar(entrada: Entrada, politica: Politica, cambio: Cambio | None = None) -> list[Avaliacao]:
    """Devolve uma Avaliacao por despesa, na ordem da entrada (RN-013)."""
    cambio = cambio or Cambio()
    avaliacoes = [_normalizar(d, politica, cambio) for d in entrada.despesas]
    # passo 2: ordem de processamento = data, depois posição na entrada
    fila = sorted(avaliacoes, key=lambda a: (a.despesa.data, a.despesa.posicao))

    _valor_nao_positivo(fila)
    _moeda_sem_cotacao(fila)
    _categoria_fora(fila, politica)
    _fora_do_periodo(fila, entrada)
    _duplicatas(fila)
    _marcar_dias_em_viagem(fila, politica)
    _nao_reembolsavel(fila, politica)
    _nota_fiscal(fila, politica)
    _limite_diario(fila, politica)
    _prefixar_conversao(avaliacoes)
    return avaliacoes
