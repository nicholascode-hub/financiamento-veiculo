# 🚗 [translate:Simulador de Financiamento Veicular FIPE (Tabela Price)]

Este projeto é uma aplicação desktop desenvolvida em Python que integra dados de veículos da API oficial da Tabela FIPE ([translate:Fundação Instituto de Pesquisas Econômicas]) com um poderoso simulador de financiamento veicular baseado no sistema de amortização [translate:Tabela Price].

É uma ferramenta ideal para quem deseja consultar o preço médio de mercado de um veículo e simular as condições de um empréstimo ou financiamento, calculando o valor das parcelas e o custo total da operação.

## ✨ Funcionalidades

- Consulta à API FIPE: Permite a busca em tempo real por marcas, modelos e anos, recuperando o valor FIPE atualizado do veículo.
- Interface Gráfica Intuitiva: Desenvolvido com ttkbootstrap (uma extensão do Tkinter), oferecendo uma experiência moderna e amigável.
- Simulação Financeira ([translate:Tabela Price]): Calcula o valor da parcela mensal com base no valor de entrada, taxa de juros e prazo (em meses).
- Multithreading: As consultas à API FIPE são executadas em uma thread separada ([translate:threading]), garantindo que a interface gráfica não trave enquanto os dados estão sendo carregados.
- Detalhamento da Simulação: Exibe o valor total financiado, o custo efetivo total (juros + principal) e a taxa de juros aplicada.

## ⚙️ Tecnologias Utilizadas

O projeto foi construído inteiramente com Python e as seguintes bibliotecas:

- Python: Linguagem principal de desenvolvimento.
- ttkbootstrap: Framework para criação da interface gráfica (extensão do Tkinter).
- requests: Utilizado para realizar as chamadas HTTP à API FIPE.
- threading: Garante a responsividade da interface durante operações de rede.
- json: Para manipulação dos dados retornados pela API.

## 🚀 Instalação e Execução

Siga os passos abaixo para baixar e rodar o projeto em sua máquina local.

### Pré-requisitos

Certifique-se de ter o Python 3.x instalado.

### 1. Clonar o Repositório

git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
cd SEU-REPOSITORIO

text

### 2. Instalar Dependências

Instale as bibliotecas Python necessárias:

pip install ttkbootstrap requests


### 3. Executar a Aplicação

Inicie a aplicação com o comando:

python seu_arquivo_principal.py

text

*(Se necessário, substitua seu_arquivo_principal.py pelo nome exato do arquivo que contém o código principal da interface.)*

## 📝 Como Usar

### Consulta FIPE:

- Selecione o tipo de veículo (Carro, Moto ou Caminhão).
- Selecione a Marca, Modelo e Ano/Combustível nas caixas de seleção que se atualizarão dinamicamente.
- O valor FIPE será carregado no campo "Valor Total do Veículo".

### Simulação de Financiamento:

- Insira o valor de entrada (o valor FIPE é carregado automaticamente, mas pode ser alterado).
- Defina a Taxa de Juros Mensal (em porcentagem).
- Defina o Prazo de Financiamento (em meses, ex: 60 meses).

### Visualizar Resultados:

- Clique no botão de simulação.
- O programa calculará a prestação mensal e exibirá o resumo do financiamento (Valor Financiado, Total a Pagar e Valor da Parcela).

## 👤 Autor

Nicholas Souza [(https://www.linkedin.com/in/nicholas-souza-897984218)]
