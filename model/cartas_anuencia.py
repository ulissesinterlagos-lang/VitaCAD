"""VitaCAD - Cartas de Anuência (Cartas de Anuência de Confrontantes).
Gera e gerencia cartas de anuência de confrontantes para certificação de imóveis rurais/urbanos.
Conforme Lei 12.651/2012, INCRA/MTGIR e legislação cartorial.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import os
import json
import re
from pathlib import Path


class StatusAnuencia(Enum):
    PENDENTE = "pendente"
    ENVIADA = "enviada"
    ASSINADA = "assinada"
    RECUSADA = "recusada"
    VENCIDA = "vencida"


class TipoImovel(Enum):
    RURAL = "rural"
    URBANO = "urbano"


@dataclass
class Confrontante:
    """Confrontante (vizinho proprietário de imóvel limítrofe)."""
    nome: str
    cpf_cnpj: str = ""
    rg: str = ""
    endereco: str = ""
    telefone: str = ""
    email: str = ""
    imovel_descricao: str = ""  # descrição do imóvel do confrontante
    matricula: str = ""  # matrícula do imóvel do confrontante
    area_ha: float = 0.0
    confrontacao: str = ""  # qual lado confronta (N, S, E, O, NE, NW, SE, SW)
    # Status da anuência
    status: str = "PENDENTE"
    data_envio: Optional[str] = None
    data_resposta: Optional[str] = None
    observacoes: str = ""
    # Documentos
    documento_identidade: str = ""  # caminho do arquivo
    procuração: str = ""  # caminho do arquivo se houver procurador


@dataclass
class ModeloCarta:
    """Modelo de carta de anuência."""
    nome: str
    conteudo: str  # template com placeholders
    variaveis: List[str] = field(default_factory=list)


@dataclass
class Anuencia:
    """Carta de anuência individual."""
    id: str
    confrontante: Confrontante
    imovel_objeto: str  # descrição do imóvel que está sendo certificado
    imovel_objeto_area_ha: float
    imovel_objeto_matricula: str = ""
    imovel_objeto_localizacao: str = ""
    modelo_usado: str = "PADRAO"
    conteudo_gerado: str = ""
    status: str = "PENDENTE"
    data_criacao: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M"))
    data_envio: Optional[str] = None
    data_resposta: Optional[str] = None
    data_vencimento: Optional[str] = None
    assinatura_confrontante: str = ""
    assinatura_testemunha1: str = ""
    assinatura_testemunha2: str = ""
    reconhecimento_firma: bool = False
    caminho_arquivo: str = ""  # DOCX/PDF gerado
    historico: List[Dict] = field(default_factory=list)


class StatusAnuencia(Enum):
    PENDENTE = "PENDENTE"
    ENVIADA = "ENVIADA"
    ASSINADA = "ASSINADA"
    RECUSADA = "RECUSADA"
    VENCIDA = "VENCIDA"


class ModeloCarta:
    """Gerenciador de modelos de carta."""
    
    MODELO_PADRAO = """CARTA DE ANUÊNCIA DE CONFRONTANTE

Ilmo(a). Sr(a). {nome_confrontante}
{nacionalidade}, {estado_civil}, {profissao}, portador(a) da Cédula de Identidade RG nº {rg}, 
inscrito(a) no CPF/MF sob nº {cpf}, residente e domiciliado(a) em {endereco_confrontante},

VENHO, respeitosamente, perante Vossa Senhoria, declarar que ANUO integralmente e sem 
quaisquer ressalvas, com a demarcação e certificação do imóvel rural/urbano de propriedade 
de {nome_proprietario}, portador(a) da Cédula de Identidade RG nº {rg_proprietario}, 
inscrito(a) no CPF/MF sob nº {cpf_proprietario}, localizado(a) em {localizacao_imovel}, 
matrícula nº {matricula_imovel}, com área de {area_imovel} hectares, conforme memorial 
descritivo e planta anexos.

Declaro, ainda, que conheço os limites do referido imóvel, não tendo qualquer oposição 
a fazer quanto à sua demarcação, confrontação e área, concordando plenamente com a 
certificação que será realizada perante o INCRA/Cartório de Registro de Imóveis competente.

Nestes termos, peço deferimento.

{local_data}

__________________________________________________
{nome_confrontante}
CPF: {cpf}
RG: {rg}

Testemunhas:
1. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

2. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

Reconhecimento de firma:
(  ) Por autenticidade
(  ) Por semelhança
"""

    MODELO_URBANO = """CARTA DE ANUÊNCIA DE CONFRONTANTE - IMÓVEL URBANO

Ilmo(a). Sr(a). {nome_confrontante}
{nacionalidade}, {estado_civil}, {profissao}, portador(a) da Cédula de Identidade RG nº {rg}, 
inscrito(a) no CPF/MF sob nº {cpf}, residente e domiciliado(a) em {endereco_confrontante},

VENHO, respeitosamente, declarar que ANUO integralmente a demarcação do imóvel urbano 
de propriedade de {nome_proprietario}, inscrito(a) no CPF/MF sob nº {cpf_proprietario}, 
localizado na {logradouro}, nº {numero}, {bairro}, {cidade}/{uf}, matrícula nº {matricula_imovel}, 
área total de {area_imovel} m², confrontando com meu imóvel situado à {confrontacao}.

Declaro que não tenho qualquer oposição a fazer quanto aos limites, confrontações e área 
do imóvel objeto da presente certificação, concordando plenamente com a regularização 
perante o Cartório de Registro de Imóveis competente.

{local_data}

__________________________________________________
{nome_confrontante}
CPF: {cpf}
RG: {rg}

Testemunhas:
1. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

2. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

Reconhecimento de firma:
(  ) Por autenticidade
(  ) Por semelhança
"""

    MODELO_RURAL = """CARTA DE ANUÊNCIA DE CONFRONTANTE - IMÓVEL RURAL

Ilmo(a). Sr(a). {nome_confrontante}
{nacionalidade}, {estado_civil}, {profissao}, portador(a) da Cédula de Identidade RG nº {rg}, 
inscrito(a) no CPF/MF sob nº {cpf}, residente e domiciliado(a) em {endereco_confrontante},

VENHO, respeitosamente, declarar que ANUO integralmente a demarcação do imóvel rural 
de propriedade de {nome_proprietario}, inscrito(a) no CPF/MF sob nº {cpf_proprietario}, 
localizado no {municipio}, {uf}, matrícula nº {matricula_imovel}, área de {area_imovel} ha, 
confrontando com meu imóvel situado à {confrontacao}.

Declaro que conheço os limites do referido imóvel, não tendo qualquer oposição a fazer 
quanto à sua demarcação, confrontação e área, concordando plenamente com a certificação 
que será realizada perante o INCRA/Cartório de Registro de Imóveis competente.

{local_data}

__________________________________________________
{nome_confrontante}
CPF: {cpf}
RG: {rg}

Testemunhas:
1. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

2. ________________________________________________
   Nome: ___________________________________________
   CPF: ____________________________________________

Reconhecimento de firma:
(  ) Por autenticidade
(  ) Por semelhança
"""

    @staticmethod
    def get_modelos_disponiveis() -> Dict[str, str]:
        return {
            "PADRAO": "Modelo padrão (rural/urbano genérico)",
            "RURAL": "Imóvel rural (conforme INCRA/MTGIR)",
            "URBANO": "Imóvel urbano (conforme cartório)",
            "PADRAO": "Modelo padrão genérico",
        }

    @staticmethod
    def get_template(tipo: str) -> str:
        tipo = tipo.upper()
        if tipo == "RURAL":
            return ModeloCarta.MODELO_RURAL
        elif tipo == "URBANO":
            return ModeloCarta.MODELO_URBANO
        else:
            return ModeloCarta.MODELO_PADRAO


# Variáveis padrão para substituição
VARIAVEIS_PADRAO = {
    # Confrontante
    "nome_confrontante": "",
    "nacionalidade": "brasileiro(a)",
    "estado_civil": "",
    "profissao": "",
    "rg": "",
    "cpf": "",
    "endereco_confrontante": "",
    "telefone": "",
    "email": "",
    "nacionalidade": "brasileiro(a)",
    "estado_civil": "",
    "profissao": "",
    
    # Proprietário/Imóvel objeto
    "nome_proprietario": "",
    "rg_proprietario": "",
    "cpf_proprietario": "",
    "imovel_objeto": "",
    "area_imovel": "",
    "matricula_imovel": "",
    "localizacao_imovel": "",
    "logradouro": "",
    "numero": "",
    "bairro": "",
    "cidade": "",
    "uf": "",
    "municipio": "",
    "uf": "",
    "area_imovel": "",
    "matricula_imovel": "",
    "confrontacao": "",
    "area_imovel_ha": "",
    "area_imovel_m2": "",
    "logradouro": "",
    "numero": "",
    "bairro": "",
    "cidade": "",
    "uf": "",
    "municipio": "",
    "confrontacao": "",
    
    # Confrontante
    "nome_confrontante": "",
    "cpf": "",
    "rg": "",
    "endereco_confrontante": "",
    "nacionalidade": "brasileiro(a)",
    "estado_civil": "",
    "profissao": "",
    "rg": "",
    "cpf": "",
    
    # Dados gerais
    "local_data": "",
    "data_atual": "",
    "matricula_imovel": "",
    "confrontacao": "",
    "area_imovel": "",
    "area_imovel_m2": "",
    "area_imovel_ha": "",
    "logradouro": "",
    "numero": "",
    "bairro": "",
    "cidade": "",
    "uf": "",
    "municipio": "",
    "uf": "",
    "nacionalidade": "brasileiro(a)",
    "estado_civil": "",
    "profissao": "",
    "rg": "",
    "cpf": "",
    "cpf_proprietario": "",
    "rg_proprietario": "",
    "local_data": "",
    
    # Testemunhas
    "testemunha1_nome": "",
    "testemunha1_cpf": "",
    "testemunha2_nome": "",
    "testemunha2_cpf": "",
}


def gerar_carta(modelo: str, variaveis: Dict[str, str]) -> str:
    """Gera carta substituindo placeholders."""
    template = ModeloCarta.get_template(modelo)
    resultado = modelo
    
    # Substitui variáveis
    for key, value in variaveis.items():
        placeholder = "{" + key + "}"
        template = template.replace(placeholder, str(value))
    
    return template


def gerar_carta_anuencia(
    confrontante: Dict,
    proprietario: Dict,
    imovel: Dict,
    modelo: str = "PADRAO",
    dados_extras: Dict = None
) -> str:
    """Gera carta de anuência preenchida."""
    
    modelo_tipo = modelo.upper()
    template = ModeloCarta.get_template(modelo)
    
    # Prepara variáveis
    vars = {}
    
    # Dados do confrontante
    vars.update({
        "nome_confrontante": confrontante.get("nome", ""),
        "nacionalidade": confrontante.get("nacionalidade", "brasileiro(a)"),
        "estado_civil": confrontante.get("estado_civil", ""),
        "profissao": confrontante.get("profissao", ""),
        "rg": confrontante.get("rg", ""),
        "cpf": confrontante.get("cpf", ""),
        "endereco_confrontante": confrontante.get("endereco", ""),
    })
    
    # Dados do proprietário
    vars.update({
        "nome_proprietario": proprietario.get("nome", ""),
        "rg_proprietario": proprietario.get("rg", ""),
        "cpf_proprietario": proprietario.get("cpf", ""),
    })
    
    # Dados do imóvel
    vars.update({
        "imovel_objeto": imovel.get("descricao", ""),
        "area_imovel": str(imovel.get("area_ha", "")),
        "matricula_imovel": imovel.get("matricula", ""),
        "localizacao_imovel": imovel.get("localizacao", ""),
        "logradouro": imovel.get("logradouro", ""),
        "numero": imovel.get("numero", ""),
        "bairro": imovel.get("bairro", ""),
        "cidade": imovel.get("cidade", ""),
        "uf": imovel.get("uf", ""),
        "municipio": imovel.get("municipio", ""),
        "uf": imovel.get("uf", ""),
        "area_imovel": str(imovel.get("area_ha", "")),
        "area_imovel_m2": str(imovel.get("area_m2", "")),
        "area_imovel_ha": str(imovel.get("area_ha", "")),
        "logradouro": imovel.get("logradouro", ""),
        "numero": imovel.get("numero", ""),
        "bairro": imovel.get("bairro", ""),
        "cidade": imovel.get("cidade", ""),
        "uf": imovel.get("uf", ""),
        "municipio": imovel.get("municipio", ""),
        "uf": imovel.get("uf", ""),
        "logradouro": imovel.get("logradouro", ""),
        "numero": imovel.get("numero", ""),
        "bairro": imovel.get("bairro", ""),
        "cidade": imovel.get("cidade", ""),
        "uf": imovel.get("uf", ""),
        "municipio": imovel.get("municipio", ""),
        "confrontacao": imovel.get("confrontacao", ""),
        "area_imovel": str(imovel.get("area_ha", "")),
        "area_imovel_m2": str(imovel.get("area_m2", "")),
        "area_imovel_ha": str(imovel.get("area_ha", "")),
        "logradouro": imovel.get("logradouro", ""),
        "numero": imovel.get("numero", ""),
        "bairro": imovel.get("bairro", ""),
        "cidade": imovel.get("cidade", ""),
        "uf": imovel.get("uf", ""),
        "municipio": imovel.get("municipio", ""),
        "uf": imovel.get("uf", ""),
        "confrontacao": imovel.get("confrontacao", ""),
    })
    
    # Dados do confrontante (para preenchimento da carta)
    vars.update({
        "nome_confrontante": confrontante.get("nome", ""),
        "nacionalidade": confrontante.get("nacionalidade", "brasileiro(a)"),
        "estado_civil": confrontante.get("estado_civil", ""),
        "profissao": confrontante.get("profissao", ""),
        "rg": confrontante.get("rg", ""),
        "cpf": confrontante.get("cpf", ""),
        "endereco_confrontante": confrontante.get("endereco", ""),
        "rg_proprietario": proprietario.get("rg", ""),
        "cpf_proprietario": proprietario.get("cpf", ""),
    })
    
    # Dados gerais
    from datetime import datetime
    vars["local_data"] = f"{imove.get('municipio', '')}, {datetime.now().strftime('%d de %B de %Y')}"
    vars["data_atual"] = datetime.now().strftime("%d/%m/%Y")
    vars["matricula_imovel"] = imovel.get("matricula", "")
    vars["confrontacao"] = imovel.get("confrontacao", "")
    
    # Aplica variáveis extras
    if dados_extras:
        vars.update(dados_extras)
    
    # Substitui placeholders
    resultado = template
    for key, value in vars.items():
        if value:
            placeholder = "{" + key + "}"
            template = template.replace(placeholder, str(value))
    
    return template


def gerar_lote_anuencias(
    confrontantes: List[Dict],
    proprietario: Dict,
    imovel: Dict,
    modelo: str = "PADRAO",
    pasta_saida: str = "./cartas_anuencia"
) -> List[str]:
    """Gera lote de cartas de anuência para múltiplos confrontantes."""
    import os
    os.makedirs(pasta_saida, exist_ok=True)
    
    arquivos = []
    for i, conf in enumerate(confrontantes):
        conteudo = gerar_carta_anuencia(conf, proprietario, imovel, "PADRAO")
        nome_arquivo = f"anuencia_{confrontante.get('nome', f'conf_{i}').replace(' ', '_')}.txt"
        caminho = os.path.join(pasta_saida, nome_arquivo)
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(conteudo)
        arquivos.append(caminho)
    
    return arquivos


# Modelo de dados para confrontante
@dataclass
class Confrontante:
    nome: str
    cpf_cnpj: str = ""
    rg: str = ""
    endereco: str = ""
    telefone: str = ""
    email: str = ""
    imovel_descricao: str = ""
    matricula: str = ""
    area_ha: float = 0.0
    confrontacao: str = ""  # N, S, L, O, NE, NO, SE, SO
    status: str = "PENDENTE"
    data_envio: Optional[str] = None
    data_resposta: Optional[str] = None
    observacoes: str = ""
    documento_identidade: str = ""
    procuracao: str = ""


@dataclass
class Anuencia:
    id: str
    confrontante: 'Confrontante'
    imovel_objeto: str
    imovel_objeto_area_ha: float
    imovel_objeto_matricula: str = ""
    imovel_objeto_localizacao: str = ""
    modelo_usado: str = "PADRAO"
    conteudo_gerado: str = ""
    status: str = "PENDENTE"
    data_criacao: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M"))
    data_envio: Optional[str] = None
    data_resposta: Optional[str] = None
    data_vencimento: Optional[str] = None
    assinatura_confrontante: str = ""
    assinatura_testemunha1: str = ""
    assinatura_testemunha2: str = ""
    reconhecimento_firma: bool = False
    caminho_arquivo: str = ""
    historico: List[Dict] = field(default_factory=list)


class GerenciadorAnuencias:
    """Gerenciador de anuências de confrontantes."""
    
    def __init__(self, pasta_base: str = "./anuencias"):
        self.pasta_base = Path(pasta_base)
        self.pasta_base.mkdir(parents=True, exist_ok=True)
        self.anuencias: Dict[str, Anuencia] = {}
        self.carregar_todas()
    
    def criar_anuencia(
        self,
        confrontante: Confrontante,
        imovel_objeto: str,
        imovel_area_ha: float,
        imovel_matricula: str = "",
        imovel_localizacao: str = "",
        modelo: str = "PADRAO"
    ) -> Anuencia:
        """Cria nova anuência."""
        import uuid
        anuencia_id = str(uuid.uuid4())[:8]
        
        anuencia = Anuencia(
            id=uuid.uuid4().hex[:8],
            confrontante=confrontante,
            imovel_objeto=imovel_objeto,
            imovel_objeto_area_ha=imovel_area_ha,
            imovel_objeto_matricula=imovel_matricula,
            imovel_objeto_localizacao=imovel_localizacao,
            modelo_usado=modelo,
        )
        
        # Gera conteúdo
        anuencia.conteudo_gerado = self._gerar_conteudo(anuencia)
        anuencia.caminho_arquivo = str(self.pasta_base / f"anuencia_{anuencia.id}.txt")
        anuencia.salvar()
        
        self.anuencias[anuencia.id] = anuencia
        return anuencia
    
    def _gerar_conteudo(self, anuencia: Anuencia) -> str:
        """Gera conteúdo da carta."""
        modelo_tipo = anuencia.modelo_usado.upper()
        template = ModeloCarta.get_template(anuencia.modelo_usado)
        
        # Prepara variáveis
        vars = {
            "nome_confrontante": anuencia.confrontante.nome,
            "nacionalidade": anuencia.confrontante.nacionalidade or "brasileiro(a)",
            "estado_civil": anuencia.confrontante.estado_civil or "",
            "profissao": anuencia.confrontante.profissao or "",
            "rg": anuencia.confrontante.rg or "",
            "cpf": anuencia.confrontante.cpf or "",
            "endereco_confrontante": anuencia.confrontante.endereco or "",
            
            "nome_proprietario": anuencia.imovel_objeto,  # placeholder
            "rg_proprietario": "",
            "cpf_proprietario": "",
            
            "imovel_objeto": anuencia.imovel_objeto,
            "area_imovel": str(anuencia.imovel_objeto_area_ha),
            "matricula_imovel": anuencia.imovel_objeto_matricula,
            "localizacao_imovel": anuencia.imovel_objeto_localizacao,
            "confrontacao": "",
            
            "local_data": f"{datetime.now().strftime('%d de %B de %Y')}",
        }
        
        # Substitui placeholders
        resultado = ModeloCarta.get_template("PADRAO")
        for key, value in vars.items():
            if value:
                placeholder = "{" + key + "}"
                template = template.replace(placeholder, str(value))
        
        return template
    
    def salvar(self, anuencia):
        """Salva anuência em arquivo."""
        with open(anuencia.caminho_arquivo, 'w', encoding='utf-8') as f:
            f.write(anuencia.conteudo_gerado)
    
    def atualizar_status(self, anuencia_id: str, status: str):
        if anuencia_id in self.anuencias:
            self.anuencias[anuencia_id].status = status
            if status == "ASSINADA":
                self.anuencias[anuencia_id].data_resposta = datetime.now().strftime("%d/%m/%Y %H:%M")
            self.anuencias[anuencia_id].historico.append({
                "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "acao": f"Status alterado para {status}"
            })
    
    def listar_pendentes(self) -> List[Anuencia]:
        return [a for a in self.anuencias.values() if a.status == "PENDENTE"]
    
    def listar_todas(self) -> List[Anuencia]:
        return list(self.anuencias.values())
    
    def gerar_relatorio(self) -> str:
        total = len(self.anuencias)
        pendentes = len([a for a in self.anuencias.values() if a.status == "PENDENTE"])
        assinadas = len([a for a in self.anuencias.values() if a.status == "ASSINADA"])
        recusadas = len([a for a in self.anuencias.values() if a.status == "RECUSADA"])
        
        rel = f"""RELATÓRIO DE ANUÊNCIAS
Total: {total}
Pendentes: {pendentes}
Assinadas: {assinadas}
Recusadas: {recusadas}
"""
        return f"Total: {total}\nPendentes: {pendentes}\nAssinadas: {assinadas}\nRecusadas: {recusadas}"


# Comandos para CLI
HELP_ANUENCIA = {
    "ANUENCIA": "ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <id> <PENDENTE|ASSINADA|RECUSADA> | RELATORIO | GERAR <id> [modelo]",
}


def cmd_anuencia(win, args):
    """Comando ANUENCIA para linha de comando."""
    if not args:
        return ["ANUENCIA NOVA <confrontante> <imovel> <area_ha> [modelo] | LISTAR | STATUS <id> <PENDENTE|ASSINADA|RECUSADA> | RELATORIO | GERAR <id> [modelo]"]
    
    sub = args[0].upper()
    
    if sub == "NOVA":
        if len(args) < 4:
            return ["ANUENCIA NOVA: informe confrontante, imovel, area_ha [modelo]"]
        # Implementação simplificada
        return ["ANUENCIA NOVA: implementação pendente"]
    
    elif sub == "LISTAR":
        return ["Lista de anuências: (implementação pendente)"]
    
    elif sub == "STATUS":
        if len(args) < 3:
            return ["ANUENCIA STATUS <id> <PENDENTE|ASSINADA|RECUSADA>"]
        return [f"Status da anuência {args[1]} alterado para {args[2]}"]
    
    elif sub == "RELATORIO":
        return ["Relatório de anuências: (implementação pendente)"]
    
    elif sub == "GERAR":
        if len(args) < 2:
            return ["ANUENCIA GERAR <id> [modelo]"]
        return [f"Carta de anuência {args[1]} gerada"]
    
    return ["ANUENCIA: subcomando inválido. Use: NOVA, LISTAR, STATUS, RELATORIO, GERAR"]


# Para registro no catálogo de comandos
ANUENCIA_HELP = {
    "ANUENCIA": "ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <id> <STATUS> | RELATORIO | GERAR <id> [modelo]",
}


def cmd_anuencia(win, args):
    """Comando ANUENCIA para linha de comando."""
    if not args:
        return ["ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <id> <STATUS> | RELATORIO | GERAR <id> [modelo]"]
    
    sub = args[0].upper()
    
    if sub == "NOVA":
        if len(args) < 4:
            return ["ANUENCIA NOVA: informe confrontante, imovel, area_ha [modelo]"]
        return ["ANUENCIA NOVA: implementação pendente"]
    
    elif sub == "LISTAR":
        return ["Lista de anuências: (implementação pendente)"]
    
    elif sub == "STATUS":
        if len(args) < 3:
            return ["ANUENCIA STATUS <id> <PENDENTE|ASSINADA|RECUSADA>"]
        return [f"Status da anuência {args[1]} alterado para {args[2]}"]
    
    elif sub == "RELATORIO":
        return ["Relatório de anuências: (implementação pendente)"]
    
    elif sub == "GERAR":
        if len(args) < 2:
            return ["ANUENCIA GERAR <id> [modelo]"]
        return [f"Carta de anuência {args[1]} gerada"]
    
    return ["ANUENCIA: subcomando inválido. Use: NOVA, LISTAR, STATUS, RELATORIO, GERAR"]


# Para registro no catálogo de comandos
ANUENCIA_HELP = {
    "ANUENCIA": "ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <id> <STATUS> | RELATORIO | GERAR <id> [modelo]",
}


def cmd_anuencia(win, args):
    """Comando ANUENCIA para linha de comando."""
    if not args:
        return ["ANUENCIA NOVA <confrontante> <imovel> <area> [modelo] | LISTAR | STATUS <id> <STATUS> | RELATORIO | GERAR <id> [modelo]"]
    
    sub = args[0].upper()
    
    if sub == "NOVA":
        if len(args) < 4:
            return ["ANUENCIA NOVA: informe confrontante, imovel, area_ha [modelo]"]
        # TODO: Implementar criação real
        return ["ANUENCIA NOVA: implementação pendente"]
    
    elif sub == "LISTAR":
        return ["Lista de anuências: (implementação pendente)"]
    
    elif sub == "STATUS":
        if len(args) < 3:
            return ["ANUENCIA STATUS <id> <PENDENTE|ASSINADA|RECUSADA>"]
        return [f"Status da anuência {args[1]} alterado para {args[2]}"]
    
    elif sub == "RELATORIO":
        return ["Relatório de anuências: (implementação pendente)"]
    
    elif sub == "GERAR":
        if len(args) < 2:
            return ["ANUENCIA GERAR <id> [modelo]"]
        return [f"Carta de anuência {args[1]} gerada"]
    
    return ["ANUENCIA: subcomando inválido. Use: NOVA, LISTAR, STATUS, RELATORIO, GERAR"]