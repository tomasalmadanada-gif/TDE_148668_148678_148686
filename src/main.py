from gestor import Gestor


class Main:
    """Controla o menu principal em consola e encaminha as opções para o Gestor."""

    def __init__(self):
        self._gestor = Gestor()

    def mostrar_menu(self):
        print("\nACOMPANHAMENTO DA APRENDIZAGEM DIGITAL")
        print()
        print("1  Carregar datasets")
        print("2  Listar alunos")
        print("3  Consultar indicadores de um aluno")
        print("4  Comparar indicadores entre dois alunos")
        print("5  Criar meta de aprendizagem")
        print("6  Listar metas")
        print("7  Editar meta")
        print("8  Apagar meta")
        print("9  Visualizar alunos que cumprem uma meta")
        print("0  Sair")

    def _exigir_datasets(self):
        """Impede consultas e comparações antes do carregamento dos ficheiros CSV."""
        if not self._gestor.dados_carregados():
            print("\nAinda não carregou os datasets. Escolha primeiro a opção 1 (Carregar datasets).")
            return False
        return True

    def _pausa(self):
        input("\nPrima Enter para voltar ao menu principal: ")

    def executar(self):
        while True:
            self.mostrar_menu()
            opcao = input("\nEscolha uma opção: ").strip()

            if opcao == "1":
                self._gestor.carregar_datasets()
                self._pausa()
            elif opcao == "2":
                if self._exigir_datasets():
                    self._gestor.listar_alunos()
                else:
                    self._pausa()
            elif opcao == "3":
                if self._exigir_datasets():
                    self._gestor.consultar_aluno()
                self._pausa()
            elif opcao == "4":
                if self._exigir_datasets():
                    self._gestor.comparar_alunos()
                self._pausa()
            elif opcao == "5":
                self._gestor.criar_meta()
                self._pausa()
            elif opcao == "6":
                self._gestor.listar_metas()
                self._pausa()
            elif opcao == "7":
                self._gestor.editar_meta()
                self._pausa()
            elif opcao == "8":
                self._gestor.apagar_meta()
                self._pausa()
            elif opcao == "9":
                if self._exigir_datasets():
                    self._gestor.visualizar_alunos_cumprem_meta()
                self._pausa()
            elif opcao == "0":
                print("\nPrograma encerrado.")
                break
            else:
                print("\nOpção inválida. Escolha um número entre 0 e 9.")


if __name__ == "__main__":
    app = Main()
    app.executar()
