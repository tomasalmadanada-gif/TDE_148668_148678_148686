class Resultado:
    """Representa a participação de um aluno numa atividade."""

    def __init__(self, codigo_aluno, codigo_atividade, estado, classificacao, tempo_gasto_min):
        self._codigo_aluno = codigo_aluno
        self._codigo_atividade = codigo_atividade
        self._estado = estado
        # Pode ser float (0 a 100) ou None quando não existe classificação
        self._classificacao = classificacao
        self._tempo_gasto_min = tempo_gasto_min

    def get_codigo_aluno(self):
        return self._codigo_aluno

    def get_codigo_atividade(self):
        return self._codigo_atividade

    def get_estado(self):
        return self._estado

    def get_classificacao(self):
        return self._classificacao

    def get_tempo_gasto_min(self):
        return self._tempo_gasto_min

    def set_estado(self, estado):
        self._estado = estado

    def set_classificacao(self, classificacao):
        self._classificacao = classificacao

    def set_tempo_gasto_min(self, tempo_gasto_min):
        self._tempo_gasto_min = tempo_gasto_min

    def __str__(self):
        # Distingue None (sem nota -> "-") de 0.0 (nota zero válida -> "0.00")
        nota_txt = f"{self._classificacao:.2f}" if self._classificacao is not None else "-"
        return (
            f"{self._codigo_aluno} | {self._codigo_atividade} | "
            f"{self._estado} | Nota: {nota_txt} | Tempo: {self._tempo_gasto_min:.2f} min"
        )
