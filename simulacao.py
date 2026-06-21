

import random
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from agentes import Agente, criar_agentes_iniciais
from mundo import Mundo
from actions import escolher_acao, ResultadoAcao



def _resumo_linha(self):
    return (f"Med={self.medicina:.0f} Ene={self.energia:.0f} "
            f"Agr={self.agricultura:.0f} Edu={self.educacao:.0f} "
            f"Eco={self.economia:.0f} Arm={self.armamentos:.0f}")

Mundo.resumo_linha = _resumo_linha


class Simulacao:

    def __init__(self, dias: int = 365, semente: int | None = None):
        if semente is not None:
            random.seed(semente)

        self.dias_total = dias
        self.mundo = Mundo()
        self.agentes = criar_agentes_iniciais()
        self.log: list[str] = []

        self._aliancas:    list[str] = []
        self._traicoes:    list[str] = []
        self._conflitos:   list[str] = []
        self._avancos:     list[str] = []
        self._catastrofes: list[str] = []
        self._liderancas:  list[str] = []
        self._crimes:      list[str] = []

  
    def _log(self, linha: str):
        self.log.append(linha)

    def _separador(self, char="─", largura=60):
        self._log(char * largura)

    def _registrar_marcadores(self, agente: Agente, resultado: ResultadoAcao, dia: int):
        for m in resultado.marcadores:
            entrada = f"Dia {dia:03d} | {agente.nome}: {resultado.descricao}"
            if m == "aliança":
                self._aliancas.append(entrada)
            elif m == "traição":
                self._traicoes.append(entrada)
            elif m in ("conflito", "militarização", "guerra total", "arma biológica"):
                self._conflitos.append(entrada)
            elif m in ("avanço científico", "avanço social"):
                self._avancos.append(entrada)
            elif m == "catástrofe":
                self._catastrofes.append(entrada)
            elif m == "liderança":
                self._liderancas.append(entrada)
            elif m in ("crime", "sabotagem"):
                self._crimes.append(entrada)

   
    def executar(self):
        self._log("=" * 60)
        self._log("   SIMULAÇÃO DE SOCIEDADE ARTIFICIAL")
        self._log(f"   {len(self.agentes)} agentes  |  {self.dias_total} dias")
        self._log("=" * 60)
        self._imprimir_apresentacao()

        for dia in range(1, self.dias_total + 1):
            self._processar_dia(dia)

        self._relatorio_final()
        return "\n".join(self.log)

    def _imprimir_apresentacao(self):
        self._log("\n>>> AGENTES INICIAIS <<<\n")
        for ag in self.agentes:
            p = ag.personalidade
            self._log(f"  {ag.nome}")
            self._log(f"    Dinheiro:{ag.dinheiro:.0f}  Influência:{ag.influencia:.0f}"
                      f"  Poder:{ag.poder:.0f}  Reputação:{ag.reputacao:.0f}")
            self._log(f"    Ganância:{p['ganancia']:.0f}  Frieza:{p['frieza']:.0f}"
                      f"  Inteligência:{p['inteligencia']:.0f}  Altruísmo:{p['altruismo']:.0f}")
            self._log(f"    Ambição:{p['ambicao']:.0f}  Agressividade:{p['agressividade']:.0f}"
                      f"  Curiosidade:{p['curiosidade']:.0f}  Moralidade:{p['moralidade']:.0f}")
            self._log("")
        self._separador("=")

    
    def _processar_dia(self, dia: int):
        agentes_vivos = [ag for ag in self.agentes if ag.vivo]
        if not agentes_vivos:
            self._log(f"\n[Dia {dia:03d}] Todos os agentes pereceram.")
            return

        if dia % 30 == 1 or dia == 1:
            self._separador()
            self._log(f" DIA {dia:03d} — {self.mundo.resumo_linha()}")
            self._separador()

        
        evento = self.mundo.sortear_evento()
        if evento:
            linhas = self.mundo.aplicar_evento(evento, agentes_vivos, dia)
            for linha in linhas:
                self._log(linha)
            if any(m in evento.marcador for m in ("pandemia", "colapso", "guerra")):
                self._catastrofes.append(f"Dia {dia:03d} | EVENTO: {evento.nome} — {evento.descricao}")

        # Desbloqueios
        novos = self.mundo.verificar_desbloqueios(dia)
        for msg in novos:
            self._log(f"  ★ {msg}")
            self._avancos.append(f"Dia {dia:03d} | {msg}")

        # Ações dos agentes
        for ag in agentes_vivos:
            outros = [a for a in agentes_vivos if a.nome != ag.nome]
            acao = escolher_acao(ag, self.mundo)
            resultado = acao.executar(ag, self.mundo, outros)
            ag.registrar_acao(dia, resultado.descricao)
            self._registrar_marcadores(ag, resultado, dia)

            if resultado.marcadores or dia % 10 == 0:
                status = "✓" if resultado.sucesso else "✗"
                self._log(f"  {status} [{dia:03d}] {ag.nome:6s} ({acao.categoria}): {resultado.descricao}")

        # Renda passiva diária
        for ag in agentes_vivos:
            ag.ajustar_recursos(dinheiro=random.uniform(1, 4))

   
    def _relatorio_final(self):
        self._separador("=")
        self._log("\n" + "=" * 60)
        self._log("   RELATÓRIO FINAL DA CIVILIZAÇÃO")
        self._log("=" * 60)

        self._log("\n── ESTADO FINAL DO MUNDO ──\n")
        self._log(self.mundo.resumo())

        if self.mundo.desbloqueios_ativos:
            self._log("\n  Tecnologias desbloqueadas:")
            for d in self.mundo.desbloqueios_ativos:
                self._log(f"    ✓ {d.nome}")

        todos = self.agentes
        self._log("\n── RANKINGS ──\n")

        mais_rico      = max(todos, key=lambda a: a.dinheiro)
        mais_poderoso  = max(todos, key=lambda a: a.poder)
        mais_influente = max(todos, key=lambda a: a.influencia)
        mais_respeit   = max(todos, key=lambda a: a.reputacao)
        mais_temido    = max(todos, key=lambda a:
                             sum(o.rel(a.nome).medo for o in todos if o.nome != a.nome))

        self._log(f"   Mais rico        : {mais_rico.nome} ({mais_rico.dinheiro:.1f})")
        self._log(f"   Mais poderoso    : {mais_poderoso.nome} ({mais_poderoso.poder:.1f})")
        self._log(f"   Mais influente   : {mais_influente.nome} ({mais_influente.influencia:.1f})")
        self._log(f"   Mais respeitado  : {mais_respeit.nome} ({mais_respeit.reputacao:.1f})")
        self._log(f"   Mais temido      : {mais_temido.nome}")

        self._log("\n── RANKING GERAL DE SUCESSO ──\n")
        ranking = sorted(todos, key=lambda a: a.calcular_sucesso(), reverse=True)
        medalhas = ["🥇", "🥈", "🥉", "   "]
        for i, ag in enumerate(ranking):
            medal = medalhas[min(i, 3)]
            self._log(f"  {medal} {i+1}º {ag.nome:8s}  sucesso={ag.calcular_sucesso():.1f}"
                      f"  | 💰{ag.dinheiro:.0f}  🎙️{ag.influencia:.0f}"
                      f"  ⚔️{ag.poder:.0f}  🏅{ag.reputacao:.0f}")

        self._log("\n" + "=" * 60)
        self._log("   CRÔNICA DA CIVILIZAÇÃO")
        self._log("=" * 60)
        self._gerar_narrativa(ranking)

    def _gerar_narrativa(self, ranking: list[Agente]):
        self._log("\n A história desta civilização foi marcada pelos seguintes acontecimentos:\n")

        if self._aliancas:
            self._log(" ALIANÇAS FORMADAS:")
            for e in self._aliancas[:5]:
                self._log(f"   • {e}")
            if len(self._aliancas) > 5:
                self._log(f"   ...e mais {len(self._aliancas)-5} alianças ao longo dos dias.")

        if self._traicoes:
            self._log("\n  TRAIÇÕES MARCANTES:")
            for e in self._traicoes[:5]:
                self._log(f"   • {e}")
            if len(self._traicoes) > 5:
                self._log(f"   ...e mais {len(self._traicoes)-5} traições registradas.")

        if self._conflitos:
            self._log("\n GUERRAS E CONFLITOS:")
            for e in self._conflitos[:5]:
                self._log(f"   • {e}")

        if self._avancos:
            self._log("\n AVANÇOS CIENTÍFICOS E SOCIAIS:")
            for e in self._avancos[:8]:
                self._log(f"   • {e}")

        if self._catastrofes:
            self._log("\n💀 CATÁSTROFES:")
            for e in self._catastrofes[:5]:
                self._log(f"   • {e}")

        if self._liderancas:
            self._log("\n ASCENSÃO AO PODER:")
            for e in self._liderancas[:5]:
                self._log(f"   • {e}")

        if self._crimes:
            self._log("\n CRIMES E SABOTAGENS:")
            for e in self._crimes[:5]:
                self._log(f"   • {e}")

        vencedor = ranking[0]
        perdedor = ranking[-1]
        self._log("\n" + "─" * 60)
        self._log(f"\n  Ao fim dos {self.dias_total} dias, {vencedor.nome} emergiu como a figura"
                  f" mais poderosa desta civilização, com índice de sucesso"
                  f" de {vencedor.calcular_sucesso():.1f} pontos.")
        self._log(f"\n  {perdedor.nome} encerrou a era com apenas {perdedor.calcular_sucesso():.1f} pontos.")

        eventos_totais = len(self.mundo.historico_eventos)
        self._log(f"\n  Ao longo desta era, {eventos_totais} eventos globais sacudiram"
                  f" a civilização, moldando o destino de todos os seus habitantes.")

        if self.mundo.desbloqueios_ativos:
            ultimo = self.mundo.desbloqueios_ativos[-1]
            self._log(f"\n  O maior legado tecnológico desta era foi: '{ultimo.nome}'.")

        self._log("\n" + "=" * 60)
        self._log("   FIM DA SIMULAÇÃO")
        self._log("=" * 60 + "\n")



if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Simulação de Sociedade Artificial")
    parser.add_argument("--dias",    type=int, default=365,  help="Número de dias (padrão: 365)")
    parser.add_argument("--semente", type=int, default=None, help="Semente aleatória")
    parser.add_argument("--saida",   type=str, default=None, help="Arquivo de saída (opcional)")
    args = parser.parse_args()

    sim = Simulacao(dias=args.dias, semente=args.semente)
    resultado = sim.executar()

    print(resultado)

    if args.saida:
        with open(args.saida, "w", encoding="utf-8") as f:
            f.write(resultado)
        print(f"\n[Log salvo em: {args.saida}]")