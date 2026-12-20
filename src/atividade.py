class Atividade:
    """Representa uma atividade educativa (quiz, exercicio, video ou leitura)."""

    def __init__(self, codigo_atividade, titulo, tema, tipo, duracao_prevista_min):
        self._codigo_atividade = codigo_atividade
        self._titulo = titulo
        self._tema = tema
        self._tipo = tipo
        self._duracao_prevista_min = duracao_prevista_min

    def get_codigo_atividade(self):
        return self._codigo_atividade

    def get_titulo(self):
        return self._titulo

    def get_tema(self):
        return self._tema

    def get_tipo(self):
        return self._tipo

    def get_duracao_prevista_min(self):
        return self._duracao_prevista_min

    def set_titulo(self, titulo):
        self._titulo = titulo

    def set_tema(self, tema):
        self._tema = tema

    def set_tipo(self, tipo):
        self._tipo = tipo

    def set_duracao_prevista_min(self, duracao_prevista_min):
        self._duracao_prevista_min = duracao_prevista_min

    def __str__(self):
        return (
            f"{self._codigo_atividade} | {self._titulo} ({self._tipo}) "
            f"- Tema: {self._tema} | Duração prevista: {self._duracao_prevista_min:.2f} min"
        )
