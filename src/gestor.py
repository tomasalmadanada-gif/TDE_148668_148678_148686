import os

from gestorDados import GestorDados
from meta import Meta


class Gestor:
    """Centraliza os dados carregados, os cálculos e as operações sobre alunos e metas."""

    INDICADORES_NOMES = {
        "taxa_conclusao": "Taxa de conclusão",
        "classificacao_media": "Classificação média",
        "tempo_total": "Tempo total de participação",
    }
    INDICADORES_UNIDADES = {
        "taxa_conclusao": "%",
        "classificacao_media": "(0 a 100)",
        "tempo_total": "min",
    }
    RELACOES_VALIDAS = (">", "<", "==", ">=", "<=")

    def __init__(self, pasta_data=None):
        # Resolve sempre a pasta data/ relativa ao ficheiro gestor.py (src/../data)
        if pasta_data is None:
            pasta_src = os.path.dirname(os.path.abspath(__file__))
            self._pasta_data = os.path.join(pasta_src, "..", "data")
        else:
            self._pasta_data = pasta_data

        self._gestor_dados = GestorDados()
        self._lista_alunos = []
        self._lista_atividades = []
        self._lista_resultados = []
        self._lista_metas = []
        self._dados_carregados = False

    def dados_carregados(self):
        return self._dados_carregados

    # ---------------- Métodos auxiliares internos ----------------

    def _procurar_aluno(self, codigo_aluno):
        for aluno in self._lista_alunos:
            if aluno.get_codigo_aluno() == codigo_aluno:
                return aluno
        return None

    def _procurar_meta(self, codigo_meta):
        for meta in self._lista_metas:
            if meta.get_codigo_meta() == codigo_meta:
                return meta
        return None

    def _formatar_indicador(self, indicador, valor):
        if valor is None:
            return "sem dados"
        if indicador == "taxa_conclusao":
            return f"{valor:.2f}%"
        if indicador == "classificacao_media":
            return f"{valor:.2f} (0 a 100)"
        if indicador == "tempo_total":
            return f"{valor:.2f} min"
        return f"{valor:.2f}"

    def _ler_e_validar_dados_meta(self):
        """Pede e valida nome, indicador, relação e valor objetivo (reutilizado no RF5 e RF7)."""
        while True:
            nome = input("Nome da meta: ").strip()
            if nome:
                break
            print("O nome da meta não pode estar vazio.")

        indicadores_txt = ", ".join(self.INDICADORES_NOMES.keys())
        while True:
            indicador = input(f"Indicador ({indicadores_txt}): ").strip().lower()
            if indicador in self.INDICADORES_NOMES:
                break
            print(f"Indicador inválido. Escolha um dos seguintes: {indicadores_txt}.")

        relacoes_txt = ", ".join(self.RELACOES_VALIDAS)
        while True:
            relacao = input(f"Relação ({relacoes_txt}): ").strip()
            if relacao in self.RELACOES_VALIDAS:
                break
            print(f"Relação inválida. Escolha uma das seguintes: {relacoes_txt}.")

        while True:
            valor_txt = input("Valor objetivo (use ponto decimal): ").strip()
            try:
                valor = float(valor_txt)
            except ValueError:
                print("Valor inválido. Introduza um número válido (ex.: 80 ou 75.5).")
                continue

            if indicador in ("taxa_conclusao", "classificacao_media"):
                if 0 <= valor <= 100:
                    break
                print("Para este indicador, o valor objetivo deve estar entre 0 e 100.")
            else:
                if valor >= 0:
                    break
                print("Para tempo total, o valor objetivo deve ser não negativo (>= 0).")

        return nome, indicador, relacao, valor

    def _mostrar_tabela_alunos(self, alunos):
        print(f"\n{'CÓDIGO':<10} {'NOME':<30} {'TURMA':<12}")
        for aluno in alunos:
            print(
                f"{aluno.get_codigo_aluno():<10} "
                f"{aluno.get_nome():<30} "
                f"{aluno.get_turma():<12}"
            )
        print(f"\nTotal de alunos listados: {len(alunos)}")

    # ---------------- RF1: Carregar datasets ----------------

    def carregar_datasets(self):
        caminho_alunos = os.path.join(self._pasta_data, "alunos.csv")
        caminho_atividades = os.path.join(self._pasta_data, "atividades.csv")
        caminho_resultados = os.path.join(self._pasta_data, "resultados.csv")

        novos_alunos, c_al, r_al, av_al = self._gestor_dados.carregar_alunos(caminho_alunos)
        novas_atividades, c_at, r_at, av_at = self._gestor_dados.carregar_atividades(caminho_atividades)

        if novos_alunos is None or novas_atividades is None:
            print("\nNão foi possível carregar os datasets:")
            for aviso in av_al + av_at:
                print(f"  - {aviso}")
            if not os.path.exists(caminho_resultados):
                print(f"  - [resultados.csv] Ficheiro não encontrado: {caminho_resultados}")
            if self._dados_carregados:
                print("Os dados anteriormente carregados foram mantidos.")
            return

        codigos_alunos = {a.get_codigo_aluno() for a in novos_alunos}
        codigos_atividades = {at.get_codigo_atividade() for at in novas_atividades}

        novos_resultados, c_re, r_re, av_re = self._gestor_dados.carregar_resultados(
            caminho_resultados, codigos_alunos, codigos_atividades
        )

        if novos_resultados is None:
            print("\nNão foi possível carregar os datasets:")
            for aviso in av_re:
                print(f"  - {aviso}")
            if self._dados_carregados:
                print("Os dados anteriormente carregados foram mantidos.")
            return

        # Só substitui os dados antigos depois de os três ficheiros abrirem com sucesso
        self._lista_alunos = novos_alunos
        self._lista_atividades = novas_atividades
        self._lista_resultados = novos_resultados
        self._dados_carregados = True

        print("\n--- Resumo do carregamento ---")
        print(f"alunos.csv     -> carregados: {c_al} | rejeitados: {r_al}")
        print(f"atividades.csv -> carregados: {c_at} | rejeitados: {r_at}")
        print(f"resultados.csv -> carregados: {c_re} | rejeitados: {r_re}")

        todos_avisos = av_al + av_at + av_re
        if todos_avisos:
            print("\nRegistos rejeitados / avisos:")
            for aviso in todos_avisos:
                print(f"  - {aviso}")
        else:
            print("\nTodos os registos foram carregados sem erros.")

    # ---------------- RF2: Listar alunos ----------------

    def listar_alunos(self):
        while True:
            print("\nLISTAR ALUNOS")
            print("1: Todos os alunos")
            print("2: Filtrar por turma")
            print("0: Voltar ao menu principal")
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                alunos_ordenados = sorted(
                    self._lista_alunos, key=lambda a: a.get_nome().lower()
                )
                if not alunos_ordenados:
                    print("\nNão existem alunos carregados.")
                else:
                    self._mostrar_tabela_alunos(alunos_ordenados)
                input("\nPrima Enter para voltar à listagem: ")

            elif opcao == "2":
                turmas = sorted({a.get_turma() for a in self._lista_alunos})
                if not turmas:
                    print("\nNão existem turmas disponíveis.")
                    input("\nPrima Enter para voltar à listagem: ")
                    continue

                print(f"\nTurmas disponíveis: {', '.join(turmas)}")
                turma_escolhida = input("Turma selecionada: ").strip()

                filtrados = [
                    a for a in self._lista_alunos
                    if a.get_turma().lower() == turma_escolhida.lower()
                ]
                filtrados.sort(key=lambda a: a.get_nome().lower())

                if not filtrados:
                    print(f"\nNão foram encontrados alunos na turma '{turma_escolhida}'.")
                else:
                    self._mostrar_tabela_alunos(filtrados)
                input("\nPrima Enter para voltar à listagem: ")

            elif opcao == "0":
                break
            else:
                print("Opção inválida. Escolha 1, 2 ou 0.")

    # ---------------- Cálculo centralizado de indicadores ----------------

    def calcular_indicadores(self, codigo_aluno):
        """Calcula os três indicadores mantendo precisão interna (sem arredondamento)."""
        total_atividades = len(self._lista_atividades)
        concluidas = 0
        soma_notas = 0.0
        num_notas = 0
        tempo_total = 0.0

        for res in self._lista_resultados:
            if res.get_codigo_aluno() == codigo_aluno:
                tempo_total += res.get_tempo_gasto_min()
                if res.get_estado() == "concluida":
                    concluidas += 1
                    nota = res.get_classificacao()
                    # Usar 'is not None' para não ignorar classificações iguais a 0
                    if nota is not None:
                        soma_notas += nota
                        num_notas += 1

        taxa_conclusao = (concluidas / total_atividades) * 100 if total_atividades > 0 else None
        classificacao_media = (soma_notas / num_notas) if num_notas > 0 else None

        return {
            "taxa_conclusao": taxa_conclusao,
            "classificacao_media": classificacao_media,
            "tempo_total": tempo_total,
        }

    # ---------------- RF3: Consultar indicadores de um aluno ----------------

    def consultar_aluno(self):
        print("\nCONSULTAR ALUNO")
        codigo = input("Código do aluno: ").strip()
        aluno = self._procurar_aluno(codigo)

        if aluno is None:
            print(f"Não existe nenhum aluno com o código '{codigo}'.")
            return

        print(f"\nCódigo: {aluno.get_codigo_aluno()}")
        print(f"Nome: {aluno.get_nome()} | Turma: {aluno.get_turma()}")

        # Dicionário auxiliar para encontrar rapidamente o resultado de cada atividade deste aluno
        resultados_aluno = {
            res.get_codigo_atividade(): res
            for res in self._lista_resultados
            if res.get_codigo_aluno() == codigo
        }

        print(f"\n{'ATIVIDADE':<32} {'ESTADO':<14} {'NOTA':>8} {'TEMPO (min)':>12}")
        if not self._lista_atividades:
            print("(Sem atividades carregadas)")
        else:
            for at in self._lista_atividades:
                res = resultados_aluno.get(at.get_codigo_atividade())
                etiqueta = f"{at.get_codigo_atividade()} {at.get_titulo()}"
                if res is None:
                    estado_txt = "não iniciada"
                    nota_txt = "-"
                    tempo_txt = "-"
                else:
                    estado_txt = res.get_estado()
                    nota_txt = (
                        f"{res.get_classificacao():.2f}"
                        if res.get_classificacao() is not None
                        else "-"
                    )
                    tempo_txt = f"{res.get_tempo_gasto_min():.2f}"
                print(f"{etiqueta:<32} {estado_txt:<14} {nota_txt:>8} {tempo_txt:>12}")

        ind = self.calcular_indicadores(codigo)
        print("\nINDICADORES")
        print(f"Taxa de conclusão: {self._formatar_indicador('taxa_conclusao', ind['taxa_conclusao'])}")
        print(f"Classificação média: {self._formatar_indicador('classificacao_media', ind['classificacao_media'])}")
        print(f"Tempo total de participação: {self._formatar_indicador('tempo_total', ind['tempo_total'])}")
        print("\n- significa sem classificação ou sem registo de tempo.")

    # ---------------- RF4: Comparar dois alunos ----------------

    def comparar_alunos(self):
        print("\nCOMPARAR DOIS ALUNOS")
        cod1 = input("Código do 1.º aluno: ").strip()
        aluno1 = self._procurar_aluno(cod1)
        if aluno1 is None:
            print(f"Não existe nenhum aluno com o código '{cod1}'.")
            return

        cod2 = input("Código do 2.º aluno: ").strip()
        aluno2 = self._procurar_aluno(cod2)
        if aluno2 is None:
            print(f"Não existe nenhum aluno com o código '{cod2}'.")
            return

        if cod1 == cod2:
            print("Selecione dois alunos distintos para comparar.")
            return

        ind1 = self.calcular_indicadores(cod1)
        ind2 = self.calcular_indicadores(cod2)

        col1 = f"{aluno1.get_codigo_aluno()} ({aluno1.get_nome()})"
        col2 = f"{aluno2.get_codigo_aluno()} ({aluno2.get_nome()})"
        largura = max(22, len(col1), len(col2))

        print(f"\n{'INDICADOR':<28} {col1:<{largura}} {col2:<{largura}} {'COMPARAÇÃO'}")
        for chave, rotulo in self.INDICADORES_NOMES.items():
            v1 = ind1[chave]
            v2 = ind2[chave]
            txt1 = self._formatar_indicador(chave, v1)
            txt2 = self._formatar_indicador(chave, v2)

            if v1 is None or v2 is None:
                comp = "Sem comparação (sem dados)"
            elif v1 > v2:
                comp = f"Maior valor: {aluno1.get_codigo_aluno()} ({aluno1.get_nome()})"
            elif v2 > v1:
                comp = f"Maior valor: {aluno2.get_codigo_aluno()} ({aluno2.get_nome()})"
            else:
                comp = "Igualdade"

            print(f"{rotulo:<28} {txt1:<{largura}} {txt2:<{largura}} {comp}")

        print("\nNota: o tempo de participação é descritivo e não indica, por si só, melhor aprendizagem.")

    # ---------------- RF5: Criar meta ----------------

    def criar_meta(self):
        print("\nCRIAR META DE APRENDIZAGEM")
        while True:
            codigo = input("Código da meta: ").strip()
            if not codigo:
                print("O código da meta não pode estar vazio.")
                continue
            if self._procurar_meta(codigo) is not None:
                print(f"Já existe uma meta com o código '{codigo}'. Escolha outro código.")
                continue
            break

        nome, indicador, relacao, valor = self._ler_e_validar_dados_meta()
        nova_meta = Meta(codigo, nome, indicador, valor, relacao)
        self._lista_metas.append(nova_meta)
        print("\nMeta criada com sucesso:")
        print(nova_meta)

    # ---------------- RF6: Listar metas ----------------

    def listar_metas(self):
        print("\nLISTAR METAS")
        if not self._lista_metas:
            print("Não existem metas criadas.")
            return

        print(f"{'CÓDIGO':<10} {'NOME':<30} {'INDICADOR':<21} {'REL':<5} {'OBJETIVO':>10} {'UNIDADE'}")
        for meta in self._lista_metas:
            unidade = self.INDICADORES_UNIDADES.get(meta.get_indicador(), "")
            print(
                f"{meta.get_codigo_meta():<10} "
                f"{meta.get_nome():<30} "
                f"{meta.get_indicador():<21} "
                f"{meta.get_relacao():<5} "
                f"{meta.get_valor_objetivo():>10.2f} "
                f"{unidade}"
            )

    # ---------------- RF7: Editar meta ----------------

    def editar_meta(self):
        print("\nEDITAR META")
        if not self._lista_metas:
            print("Não existem metas criadas.")
            return

        codigo = input("Código da meta a editar: ").strip()
        meta = self._procurar_meta(codigo)
        if meta is None:
            print(f"Não existe nenhuma meta com o código '{codigo}'.")
            return

        print(f"Meta atual: {meta}")
        print(f"Introduza os novos valores (o código '{codigo}' mantém-se inalterado):")
        nome, indicador, relacao, valor = self._ler_e_validar_dados_meta()

        meta.set_nome(nome)
        meta.set_indicador(indicador)
        meta.set_relacao(relacao)
        meta.set_valor_objetivo(valor)

        print("\nMeta atualizada com sucesso:")
        print(meta)

    # ---------------- RF8: Apagar meta ----------------

    def apagar_meta(self):
        print("\nAPAGAR META")
        if not self._lista_metas:
            print("Não existem metas criadas.")
            return

        codigo = input("Código da meta a apagar: ").strip()
        meta = self._procurar_meta(codigo)
        if meta is None:
            print(f"Não existe nenhuma meta com o código '{codigo}'.")
            return

        self._lista_metas.remove(meta)
        print(f"Meta '{codigo}' removida com sucesso.")
        self.listar_metas()

    # ---------------- RF9: Visualizar alunos que cumprem meta ----------------

    def visualizar_alunos_cumprem_meta(self):
        print("\nVISUALIZAR ALUNOS QUE CUMPREM UMA META")
        if not self._lista_metas:
            print("Não existem metas criadas.")
            return

        codigo = input("Código da meta: ").strip()
        meta = self._procurar_meta(codigo)
        if meta is None:
            print(f"Não existe nenhuma meta com o código '{codigo}'.")
            return

        indicador = meta.get_indicador()
        nome_ind = self.INDICADORES_NOMES[indicador].lower()
        unidade = self.INDICADORES_UNIDADES[indicador]

        print(f"\nALUNOS QUE CUMPREM A META {meta.get_codigo_meta()}")
        print(f"Condição: {nome_ind} {meta.get_relacao()} {meta.get_valor_objetivo():.2f} {unidade}")

        cumpridores = []
        sem_dados = 0

        for aluno in self._lista_alunos:
            ind = self.calcular_indicadores(aluno.get_codigo_aluno())
            valor = ind[indicador]
            if valor is None:
                sem_dados += 1
                continue
            # Avalia a relação com o valor exato (antes do arredondamento)
            if meta.cumprida(valor):
                cumpridores.append((aluno, valor))

        if not cumpridores:
            print("\nNenhum aluno cumpre esta meta.")
        else:
            print(f"\n{'CÓDIGO':<10} {'NOME':<30} {'TURMA':<12} {'VALOR'}")
            for aluno, valor in cumpridores:
                valor_txt = self._formatar_indicador(indicador, valor)
                print(
                    f"{aluno.get_codigo_aluno():<10} "
                    f"{aluno.get_nome():<30} "
                    f"{aluno.get_turma():<12} "
                    f"{valor_txt}"
                )

        print(f"\nTotal de alunos que cumprem: {len(cumpridores)}")
        print(f"Alunos sem dados no indicador: {sem_dados}")
