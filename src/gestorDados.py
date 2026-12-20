import csv

from aluno import Aluno
from atividade import Atividade
from resultado import Resultado


class GestorDados:
    """Responsável por ler e validar os ficheiros CSV."""

    # Conjuntos (set) com os valores permitidos pelo enunciado
    TIPOS_VALIDOS = {"quiz", "exercicio", "video", "leitura"}
    ESTADOS_VALIDOS = {"em_curso", "concluida"}

    def carregar_alunos(self, caminho):
        """Lê alunos.csv e devolve (lista_alunos, carregados, rejeitados, avisos).
        Se não conseguir abrir o ficheiro, devolve lista_alunos = None."""
        alunos = []
        codigos_vistos = set()
        carregados = 0
        rejeitados = 0
        avisos = []

        try:
            # utf-8-sig lê UTF-8 normal e também limpa um eventual BOM vindo do Excel
            with open(caminho, mode="r", encoding="utf-8-sig", newline="") as ficheiro:
                leitor = csv.reader(ficheiro, delimiter=";")
                next(leitor, None)  # Ignora a linha do cabeçalho (None evita erro se vazio)

                # start=2 porque a linha 1 do ficheiro é o cabeçalho
                for num_linha, linha in enumerate(leitor, start=2):
                    linha = [campo.strip() for campo in linha]

                    # Ignora linhas completamente em branco no ficheiro
                    if not linha or all(campo == "" for campo in linha):
                        continue

                    if len(linha) != 3:
                        rejeitados += 1
                        avisos.append(
                            f"[alunos.csv - linha {num_linha}] Número de colunas inválido "
                            f"({len(linha)} em vez de 3)."
                        )
                        continue

                    codigo, nome, turma = linha

                    if not codigo or not nome or not turma:
                        rejeitados += 1
                        avisos.append(f"[alunos.csv - linha {num_linha}] Campo obrigatório vazio.")
                        continue

                    if codigo in codigos_vistos:
                        rejeitados += 1
                        avisos.append(
                            f"[alunos.csv - linha {num_linha}] Código de aluno duplicado '{codigo}' "
                            "(mantido o primeiro registo válido)."
                        )
                        continue

                    # Só adicionamos aos códigos vistos depois de passar TODAS as validações
                    codigos_vistos.add(codigo)
                    alunos.append(Aluno(codigo, nome, turma))
                    carregados += 1

        except FileNotFoundError:
            return None, 0, 0, [f"[alunos.csv] Ficheiro não encontrado: {caminho}"]
        except (OSError, UnicodeDecodeError) as erro:
            return None, 0, 0, [f"[alunos.csv] Erro ao ler o ficheiro: {erro}"]

        return alunos, carregados, rejeitados, avisos

    def carregar_atividades(self, caminho):
        """Lê atividades.csv e devolve (lista_atividades, carregados, rejeitados, avisos)."""
        atividades = []
        codigos_vistos = set()
        carregados = 0
        rejeitados = 0
        avisos = []

        try:
            with open(caminho, mode="r", encoding="utf-8-sig", newline="") as ficheiro:
                leitor = csv.reader(ficheiro, delimiter=";")
                next(leitor, None)

                for num_linha, linha in enumerate(leitor, start=2):
                    linha = [campo.strip() for campo in linha]

                    if not linha or all(campo == "" for campo in linha):
                        continue

                    if len(linha) != 5:
                        rejeitados += 1
                        avisos.append(
                            f"[atividades.csv - linha {num_linha}] Número de colunas inválido "
                            f"({len(linha)} em vez de 5)."
                        )
                        continue

                    codigo, titulo, tema, tipo, duracao_txt = linha
                    tipo = tipo.lower()

                    if not codigo or not titulo or not tema or not tipo or not duracao_txt:
                        rejeitados += 1
                        avisos.append(f"[atividades.csv - linha {num_linha}] Campo obrigatório vazio.")
                        continue

                    if codigo in codigos_vistos:
                        rejeitados += 1
                        avisos.append(
                            f"[atividades.csv - linha {num_linha}] Código de atividade duplicado '{codigo}' "
                            "(mantido o primeiro registo válido)."
                        )
                        continue

                    if tipo not in self.TIPOS_VALIDOS:
                        rejeitados += 1
                        avisos.append(f"[atividades.csv - linha {num_linha}] Tipo inválido '{tipo}'.")
                        continue

                    try:
                        duracao = float(duracao_txt)
                    except ValueError:
                        rejeitados += 1
                        avisos.append(
                            f"[atividades.csv - linha {num_linha}] Duração prevista inválida '{duracao_txt}'."
                        )
                        continue

                    if duracao <= 0:
                        rejeitados += 1
                        avisos.append(
                            f"[atividades.csv - linha {num_linha}] Duração prevista deve ser "
                            f"superior a zero ({duracao})."
                        )
                        continue

                    codigos_vistos.add(codigo)
                    atividades.append(Atividade(codigo, titulo, tema, tipo, duracao))
                    carregados += 1

        except FileNotFoundError:
            return None, 0, 0, [f"[atividades.csv] Ficheiro não encontrado: {caminho}"]
        except (OSError, UnicodeDecodeError) as erro:
            return None, 0, 0, [f"[atividades.csv] Erro ao ler o ficheiro: {erro}"]

        return atividades, carregados, rejeitados, avisos

    def carregar_resultados(self, caminho, codigos_alunos, codigos_atividades):
        """Lê resultados.csv validando se aluno e atividade existem.
        Devolve (lista_resultados, carregados, rejeitados, avisos)."""
        resultados = []
        pares_vistos = set()
        carregados = 0
        rejeitados = 0
        avisos = []

        try:
            with open(caminho, mode="r", encoding="utf-8-sig", newline="") as ficheiro:
                leitor = csv.reader(ficheiro, delimiter=";")
                next(leitor, None)

                for num_linha, linha in enumerate(leitor, start=2):
                    linha = [campo.strip() for campo in linha]

                    if not linha or all(campo == "" for campo in linha):
                        continue

                    if len(linha) != 5:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Número de colunas inválido "
                            f"({len(linha)} em vez de 5)."
                        )
                        continue

                    cod_aluno, cod_atividade, estado, classif_txt, tempo_txt = linha
                    estado = estado.lower()

                    # A classificação é o único campo que pode vir vazio
                    if not cod_aluno or not cod_atividade or not estado or not tempo_txt:
                        rejeitados += 1
                        avisos.append(f"[resultados.csv - linha {num_linha}] Campo obrigatório vazio.")
                        continue

                    if cod_aluno not in codigos_alunos:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Aluno inexistente '{cod_aluno}'."
                        )
                        continue

                    if cod_atividade not in codigos_atividades:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Atividade inexistente '{cod_atividade}'."
                        )
                        continue

                    # Tuplo (aluno, atividade) como chave única do par
                    par = (cod_aluno, cod_atividade)
                    if par in pares_vistos:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Resultado duplicado "
                            f"para ({cod_aluno}, {cod_atividade})."
                        )
                        continue

                    if estado not in self.ESTADOS_VALIDOS:
                        rejeitados += 1
                        avisos.append(f"[resultados.csv - linha {num_linha}] Estado inválido '{estado}'.")
                        continue

                    try:
                        tempo = float(tempo_txt)
                    except ValueError:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Tempo gasto inválido '{tempo_txt}'."
                        )
                        continue

                    if tempo < 0:
                        rejeitados += 1
                        avisos.append(
                            f"[resultados.csv - linha {num_linha}] Tempo gasto não pode ser "
                            f"negativo ({tempo})."
                        )
                        continue

                    # Classificação vazia -> None; preenchida -> só em atividades concluídas e entre 0 e 100
                    if classif_txt == "":
                        classificacao = None
                    else:
                        if estado != "concluida":
                            rejeitados += 1
                            avisos.append(
                                f"[resultados.csv - linha {num_linha}] Só atividades concluídas "
                                "podem ter classificação."
                            )
                            continue
                        try:
                            classificacao = float(classif_txt)
                        except ValueError:
                            rejeitados += 1
                            avisos.append(
                                f"[resultados.csv - linha {num_linha}] Classificação inválida '{classif_txt}'."
                            )
                            continue
                        if classificacao < 0 or classificacao > 100:
                            rejeitados += 1
                            avisos.append(
                                f"[resultados.csv - linha {num_linha}] Classificação fora de 0 a 100 "
                                f"({classificacao})."
                            )
                            continue

                    pares_vistos.add(par)
                    resultados.append(Resultado(cod_aluno, cod_atividade, estado, classificacao, tempo))
                    carregados += 1

        except FileNotFoundError:
            return None, 0, 0, [f"[resultados.csv] Ficheiro não encontrado: {caminho}"]
        except (OSError, UnicodeDecodeError) as erro:
            return None, 0, 0, [f"[resultados.csv] Erro ao ler o ficheiro: {erro}"]

        return resultados, carregados, rejeitados, avisos
