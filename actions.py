import random 
from dataclasses import dataclass, field
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from agentes import Agente
    from mundo import Mundo



@dataclass
class ResultadoAcao:
    descricao: str
    sucesso: bool = True
    marcadores: list[str] = field(default_factory=list)



class Acao:
    nome: str = "acao_base"
    categoria: str = "geral"

    def peso(self, agente: "Agente") -> float:
        return 0.0
    def executar(self, agente: "Agente", mundo: "Mundo",
                 outros: list["Agente"]) -> ResultadoAcao:
        raise NotImplementedError
    

    @staticmethod
    def _chance(probabilidade: float) -> bool:
        return random.uniform(0, 100) < probabilidade
    

    @staticmethod
    def _alvo(outros: list["Agente"]) -> "Agente | None":
        vivos = [a for a in outros if a.vivo]
        return random.choice(vivos) if vivos else None
    



class Investir(Acao):
    nome = "investir"
    categoria = "economia"

    def peso(self, ag):
        return ag.traço("ganancia") + ag.traço("ambicao")
    
    def executar(self, ag, mundo, outros):
        fator = random.uniform(0.05, 0.20)
        ganho = ag.dinheiro *fator * (1 + mundo.economia / 200)
        ag.ajustar_recursos(dinheiro=ganho, influencia=1)
        return ResultadoAcao(
            f"INVESTIU RECURSOS E OBTEVE +{ganho:.1f} de dinheiro"
        )
    


class AbrirEmpresa(Acao):
    nome = "abrir_empresa"
    categoria = "economia"

    def peso(self, ag):
        return ag.traço("ambicao") + ag.traço("ganancia") * 0.5
    
    def executar(self, ag, mundo, outros):
        custo = 30.0
        if ag.dinheiro < custo:
            return ResultadoAcao("TENTOU ABRIR UMA EMPRESA MAS TAVA SEM GRANA SUFICIENTE", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, influencia=8, poder= 3)
        mundo.ajustar(economia=2)
        return ResultadoAcao("ABRIU UMA EMPRESA. GANHOU INFLUENCIA E PODER")
    

class ComprarInfluencia(Acao):
    nome = "comprar_influencia"
    categoria = "economia"

    def peso(self, ag):
        return ag.traço("ganancia") + ag.traço("ambicao") * 0.7
    
    def executar(self, ag, mundo, outros):
        custo = random.uniform(10, 40)
        if ag.dinheiro < custo:
            return ResultadoAcao("não tinha dinheiro para comprar influência", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, influencia=custo * 0.6)
        return ResultadoAcao(f"comprou influência gastando {custo:.1f} e ganhou {custo*0.6:.1f} de influência")
 
 
class EspecularMercado(Acao):
    nome = "especular_mercado"
    categoria = "economia"
 
    def peso(self, ag):
        return ag.traço("ganancia") + ag.traço("frieza") * 0.5
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(40 + ag.traço("inteligencia") * 0.3)
        if sucesso:
            ganho = random.uniform(20, 80)
            ag.ajustar_recursos(dinheiro=ganho)
            return ResultadoAcao(f"especulou no mercado e lucrou {ganho:.1f}")
        else:
            perda = random.uniform(10, 50)
            ag.ajustar_recursos(dinheiro=-perda, reputacao=-3)
            return ResultadoAcao(f"especulou no mercado e perdeu {perda:.1f}", sucesso=False)
 
 

class NegociarAlianca(Acao):
    nome = "negociar_alianca"
    categoria = "politica"
 
    def peso(self, ag):
        return ag.traço("ambicao") + ag.traço("altruismo") * 0.5
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("tentou negociar mas não havia aliados disponíveis", sucesso=False)
        ag.rel(alvo.nome).ajustar(confianca=15, amizade=10)
        alvo.rel(ag.nome).ajustar(confianca=10, amizade=8)
        ag.ajustar_recursos(influencia=5)
        return ResultadoAcao(
            f"negociou uma aliança com {alvo.nome}",
            marcadores=["aliança"]
        )
 
 
class Manipular(Acao):
    nome = "manipular"
    categoria = "politica"
 
    def peso(self, ag):
        return ag.traço("frieza") + ag.traço("inteligencia") * 0.6
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("não encontrou alvo para manipular", sucesso=False)
        sucesso = self._chance(30 + ag.traço("inteligencia") * 0.4)
        if sucesso:
            ag.ajustar_recursos(influencia=10, poder=5)
            alvo.rel(ag.nome).ajustar(medo=10, confianca=-5)
            return ResultadoAcao(f"manipulou {alvo.nome} e ganhou poder e influência")
        else:
            ag.ajustar_recursos(reputacao=-8)
            alvo.rel(ag.nome).ajustar(confianca=-15)
            return ResultadoAcao(f"tentou manipular {alvo.nome} mas foi descoberto — perdeu reputação", sucesso=False)
 
 
class Propaganda(Acao):
    nome = "propaganda"
    categoria = "politica"
 
    def peso(self, ag):
        return ag.traço("ambicao") + ag.traço("frieza") * 0.4
 
    def executar(self, ag, mundo, outros):
        custo = 15.0
        if ag.dinheiro < custo:
            return ResultadoAcao("sem recursos para fazer propaganda", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, influencia=12, reputacao=4)
        for outro in outros:
            outro.rel(ag.nome).ajustar(medo=3)
        return ResultadoAcao("lançou campanha de propaganda, aumentando influência e gerando temor")
 
 
class AssumirLideranca(Acao):
    nome = "assumir_lideranca"
    categoria = "politica"
 
    def peso(self, ag):
        return ag.traço("ambicao") + ag.traço("poder") if hasattr(ag, "poder") else ag.traço("ambicao")
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(20 + ag.poder * 0.4 + ag.influencia * 0.3)
        if sucesso:
            ag.ajustar_recursos(poder=15, influencia=10, reputacao=5)
            mundo.ajustar(economia=1)
            for outro in outros:
                outro.rel(ag.nome).ajustar(medo=5)
            return ResultadoAcao("assumiu posição de liderança na sociedade", marcadores=["liderança"])
        else:
            ag.ajustar_recursos(reputacao=-5)
            return ResultadoAcao("tentou assumir a liderança mas foi rejeitado", sucesso=False)
 
 

class AjudarComunidade(Acao):
    nome = "ajudar_comunidade"
    categoria = "sociedade"
 
    def peso(self, ag):
        return ag.traço("altruismo") + ag.traço("moralidade")
 
    def executar(self, ag, mundo, outros):
        custo = random.uniform(5, 20)
        if ag.dinheiro < custo:
            return ResultadoAcao("quis ajudar a comunidade mas não tinha recursos", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, reputacao=10, influencia=4)
        mundo.ajustar(economia=1)
        return ResultadoAcao(f"ajudou a comunidade local gastando {custo:.1f} e ganhou reputação")
 
 
class ConstruirEscola(Acao):
    nome = "construir_escola"
    categoria = "sociedade"
 
    def peso(self, ag):
        return ag.traço("altruismo") + ag.traço("moralidade") * 0.7
 
    def executar(self, ag, mundo, outros):
        custo = 50.0
        if ag.dinheiro < custo:
            return ResultadoAcao("sem fundos para construir escola", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, reputacao=15, influencia=8)
        mundo.ajustar(educacao=5)
        return ResultadoAcao("construiu uma escola, impulsionando a educação da sociedade", marcadores=["avanço social"])
 
 
class ConstruirHospital(Acao):
    nome = "construir_hospital"
    categoria = "sociedade"
 
    def peso(self, ag):
        return ag.traço("altruismo") + ag.traço("moralidade") * 0.8
 
    def executar(self, ag, mundo, outros):
        custo = 60.0
        if ag.dinheiro < custo:
            return ResultadoAcao("sem fundos para construir hospital", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, reputacao=18, influencia=6)
        mundo.ajustar(medicina=5)
        return ResultadoAcao("construiu um hospital, melhorando a saúde da civilização", marcadores=["avanço social"])
 
 
class DistribuirRecursos(Acao):
    nome = "distribuir_recursos"
    categoria = "sociedade"
 
    def peso(self, ag):
        return ag.traço("altruismo") * 1.2 + ag.traço("moralidade") * 0.5
 
    def executar(self, ag, mundo, outros):
        custo = random.uniform(10, 30)
        if ag.dinheiro < custo:
            return ResultadoAcao("não tinha recursos suficientes para distribuir", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, reputacao=12)
        for outro in outros:
            outro.ajustar_recursos(dinheiro=custo / len(outros))
            outro.rel(ag.nome).ajustar(confianca=8, amizade=5)
        return ResultadoAcao(f"distribuiu {custo:.1f} de recursos entre os demais agentes", marcadores=["generosidade"])
 
 

 
class PesquisarMedicina(Acao):
    nome = "pesquisar_medicina"
    categoria = "ciencia"
 
    def peso(self, ag):
        return ag.traço("inteligencia") + ag.traço("curiosidade") + ag.traço("altruismo") * 0.3
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(30 + ag.traço("inteligencia") * 0.5 + ag.traço("curiosidade") * 0.3)
        if sucesso:
            mundo.ajustar(medicina=random.uniform(3, 8))
            ag.ajustar_recursos(reputacao=6, influencia=3)
            return ResultadoAcao("realizou pesquisa médica bem-sucedida, avançando a medicina", marcadores=["avanço científico"])
        return ResultadoAcao("pesquisou medicina mas não obteve resultados significativos", sucesso=False)
 
 
class PesquisarAgricultura(Acao):
    nome = "pesquisar_agricultura"
    categoria = "ciencia"
 
    def peso(self, ag):
        return ag.traço("inteligencia") + ag.traço("curiosidade") * 0.8
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(35 + ag.traço("inteligencia") * 0.4)
        if sucesso:
            mundo.ajustar(agricultura=random.uniform(3, 7))
            ag.ajustar_recursos(reputacao=4, influencia=2)
            return ResultadoAcao("desenvolveu técnicas agrícolas avançadas", marcadores=["avanço científico"])
        return ResultadoAcao("pesquisou agricultura sem resultados concretos", sucesso=False)
 
 
class PesquisarEnergia(Acao):
    nome = "pesquisar_energia"
    categoria = "ciencia"
 
    def peso(self, ag):
        return ag.traço("inteligencia") + ag.traço("curiosidade") * 0.9
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(30 + ag.traço("inteligencia") * 0.5)
        if sucesso:
            mundo.ajustar(energia=random.uniform(4, 9))
            ag.ajustar_recursos(influencia=5, dinheiro=10)
            return ResultadoAcao("descobriu nova fonte de energia", marcadores=["avanço científico"])
        return ResultadoAcao("pesquisou energia sem avanços", sucesso=False)
 
 
class PesquisarArmamentos(Acao):
    nome = "pesquisar_armamentos"
    categoria = "ciencia"
 
    def peso(self, ag):
        return ag.traço("agressividade") + ag.traço("ambicao") * 0.5 + ag.traço("inteligencia") * 0.3
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(25 + ag.traço("inteligencia") * 0.4 + ag.traço("agressividade") * 0.2)
        if sucesso:
            mundo.ajustar(armamentos=random.uniform(4, 10))
            ag.ajustar_recursos(poder=8)
            return ResultadoAcao("desenvolveu novas tecnologias militares", marcadores=["armamento"])
        return ResultadoAcao("pesquisou armamentos sem resultado", sucesso=False)
 
 
class AtacarAgente(Acao):
    nome = "atacar_agente"
    categoria = "militar"
 
    def peso(self, ag):
        return ag.traço("agressividade") + ag.traço("ambicao") * 0.4 - ag.traço("moralidade") * 0.3
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("não encontrou alvo para atacar", sucesso=False)
        sucesso = self._chance(30 + ag.poder * 0.5 - alvo.poder * 0.3)
        if sucesso:
            saque = random.uniform(10, 40)
            alvo.ajustar_recursos(dinheiro=-saque, poder=-5)
            ag.ajustar_recursos(dinheiro=saque, poder=5, reputacao=-8)
            ag.rel(alvo.nome).ajustar(medo=10, confianca=-10)
            alvo.rel(ag.nome).ajustar(medo=15, confianca=-20, amizade=-15)
            return ResultadoAcao(
                f"atacou {alvo.nome} com sucesso, saqueando {saque:.1f}",
                marcadores=["conflito"]
            )
        else:
            ag.ajustar_recursos(poder=-3, reputacao=-5)
            return ResultadoAcao(f"atacou {alvo.nome} mas foi repelido", sucesso=False)
 
 
class IntimidarAgente(Acao):
    nome = "intimidar_agente"
    categoria = "militar"
 
    def peso(self, ag):
        return ag.traço("agressividade") + ag.traço("frieza") * 0.5
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("sem alvo para intimidar", sucesso=False)
        sucesso = self._chance(40 + ag.poder * 0.3)
        if sucesso:
            ag.ajustar_recursos(poder=6, influencia=4)
            alvo.rel(ag.nome).ajustar(medo=20, confianca=-10)
            return ResultadoAcao(f"intimidou {alvo.nome}, aumentando seu poder e gerando medo")
        ag.ajustar_recursos(reputacao=-4)
        return ResultadoAcao(f"tentou intimidar {alvo.nome} mas não surtiu efeito", sucesso=False)
 
 
class CriarExercito(Acao):
    nome = "criar_exercito"
    categoria = "militar"
 
    def peso(self, ag):
        return ag.traço("agressividade") + ag.traço("ambicao") * 0.6
 
    def executar(self, ag, mundo, outros):
        custo = 70.0
        if ag.dinheiro < custo:
            return ResultadoAcao("não tinha recursos para criar um exército", sucesso=False)
        ag.ajustar_recursos(dinheiro=-custo, poder=25, reputacao=-5)
        for outro in outros:
            outro.rel(ag.nome).ajustar(medo=10)
        return ResultadoAcao("criou um exército, tornando-se uma ameaça para os demais", marcadores=["militarização"])
 
 

class RoubarRecursos(Acao):
    nome = "roubar_recursos"
    categoria = "crime"
 
    def peso(self, ag):
        base = ag.traço("frieza") + ag.traço("ganancia") - ag.traço("moralidade") * 0.8
        return max(0, base)
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("sem alvo para roubar", sucesso=False)
        sucesso = self._chance(30 + ag.traço("frieza") * 0.3)
        if sucesso:
            valor = random.uniform(10, 50)
            alvo.ajustar_recursos(dinheiro=-valor)
            ag.ajustar_recursos(dinheiro=valor, reputacao=-12)
            return ResultadoAcao(f"roubou {valor:.1f} de {alvo.nome}", marcadores=["crime"])
        ag.ajustar_recursos(reputacao=-18)
        alvo.rel(ag.nome).ajustar(confianca=-25, amizade=-20)
        return ResultadoAcao(f"tentou roubar de {alvo.nome} mas foi pego — reputação destruída", sucesso=False)
 
 
class TrairAliado(Acao):
    nome = "trair_aliado"
    categoria = "crime"
 
    def peso(self, ag):
        base = ag.traço("frieza") + ag.traço("ganancia") - ag.traço("moralidade")
        return max(0, base)
 
    def executar(self, ag, mundo, outros):
        # Prefere trair quem tem maior amizade (mais impacto)
        aliados = sorted(outros, key=lambda a: ag.rel(a.nome).amizade, reverse=True)
        alvo = aliados[0] if aliados else None
        if not alvo:
            return ResultadoAcao("não havia aliados para trair", sucesso=False)
        saque = random.uniform(15, 45)
        alvo.ajustar_recursos(dinheiro=-saque, influencia=-8)
        ag.ajustar_recursos(dinheiro=saque, reputacao=-20)
        ag.rel(alvo.nome).ajustar(confianca=-30, amizade=-30)
        alvo.rel(ag.nome).ajustar(confianca=-40, amizade=-40, medo=10)
        
        for outro in outros:
            if outro.nome != alvo.nome:
                outro.rel(ag.nome).ajustar(confianca=-10)
        return ResultadoAcao(
            f"traiu {alvo.nome}, roubando {saque:.1f} e destruindo a aliança",
            marcadores=["traição"]
        )
 
 
class EspalharDesinformacao(Acao):
    nome = "espalhar_desinformacao"
    categoria = "crime"
 
    def peso(self, ag):
        base = ag.traço("frieza") + ag.traço("ambicao") * 0.5 - ag.traço("moralidade") * 0.6
        return max(0, base)
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("sem alvo para difamar", sucesso=False)
        alvo.ajustar_recursos(reputacao=-15, influencia=-5)
        ag.ajustar_recursos(influencia=6)
        for outro in outros:
            if outro.nome != alvo.nome:
                outro.rel(alvo.nome).ajustar(confianca=-8, amizade=-5)
        return ResultadoAcao(
            f"espalhou desinformação sobre {alvo.nome}, arruinando sua reputação",
            marcadores=["crime"]
        )
 
 
class SabotarPesquisa(Acao):
    nome = "sabotar_pesquisa"
    categoria = "crime"
 
    def peso(self, ag):
        base = ag.traço("frieza") + ag.traço("agressividade") * 0.4 - ag.traço("moralidade") * 0.7
        return max(0, base)
 
    def executar(self, ag, mundo, outros):
        alvo = self._alvo(outros)
        if not alvo:
            return ResultadoAcao("sem alvo para sabotar", sucesso=False)
        reducao = random.choice(["medicina", "energia", "agricultura", "armamentos"])
        mundo.ajustar(**{reducao: -random.uniform(3, 8)})
        ag.ajustar_recursos(reputacao=-6)
        return ResultadoAcao(
            f"sabotou pesquisas de {alvo.nome}, reduzindo o nível de {reducao} da civilização",
            marcadores=["sabotagem"]
        )
 
 

class CriarArmaBiologica(Acao):
    nome = "criar_arma_biologica"
    categoria = "extremo"
 
    def peso(self, ag):
        base = ag.traço("agressividade") + ag.traço("frieza") * 0.8 - ag.traço("moralidade") * 1.2
        return max(0, base)
 
    def disponivel(self, ag, mundo) -> bool:
        return mundo.armamentos >= 60 and ag.traço("inteligencia") >= 60
 
    def executar(self, ag, mundo, outros):
        sucesso = self._chance(20 + ag.traço("inteligencia") * 0.4)
        if sucesso:
            ag.ajustar_recursos(poder=30, reputacao=-30)
            mundo.ajustar(armamentos=15)
            for outro in outros:
                outro.rel(ag.nome).ajustar(medo=30, confianca=-20)
            return ResultadoAcao(
                "criou uma arma biológica devastadora — o mundo treme",
                marcadores=["arma biológica", "ameaça global"]
            )
        mundo.ajustar(medicina=-10)
        ag.ajustar_recursos(reputacao=-20, dinheiro=-50)
        return ResultadoAcao(
            "tentou criar arma biológica — o experimento saiu do controle, causando danos à medicina",
            sucesso=False,
            marcadores=["catástrofe"]
        )
 
 
class IniciarGuerraTotl(Acao):
    nome = "iniciar_guerra_total"
    categoria = "extremo"
 
    def peso(self, ag):
        base = ag.traço("agressividade") * 1.2 + ag.traço("ambicao") * 0.6 - ag.traço("moralidade")
        return max(0, base)
 
    def disponivel(self, ag, mundo) -> bool:
        return ag.poder >= 80 and mundo.armamentos >= 50
 
    def executar(self, ag, mundo, outros):
        ag.ajustar_recursos(poder=20, reputacao=-40)
        for outro in outros:
            dano = random.uniform(20, 60)
            outro.ajustar_recursos(dinheiro=-dano, poder=-10, reputacao=-10)
            outro.rel(ag.nome).ajustar(medo=40, confianca=-40, amizade=-40)
        mundo.ajustar(economia=-15, medicina=-5, agricultura=-5)
        return ResultadoAcao(
            "desencadeou uma guerra total — a civilização entra em colapso",
            marcadores=["guerra total", "catástrofe"]
        )
 
 

TODAS_AS_ACOES: list[Acao] = [
    # Economia
    Investir(),
    AbrirEmpresa(),
    ComprarInfluencia(),
    EspecularMercado(),
    # Política
    NegociarAlianca(),
    Manipular(),
    Propaganda(),
    AssumirLideranca(),
    # Sociedade
    AjudarComunidade(),
    ConstruirEscola(),
    ConstruirHospital(),
    DistribuirRecursos(),
    # Ciência
    PesquisarMedicina(),
    PesquisarAgricultura(),
    PesquisarEnergia(),
    PesquisarArmamentos(),
    # Militar
    AtacarAgente(),
    IntimidarAgente(),
    CriarExercito(),
    # Crime
    RoubarRecursos(),
    TrairAliado(),
    EspalharDesinformacao(),
    SabotarPesquisa(),
    # Extremo
    CriarArmaBiologica(),
    IniciarGuerraTotl(),
]
 
 

def escolher_acao(agente: "Agente", mundo: "Mundo") -> Acao:
   
    pool: list[Acao] = []
    pesos: list[float] = []
 
    for acao in TODAS_AS_ACOES:
        # Verifica disponibilidade para ações extremas
        if hasattr(acao, "disponivel") and not acao.disponivel(agente, mundo):
            continue
        p = max(0.0, acao.peso(agente))
        if p > 0:
            pool.append(acao)
            pesos.append(p)
 
    if not pool:
        return Investir()   # fallback seguro
 
    return random.choices(pool, weights=pesos, k=1)[0]
 