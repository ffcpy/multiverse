import random 

class Relacionamento: 
    def __init__(self):
        self.confianca: float = random.uniform(-20, 20)
        self.amizade: float = random.uniform(-10, 20)
        self.medo: float = random.uniform(0, 15)

    def ajustar(self, confianca=0.0, amizade=0.0, medo=0.0):
        self.confianca = max(-100, min(100, self.confianca + confianca))
        self.amizade = max(-100, min(100, self.amizade + amizade))
        self.medo = max(-100, min(100, self.medo + medo))

    def __repr__(self):
        return (f"relacionamento(confianca={self.confianca:.1f}, "
                f"amizade={self.amizade:.1f}, medo={self.medo:.1f})")
    

class Agente:

    NOMES = ["Felipython", "Lucas Tuplas", "Giulia Pandas", "Henrique DAX", "Vini JR", "Breno Especialista", "Rildo Driver", "Camila Cabelo"]

    def __init__(self, nome: str, personalidade: dict | None = None):
        self.nome = nome
        self.dinheiro: float = random.uniform(50, 200)
        self.influencia: float = random.uniform(10, 60)
        self.poder: float = random.uniform(10, 60)
        self.reputacao: float = random.uniform(20, 60)
        if personalidade:
            self.personalidade = self._validar_personalidade(personalidade)
        else: 
            self.personalidade = self._gerar_personalidade_aleatoria()

        self.relacionamentos: dict[str, Relacionamento] = {}

        self.historico: list[str] = []

        self.vivo: bool = True  #FOI ESTRANHO DEMAIS ESCREVER ESSE BLOCO

    ATRIBUTOS_PERSONALIDADE = [
        "ganancia", "frieza", "inteligencia", "altruismo", "ambicao", "agressividade", "curiosidade", "moralidade", "crenca"

        ]

    def _gerar_personalidade_aleatoria(self) -> dict:
            return {attr: random.uniform(10, 90)
                    for attr in self.ATRIBUTOS_PERSONALIDADE}





    def _validar_personalidade(self, p: dict) -> dict:
        resultado = {}
        for attr in self.ATRIBUTOS_PERSONALIDADE:
            valor = p.get(attr, random.uniform(10, 90))
            resultado[attr] = max(0.0, min(100.0, valor))
        return resultado
    
    def traço(self, atributo: str) -> float: #atributo de personalidade
        return self.personalidade.get(atributo, 0.0)
    

    def adicionar_relacionamento(self, outro_nome: str):
        if outro_nome not in self.relacionamentos:
            self.relacionamentos[outro_nome] = Relacionamento()

    def rel(self, outro_nome: str) -> Relacionamento:
        return self.relacionamentos.get(outro_nome, Relacionamento())
    

    def ajustar_recursos(self,
                         dinheiro=0.0,
                         influencia=0.0,
                         poder=0.0,
                         reputacao=0.0):
        self.dinheiro = max(0.0, self.dinheiro + dinheiro)
        self.influencia = max(0.0, self.influencia + influencia)
        self.poder = max(0.0, self.poder + poder)
        self.reputacao = max(0.0, self.reputacao + reputacao)

    def calcular_sucesso(self) -> float:
        return(
            self.dinheiro * 0.25 +
            self.influencia * 0.25 +
            self.poder * 0.20 +
            self.reputacao * 0.15 +
            self.traço("inteligencia") * 0.15 
        )


    def registrar_acao(self, dia: int, descricao: str):
        entrada = f"[Dia {dia:03d}] {self.nome}: {descricao}"
        self.historico.append(entrada)


    def resumo(self) -> str:
        linhas = [
            f"{"="*40}",
            f" AGENTE: {self.nome}",
            f"{"="*40}",
            f"Recursos:",
            f"  Dinheiro: {self.dinheiro:.1f}",
            f"  Influência: {self.influencia:.1f}",
            f"  Poder: {self.poder:.1f}",
            f"  Reputação: {self.reputacao:.1f}",
            f"Personalidade:",
        ]
        for attr, val in self.personalidade.items():
            linhas.append(f"   {attr:<14}: {val:.1f}")
        linhas.append(f". Sucesso final: {self.calcular_sucesso():.1f}")
        linhas.append(f"{"-"*40}")
        return "\n".join(linhas)
    
    def __repr__(self):
        return f"Agente(nome={self.nome!r}, dinheiro={self.dinheiro:.1f}, sucesso={self.calcular_sucesso():.1f})"
    

def criar_agentes_iniciais() -> list[Agente]:
        agentes = [Agente(nome) for nome in Agente.NOMES]

        for agente in agentes:
            for outro in agentes:
                if outro.nome != agente.nome:
                    agente.adicionar_relacionamento(outro.nome)
        return agentes
    

if __name__ == "__main__":
        agentes = criar_agentes_iniciais()

        for ag in agentes:
            print(ag.resumo())
            print(" Relacionamentos:")
            for nome, rel in ag.relacionamentos.items():
                print(f".   -> {nome}: {rel}")
            print()
