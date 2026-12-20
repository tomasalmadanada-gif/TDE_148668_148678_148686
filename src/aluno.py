class Aluno:
    """Representa um aluno registado na plataforma."""

    def __init__(self, codigo_aluno, nome, turma):
        # Atributos protegidos (convenção "_") para aplicar encapsulamento
        self._codigo_aluno = codigo_aluno
        self._nome = nome
        self._turma = turma

    # Getters (métodos de leitura)
    def get_codigo_aluno(self):
        return self._codigo_aluno

    def get_nome(self):
        return self._nome

    def get_turma(self):
        return self._turma

    # Setters (métodos de alteração) — não existe setter para o código
    # porque é o identificador único do aluno
    def set_nome(self, nome):
        self._nome = nome

    def set_turma(self, turma):
        self._turma = turma

    # Representação textual usada automaticamente pelo print(aluno)
    def __str__(self):
        return f"{self._codigo_aluno} | {self._nome} | {self._turma}"
