class Meta:
    """Representa uma meta de aprendizagem definida pelo utilizador."""

    def __init__(self, codigo_meta, nome, indicador, valor_objetivo, relacao):
        self._codigo_meta = codigo_meta
        self._nome = nome
        self._indicador = indicador
        self._valor_objetivo = valor_objetivo
        self._relacao = relacao

    def get_codigo_meta(self):
        return self._codigo_meta

    def get_nome(self):
        return self._nome

    def get_indicador(self):
        return self._indicador

    def get_valor_objetivo(self):
        return self._valor_objetivo

    def get_relacao(self):
        return self._relacao

    # Na edição (RF7) o código permanece sempre fixo, por isso não há set_codigo_meta
    def set_nome(self, nome):
        self._nome = nome

    def set_indicador(self, indicador):
        self._indicador = indicador

    def set_valor_objetivo(self, valor_objetivo):
        self._valor_objetivo = valor_objetivo

    def set_relacao(self, relacao):
        self._relacao = relacao

    def cumprida(self, valor):
        """Devolve True se o valor cumprir a relação definida na meta.
        Valores sem dados (None) são tratados antes pelo Gestor."""
        if self._relacao == ">":
            return valor > self._valor_objetivo
        elif self._relacao == "<":
            return valor < self._valor_objetivo
        elif self._relacao == "==":
            return valor == self._valor_objetivo
        elif self._relacao == ">=":
            return valor >= self._valor_objetivo
        elif self._relacao == "<=":
            return valor <= self._valor_objetivo
        return False

    def __str__(self):
        unidades = {
            "taxa_conclusao": "%",
            "classificacao_media": "(0 a 100)",
            "tempo_total": "min",
        }
        unidade = unidades.get(self._indicador, "")
        return (
            f"{self._codigo_meta} | {self._nome} | "
            f"{self._indicador} {self._relacao} {self._valor_objetivo:.2f} {unidade}".strip()
        )
