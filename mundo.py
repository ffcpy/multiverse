import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agentes import Agente



@dataclass
class Desbloqueio:
    nome: str
    area: str
    requisito: float
    descricao: str
    ativo: bool = False


DESBLOQUEIOS: list[Desbloqueio] = [
    Desbloqueio("Cura de Doencas comuns", "medicina", 50, "Doencas simples sao curadas mais facil"),
    Desbloqueio("Cura Avancada", "Medicina", 100, "A sociedade domina o tratamento de doencas"),
    Desbloqueio("Imortalidade", "medicina", 150, "A exp. de vida aumenta drasticamente."),
    
    Desbloqueio("Energia Limpa", "energia", 50,  "Fontes renováveis impulsionam a economia."),
    Desbloqueio("Fusão Nuclear", "energia", 100,  "Energia quase ilimitada transforma a civilização."),

    Desbloqueio("Agricultura Eficiente", "agricultura", 50,  "Produção de alimentos dobra — fome recua."),
    Desbloqueio("Engenharia Genética", "agricultura", 100, "Culturas resistentes garantem segurança alimentar."),


    Desbloqueio("Alfabetização Universal", "educacao", 50,  "Toda a população passa a ter acesso à educação básica."),
    Desbloqueio("Era do Conhecimento",  "educacao", 100,  "Avanços científicos se aceleram."),

    
    Desbloqueio("Arsenal Avançado", "armamentos",  50,  "Armas modernas mudam o equilíbrio de poder."),
    Desbloqueio("Armas de Destruição", "armamentos", 100,  "A civilização possui capacidade de destruição em massa."),

    Desbloqueio("Mercado Global", "economia", 50,  "Comércio internacional floresce."),
    Desbloqueio("Era da Abundância", "economia", 100,  "Riqueza se espalha pela civilização."),

]


@dataclass
class Evento:
    nome: str
    descricao: str
    probabilidade: float          
    efeitos_mundo: dict       
    # Como cada tipo de agente reage (modificadores de recursos)
    reacao_altruista: dict = field(default_factory=dict)
    reacao_ganancioso: dict = field(default_factory=dict)
    reacao_inteligente: dict = field(default_factory=dict)
    reacao_agressivo: dict = field(default_factory=dict)
    marcador: str = ""
 
 
EVENTOS_POSSIVEIS: list[Evento] = [
    Evento(
        nome="Pandemia",
        descricao="Uma doença mortal se alastra pela civilização.",
        probabilidade=2,
        efeitos_mundo={"medicina": -10, "economia": -8, "agricultura": -3},
        reacao_altruista={"reputacao": 12, "dinheiro": -15},
        reacao_ganancioso={"dinheiro": 20, "reputacao": -10},
        reacao_inteligente={"reputacao": 8, "influencia": 5},
        reacao_agressivo={"poder": -5},
        marcador="pandemia",
    ),
    Evento(
        nome="Seca Severa",
        descricao="Uma seca prolongada destrói colheitas e eleva preços.",
        probabilidade=2,
        efeitos_mundo={"agricultura": -12, "economia": -5},
        reacao_altruista={"reputacao": 8, "dinheiro": -10},
        reacao_ganancioso={"dinheiro": 15, "reputacao": -8},
        reacao_inteligente={"influencia": 4},
        reacao_agressivo={},
        marcador="seca",
    ),
    Evento(
        nome="Crise Econômica",
        descricao="O mercado entra em colapso — dinheiro perde valor.",
        probabilidade=3,
        efeitos_mundo={"economia": -15},
        reacao_altruista={"reputacao": 5},
        reacao_ganancioso={"dinheiro": -20},
        reacao_inteligente={"dinheiro": 10},
        reacao_agressivo={"poder": 5},
        marcador="crise econômica",
    ),
    Evento(
        nome="Desastre Natural",
        descricao="Terremotos e inundações devastam regiões inteiras.",
        probabilidade=4,
        efeitos_mundo={"agricultura": -8, "economia": -6, "medicina": -4},
        reacao_altruista={"reputacao": 15, "dinheiro": -20},
        reacao_ganancioso={"dinheiro": 10},
        reacao_inteligente={"influencia": 3},
        reacao_agressivo={"poder": 3},
        marcador="desastre natural",
    ),
    Evento(
        nome="Guerra Regional",
        descricao="Conflitos armados eclodem em regiões vizinhas.",
        probabilidade=2,
        efeitos_mundo={"economia": -10, "armamentos": 8},
        reacao_altruista={"reputacao": 6, "dinheiro": -10},
        reacao_ganancioso={"dinheiro": 15, "poder": 5},
        reacao_inteligente={"influencia": 5},
        reacao_agressivo={"poder": 12, "reputacao": -5},
        marcador="guerra regional",
    ),
    Evento(
        nome="Descoberta Científica",
        descricao="Um avanço inesperado acelera o desenvolvimento tecnológico.",
        probabilidade=2,
        efeitos_mundo={"medicina": 8, "energia": 6, "educacao": 5},
        reacao_altruista={"reputacao": 5},
        reacao_ganancioso={"dinheiro": 10},
        reacao_inteligente={"influencia": 10, "reputacao": 8},
        reacao_agressivo={},
        marcador="descoberta científica",
    ),
    Evento(
        nome="Colapso Financeiro",
        descricao="O sistema financeiro global implode.",
        probabilidade=2,
        efeitos_mundo={"economia": -25},
        reacao_altruista={"reputacao": 4},
        reacao_ganancioso={"dinheiro": -30, "reputacao": -10},
        reacao_inteligente={"dinheiro": 15},
        reacao_agressivo={"poder": 8},
        marcador="colapso financeiro",
    ),
    Evento(
        nome="Boom Econômico",
        descricao="A economia aquece — riqueza flui por toda a civilização.",
        probabilidade=2,
        efeitos_mundo={"economia": 20},
        reacao_altruista={"reputacao": 3, "dinheiro": 10},
        reacao_ganancioso={"dinheiro": 25},
        reacao_inteligente={"dinheiro": 15, "influencia": 5},
        reacao_agressivo={"dinheiro": 8},
        marcador="boom econômico",
    ),
    Evento(
        nome="Revolução Tecnológica",
        descricao="Inovações radicais transformam a sociedade.",
        probabilidade=2,
        efeitos_mundo={"energia": 12, "educacao": 8, "economia": 10},
        reacao_altruista={"reputacao": 6},
        reacao_ganancioso={"dinheiro": 18},
        reacao_inteligente={"influencia": 12, "reputacao": 10},
        reacao_agressivo={"poder": 5},
        marcador="revolução tecnológica",
    ),
    Evento(
        nome="Epidemia de Corrupção",
        descricao="Escândalos abalana confiança nas instituições.",
        probabilidade=3,
        efeitos_mundo={"economia": -8, "educacao": -3},
        reacao_altruista={"reputacao": 8},
        reacao_ganancioso={"dinheiro": 12, "reputacao": -15},
        reacao_inteligente={"influencia": 6},
        reacao_agressivo={"poder": 6},
        marcador="corrupção",
    ),
]


class Mundo:
    """Estado global da civilização."""
 
    def __init__(self):
        
        self.medicina:    float = 0.0
        self.energia:     float = 0.0
        self.agricultura: float = 0.0
        self.educacao:    float = 0.0
        self.economia:    float = 0.0
        self.armamentos:  float = 0.0
 
    
        self.desbloqueios_ativos: list[Desbloqueio] = []
 
        # Histórico de eventos
        self.historico_eventos: list[tuple[int, Evento]] = []
 
        
        self.log_desbloqueios: list[tuple[int, str]] = []
 
   
    def ajustar(self, **kwargs):
        """Aplica deltas nos indicadores. Não deixa cair abaixo de 0."""
        for attr, delta in kwargs.items():
            if hasattr(self, attr):
                atual = getattr(self, attr)
                setattr(self, attr, max(0.0, atual + delta))
 
    def indicador(self, nome: str) -> float:
        return getattr(self, nome, 0.0)
 
   
    def verificar_desbloqueios(self, dia: int) -> list[str]:
        novos = []
        for d in DESBLOQUEIOS:
            if d.ativo:
                continue
            nivel = self.indicador(d.area)
            if nivel >= d.requisito:
                d.ativo = True
                self.desbloqueios_ativos.append(d)
                msg = f"[DESBLOQUEIO] {d.nome}: {d.descricao}"
                self.log_desbloqueios.append((dia, msg))
                novos.append(msg)
        return novos
 
    def sortear_evento(self) -> "Evento | None":
        """Sorteia um evento com base nas probabilidades diárias."""
        for evento in random.sample(EVENTOS_POSSIVEIS, len(EVENTOS_POSSIVEIS)):
            if random.uniform(0, 100) < evento.probabilidade:
                return evento
        return None
 
    def aplicar_evento(self, evento: Evento, agentes: list["Agente"], dia: int) -> list[str]:
        """
        Aplica os efeitos do evento no mundo e faz os agentes reagirem
        de acordo com seus atributos de personalidade.
        Retorna lista de linhas de log.
        """
        logs = [f"\n  *** EVENTO GLOBAL (Dia {dia}): {evento.nome} ***",
                f"  {evento.descricao}"]
 
     
        self.ajustar(**evento.efeitos_mundo)
        self.historico_eventos.append((dia, evento))
 
       
        for ag in agentes:
            if not ag.vivo:
                continue
 
            reacao_desc = []
 
            
            if ag.traço("altruismo") >= 50 and evento.reacao_altruista:
                ag.ajustar_recursos(**evento.reacao_altruista)
                reacao_desc.append("agiu de forma altruísta")
 
            # Ganancioso reage?
            if ag.traço("ganancia") >= 55 and evento.reacao_ganancioso:
                ag.ajustar_recursos(**evento.reacao_ganancioso)
                reacao_desc.append("aproveitou a situação com ganância")
 
            # Inteligente reage?
            if ag.traço("inteligencia") >= 55 and evento.reacao_inteligente:
                ag.ajustar_recursos(**evento.reacao_inteligente)
                reacao_desc.append("usou inteligência para se adaptar")
 
            # Agressivo reage?
            if ag.traço("agressividade") >= 55 and evento.reacao_agressivo:
                ag.ajustar_recursos(**evento.reacao_agressivo)
                reacao_desc.append("respondeu com agressividade")
 
            if reacao_desc:
                desc = " e ".join(reacao_desc)
                logs.append(f"  → {ag.nome} {desc}.")
                ag.registrar_acao(dia, f"reagiu ao evento '{evento.nome}': {desc}")
 
        return logs
    def resumo(self) -> str:
        linhas = [
            "____________ ESTADO DO MUNDO __________"
            f"║  Medicina    : {self.medicina:>7.1f}",
            f"║  Energia     : {self.energia:>7.1f}",
            f"║  Agricultura : {self.agricultura:>7.1f}",
            f"║  Educação    : {self.educacao:>7.1f}",
            f"║  Economia    : {self.economia:>7.1f}",
            f"║  Armamentos  : {self.armamentos:>7.1f}",
            "╠══════════════════════════════════════╣",


        ]
        if self.desbloqueios_ativos:
            linhas.append("║  Desbloqueios ativos: ║")
            for d in self.desbloqueios_ativos:
                nome_curto = d.nome[:34]
                linhas.append(f"║ {nome_curto:<34} ║")
        else:
            linhas.append("║  Sem desbloqueios ainda. ║")
        linhas.append("╚══════════════════════════════════════╝")
        return "\n".join(linhas)
    


