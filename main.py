import requests
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import threading
import traceback

BASE_URL = "https://parallelum.com.br/fipe/api/v1"


# Janela pop-up para mostrar o resultado da simulação
class JanelaResultado(tk.Toplevel):
    def __init__(self, parent, resultado, valor_veiculo, salario, veiculo_info, entrada_percent):
        super().__init__(parent)
        self.title("💰 Resultado da Simulação")
        self.resizable(True, True)

        # Usamos um Frame principal para conter tudo
        # Adicionar anchor='center' aqui não centraliza o conteúdo dentro da janela, mas o pack inicial.
        # A centralização do conteúdo virá dos Frames internos.
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=BOTH, expand=YES)

        # Centralizando o título
        titulo = ttk.Label(
            main_frame,
            text="💰 RESULTADO DA SIMULAÇÃO",
            font=("Arial", 20, "bold"),
            bootstyle="success"
        )
        titulo.pack(pady=(0, 20), anchor='center') # <-- Centralização do Título

        # Configuração do Canvas e Scrollbar
        canvas = tk.Canvas(main_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        # O scrollable_frame deve ter uma largura fixa para que os subframes possam se expandir
        # dentro dele (usaremos fill=X nos subframes)
        scrollable_frame = ttk.Frame(canvas, width=640) 

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # O create_window com 'anchor="n"' e width=640 garante que o scrollable_frame seja centralizado 
        # horizontalmente dentro do canvas se o canvas for maior que 640.
        canvas_window = canvas.create_window(
            (0, 0), window=scrollable_frame, anchor="nw", width=640
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        # Ajuste dinâmico da largura da janela interna ao Canvas
        def resize_canvas_window(event):
            canvas.itemconfig(canvas_window, width=event.width)

        canvas.bind('<Configure>', resize_canvas_window)
        # --- Fim Configuração do Canvas ---

        anos = resultado['meses'] // 12
        meses_restantes = resultado['meses'] % 12
        percentual_salario = (resultado['parcela'] / salario) * 100 if salario else 0
        alerta = resultado.get('alerta', False)

        # Veículo Frame
        veiculo_frame = ttk.LabelFrame(
            scrollable_frame,
            text="🚗 Veículo Selecionado",
            padding=15,
            bootstyle="info"
        )
        # O fill=X é crucial para fazer o Frame ocupar toda a largura horizontal
        veiculo_frame.pack(fill=X, pady=10, padx=10) 

        # Os Labels dentro do veiculo_frame usam anchor=W, mas o Frame em si ocupa toda a largura,
        # portanto, o conteúdo fica "alinhado à esquerda" do Frame centralizado.

        ttk.Label(
            veiculo_frame,
            text=f"{veiculo_info.get('Marca', '')} {veiculo_info.get('Modelo', '')}",
            font=("Arial", 14, "bold"),
            bootstyle="info"
        ).pack(anchor=W)

        ttk.Label(
            veiculo_frame,
            text=f"Ano: {veiculo_info.get('AnoModelo', '')} | Combustível: {veiculo_info.get('Combustivel', '')}",
            font=("Arial", 10)
        ).pack(anchor=W)

        ttk.Label(
            veiculo_frame,
            text=f"Preço FIPE: R$ {valor_veiculo:,.2f}",
            font=("Arial", 12, "bold"),
            bootstyle="success"
        ).pack(anchor=W, pady=(5, 0))

        # Valores do Financiamento Frame
        valores_frame = ttk.LabelFrame(
            scrollable_frame,
            text="💵 Valores do Financiamento",
            padding=15,
            bootstyle="warning"
        )
        valores_frame.pack(fill=X, pady=10, padx=10)

        grid_frame = ttk.Frame(valores_frame)
        grid_frame.pack(fill=X)

        # Garante que a coluna 1 use todo o espaço restante, empurrando o conteúdo da coluna 2
        # (os valores) para a direita do frame.
        grid_frame.columnconfigure(0, weight=1) 
        grid_frame.columnconfigure(1, weight=1)


        ttk.Label(
            grid_frame,
            text=f"Entrada ({entrada_percent:.0f}%):",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky=W, pady=5) # Sticky W para alinhar à esquerda

        ttk.Label(
            grid_frame,
            text=f"R$ {resultado['valor_entrada']:,.2f}",
            font=("Arial", 11),
            bootstyle="success"
        ).grid(row=0, column=1, sticky=E, pady=5) # Sticky E para alinhar à direita

        ttk.Label(
            grid_frame,
            text="Valor Financiado:",
            font=("Arial", 11, "bold")
        ).grid(row=1, column=0, sticky=W, pady=5)

        ttk.Label(
            grid_frame,
            text=f"R$ {resultado['valor_financiado']:,.2f}",
            font=("Arial", 11),
            bootstyle="info"
        ).grid(row=1, column=1, sticky=E, pady=5)

        # Plano de Pagamento Frame
        pagamento_frame = ttk.LabelFrame(
            scrollable_frame,
            text="📅 Plano de Pagamento",
            padding=15,
            bootstyle="primary"
        )
        pagamento_frame.pack(fill=X, pady=10, padx=10)

        prazo_texto = f"{anos} ano(s)" if meses_restantes == 0 else f"{anos} ano(s) e {meses_restantes} mês(es)"

        grid_pag = ttk.Frame(pagamento_frame)
        grid_pag.pack(fill=X)

        # Configuração para empurrar o valor do prazo para a direita
        grid_pag.columnconfigure(0, weight=1) 
        grid_pag.columnconfigure(1, weight=1)

        ttk.Label(
            grid_pag,
            text="Prazo:",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky=W, pady=5)

        ttk.Label(
            grid_pag,
            text=f"{prazo_texto} ({resultado['meses']} parcelas)",
            font=("Arial", 11)
        ).grid(row=0, column=1, sticky=E, pady=5)

        parcela_frame = ttk.Frame(pagamento_frame)
        # O pack() sem fill=X centraliza o Frame dentro do pai
        parcela_frame.pack(pady=15, anchor='center') 

        ttk.Label(
            parcela_frame,
            text="💳 PARCELA MENSAL",
            font=("Arial", 12, "bold"),
            bootstyle="danger"
        ).pack(anchor='center')

        ttk.Label(
            parcela_frame,
            text=f"R$ {resultado['parcela']:,.2f}",
            font=("Arial", 24, "bold"),
            bootstyle="danger"
        ).pack(anchor='center')

        comprometimento_color = "success" if percentual_salario <= 30 else "danger"

        comp_frame = ttk.Frame(pagamento_frame)
        comp_frame.pack(fill=X)

        comp_frame.columnconfigure(0, weight=1) # Ajuste de centralização
        comp_frame.columnconfigure(1, weight=1)

        ttk.Label(
            comp_frame,
            text="Comprometimento da renda:",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky=W, pady=5)

        ttk.Label(
            comp_frame,
            text=f"{percentual_salario:.1f}% do salário",
            font=("Arial", 11),
            bootstyle=comprometimento_color
        ).grid(row=0, column=1, sticky=E, pady=5)


        # Totais Frame
        totais_frame = ttk.LabelFrame(
            scrollable_frame,
            text="💰 Totais",
            padding=15,
            bootstyle="secondary"
        )
        totais_frame.pack(fill=X, pady=10, padx=10)

        grid_tot = ttk.Frame(totais_frame)
        grid_tot.pack(fill=X)

        # Configuração para empurrar o valor total para a direita
        grid_tot.columnconfigure(0, weight=1)
        grid_tot.columnconfigure(1, weight=1)

        ttk.Label(
            grid_tot,
            text="Total a Pagar:",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky=W, pady=5)

        ttk.Label(
            grid_tot,
            text=f"R$ {resultado['valor_total']:,.2f}",
            font=("Arial", 11),
            bootstyle="warning"
        ).grid(row=0, column=1, sticky=E, pady=5)

        ttk.Label(
            grid_tot,
            text="Juros Total:",
            font=("Arial", 11, "bold")
        ).grid(row=1, column=0, sticky=W, pady=5)

        ttk.Label(
            grid_tot,
            text=f"R$ {resultado['juros_total']:,.2f}",
            font=("Arial", 11),
            bootstyle="danger"
        ).grid(row=1, column=1, sticky=E, pady=5)


        # Alerta/Sucesso Frame
        if alerta:
            alerta_frame = ttk.Frame(scrollable_frame)
            alerta_frame.pack(fill=X, pady=10, padx=10)

            # Usando anchor=W/LEFT para alinhamento à esquerda, mas o frame pai (alerta_frame)
            # ocupa toda a largura (fill=X)
            ttk.Label(
                alerta_frame,
                text="⚠️  ATENÇÃO",
                font=("Arial", 12, "bold"),
                bootstyle="danger"
            ).pack(anchor=W)

            ttk.Label(
                alerta_frame,
                text="A parcela está acima do recomendado (30% do salário)!\nConsidere aumentar a entrada ou escolher um prazo maior.",
                font=("Arial", 10),
                bootstyle="danger",
                wraplength=600,
                justify=LEFT
            ).pack(anchor=W, pady=(5, 0))
        else:
            sucesso_frame = ttk.Frame(scrollable_frame)
            sucesso_frame.pack(fill=X, pady=10, padx=10)

            ttk.Label(
                sucesso_frame,
                text="✅ Parcela dentro do recomendado!",
                font=("Arial", 11, "bold"),
                bootstyle="success"
            ).pack(anchor=W)

        # Dicas Importantes Frame
        dicas_frame = ttk.LabelFrame(
            scrollable_frame,
            text="💡 Dicas Importantes",
            padding=15,
            bootstyle="info"
        )
        dicas_frame.pack(fill=X, pady=10, padx=10)

        dicas_text = f"""• Parcela máxima recomendada: R$ {resultado['parcela_maxima_recomendada']:,.2f}
• Quanto maior a entrada, menor o valor dos juros
• Financiamento médio no Brasil: 24 a 60 meses
• Compare taxas em diferentes bancos antes de decidir
• Considere custos adicionais: seguro, IPVA, manutenção"""

        ttk.Label(
            dicas_frame,
            text=dicas_text,
            font=("Arial", 10),
            justify=LEFT
        ).pack(anchor=W)

        # Empacotamento final do Canvas e Scrollbar
        canvas.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Botão Fechar Frame (centralizado)
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X, pady=(20, 0))

        ttk.Button(
            btn_frame,
            text="✅ Fechar",
            command=self.destroy,
            bootstyle="success",
            width=20
        ).pack(anchor='center') # <-- Centralização do Botão

        # Centralização dinâmica da janela (mantida)
        self.update_idletasks()
        largura = self.winfo_width()
        altura = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        self.focus_set()
        self.grab_set()


# Funções para consulta API FIPE
def buscar_marcas(tipo_veiculo):
    try:
        response = requests.get(f"{BASE_URL}/{tipo_veiculo}/marcas")
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        print(f"Erro ao buscar marcas: {e}")
        return []


def buscar_modelos(tipo_veiculo, codigo_marca):
    try:
        response = requests.get(f"{BASE_URL}/{tipo_veiculo}/marcas/{codigo_marca}/modelos")
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and 'modelos' in data:
                return data['modelos']
            return data
        return []
    except Exception as e:
        print(f"Erro ao buscar modelos: {e}")
        return []


def buscar_anos(tipo_veiculo, codigo_marca, codigo_modelo):
    try:
        response = requests.get(
            f"{BASE_URL}/{tipo_veiculo}/marcas/{codigo_marca}/modelos/{codigo_modelo}/anos"
        )
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        print(f"Erro ao buscar anos: {e}")
        return []


def buscar_preco(tipo_veiculo, codigo_marca, codigo_modelo, codigo_ano):
    try:
        response = requests.get(
            f"{BASE_URL}/{tipo_veiculo}/marcas/{codigo_marca}/modelos/{codigo_modelo}/anos/{codigo_ano}"
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Erro ao buscar preço: {e}")
        return None


# Função para calcular financiamento (sem alterações na lógica)
def calcular_financiamento(valor_veiculo, salario, entrada_percentual=20, taxa_juros_anual=12):
    try:
        valor_entrada = valor_veiculo * (entrada_percentual / 100)
        valor_financiado = valor_veiculo - valor_entrada

        if valor_financiado <= 0:
            return {
                'meses': 0,
                'parcela': 0,
                'valor_total': valor_veiculo,
                'juros_total': 0,
                'valor_entrada': valor_entrada,
                'valor_financiado': 0,
                'parcela_maxima_recomendada': salario * 0.30
            }

        taxa_mensal = taxa_juros_anual / 12 / 100
        parcela_maxima = salario * 0.30
        meses_minimos = 12
        meses_maximos = 60
        melhor_opcao = None

        if taxa_mensal > 0:
            for meses in range(meses_minimos, meses_maximos + 1):
                parcela = valor_financiado * (taxa_mensal * (1 + taxa_mensal)**meses) / ((1 + taxa_mensal)**meses - 1)

                if parcela <= parcela_maxima:
                    melhor_opcao = {
                        'meses': meses,
                        'parcela': parcela,
                        'valor_total': parcela * meses + valor_entrada,
                        'juros_total': (parcela * meses) - valor_financiado
                    }
                    break

            if not melhor_opcao:
                meses_necessarios = meses_maximos
                parcela = valor_financiado * (taxa_mensal * (1 + taxa_mensal)**meses_necessarios) / ((1 + taxa_mensal)**meses_necessarios - 1)
                melhor_opcao = {
                    'meses': meses_necessarios,
                    'parcela': parcela,
                    'valor_total': parcela * meses_necessarios + valor_entrada,
                    'juros_total': (parcela * meses_necessarios) - valor_financiado,
                    'alerta': True
                }
        else:
            if parcela_maxima > 0:
                meses = max(meses_minimos, int(valor_financiado / parcela_maxima) + 1)
                meses = min(meses, meses_maximos)
            else:
                meses = meses_maximos

            parcela_calc = valor_financiado / meses
            melhor_opcao = {
                'meses': meses,
                'parcela': parcela_calc,
                'valor_total': valor_veiculo,
                'juros_total': 0
            }

        melhor_opcao['valor_entrada'] = valor_entrada
        melhor_opcao['valor_financiado'] = valor_financiado
        melhor_opcao['parcela_maxima_recomendada'] = parcela_maxima

        return melhor_opcao

    except Exception as e:
        print(f"Erro no cálculo: {e}")
        traceback.print_exc()
        return None


# Classe principal da aplicação (sem alterações na interface principal)
class SimuladorFinanciamento:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Simulador de Financiamento de Veículos")
        self.root.geometry("1000x750")

        self.tipo_veiculo = "carros"
        self.marcas = []
        self.modelos = []
        self.anos = []
        self.veiculo_selecionado = None

        self.criar_interface()

    def criar_interface(self):
        main_frame = ttk.Frame(self.root, padding=15)
        main_frame.pack(fill=BOTH, expand=YES)

        titulo = ttk.Label(
            main_frame,
            text="🚗 Simulador de Financiamento de Veículos",
            font=("Arial", 26, "bold"),
            bootstyle="primary"
        )
        titulo.pack(pady=(0, 20))

        # Seleção do tipo de veículo
        selecao_frame = ttk.LabelFrame(
            main_frame,
            text="🔍 Buscar Veículo",
            padding=20,
            bootstyle="info"
        )
        selecao_frame.pack(fill=X, pady=10)

        tipo_frame = ttk.Frame(selecao_frame)
        tipo_frame.pack(fill=X, pady=5)

        ttk.Label(tipo_frame, text="Tipo:", font=("Arial", 11, "bold")).pack(side=LEFT, padx=5)

        self.radio_var = tk.StringVar(value="carros")

        ttk.Radiobutton(
            tipo_frame,
            text="🚗 Carros",
            variable=self.radio_var,
            value="carros",
            command=self.mudar_tipo_veiculo,
            bootstyle="primary"
        ).pack(side=LEFT, padx=10)

        ttk.Radiobutton(
            tipo_frame,
            text="🏍️ Motos",
            variable=self.radio_var,
            value="motos",
            command=self.mudar_tipo_veiculo,
            bootstyle="danger"
        ).pack(side=LEFT, padx=10)

        ttk.Radiobutton(
            tipo_frame,
            text="🚚 Caminhões",
            variable=self.radio_var,
            value="caminhoes",
            command=self.mudar_tipo_veiculo,
            bootstyle="warning"
        ).pack(side=LEFT, padx=10)

        # Comboboxes Marca, Modelo, Ano
        marca_frame = ttk.Frame(selecao_frame)
        marca_frame.pack(fill=X, pady=10)

        ttk.Label(marca_frame, text="Marca:", font=("Arial", 11)).pack(side=LEFT, padx=5)

        self.combo_marca = ttk.Combobox(marca_frame, state="readonly", width=30)
        self.combo_marca.pack(side=LEFT, padx=5)
        self.combo_marca.bind('<<ComboboxSelected>>', self.ao_selecionar_marca)

        modelo_frame = ttk.Frame(selecao_frame)
        modelo_frame.pack(fill=X, pady=10)

        ttk.Label(modelo_frame, text="Modelo:", font=("Arial", 11)).pack(side=LEFT, padx=5)

        self.combo_modelo = ttk.Combobox(modelo_frame, state="readonly", width=40)
        self.combo_modelo.pack(side=LEFT, padx=5)
        self.combo_modelo.bind('<<ComboboxSelected>>', self.ao_selecionar_modelo)

        ano_frame = ttk.Frame(selecao_frame)
        ano_frame.pack(fill=X, pady=10)

        ttk.Label(ano_frame, text="Ano:", font=("Arial", 11)).pack(side=LEFT, padx=5)

        self.combo_ano = ttk.Combobox(ano_frame, state="readonly", width=20)
        self.combo_ano.pack(side=LEFT, padx=5)

        self.btn_buscar = ttk.Button(
            ano_frame,
            text="💰 Buscar Preço",
            command=self.buscar_preco_veiculo,
            bootstyle="success",
            width=20
        )
        self.btn_buscar.pack(side=LEFT, padx=20)

        self.lbl_status = ttk.Label(
            selecao_frame,
            text="Selecione o tipo de veículo para começar",
            font=("Arial", 10),
            bootstyle="secondary"
        )
        self.lbl_status.pack(pady=10)

        # Informações do veículo
        self.info_frame = ttk.LabelFrame(
            main_frame,
            text="📋 Informações do Veículo",
            padding=20,
            bootstyle="success"
        )
        self.info_frame.pack(fill=X, pady=10)

        self.text_info = tk.Text(
            self.info_frame,
            height=6,
            font=("Courier New", 10),
            wrap=tk.WORD,
            state='disabled',
            bg="#2b3e50",
            fg="#ecf0f1"
        )
        self.text_info.pack(fill=X)

        # Dados financeiros
        self.financeiro_frame = ttk.LabelFrame(
            main_frame,
            text="💵 Seus Dados Financeiros",
            padding=20,
            bootstyle="warning"
        )
        self.financeiro_frame.pack(fill=X, pady=10)

        salario_frame = ttk.Frame(self.financeiro_frame)
        salario_frame.pack(fill=X, pady=5)

        ttk.Label(salario_frame, text="Seu Salário Mensal (R$):", font=("Arial", 11, "bold")).pack(side=LEFT, padx=5)

        self.entry_salario = ttk.Entry(salario_frame, width=20, font=("Arial", 11))
        self.entry_salario.pack(side=LEFT, padx=5)
        self.entry_salario.insert(0, "3000.00")

        entrada_frame = ttk.Frame(self.financeiro_frame)
        entrada_frame.pack(fill=X, pady=5)

        ttk.Label(entrada_frame, text="Entrada (%):", font=("Arial", 11, "bold")).pack(side=LEFT, padx=5)

        self.entry_entrada = ttk.Entry(entrada_frame, width=10, font=("Arial", 11))
        self.entry_entrada.pack(side=LEFT, padx=5)
        self.entry_entrada.insert(0, "20")

        ttk.Label(entrada_frame, text="Taxa de Juros Anual (%):", font=("Arial", 11, "bold")).pack(side=LEFT, padx=20)

        self.entry_juros = ttk.Entry(entrada_frame, width=10, font=("Arial", 11))
        self.entry_juros.pack(side=LEFT, padx=5)
        self.entry_juros.insert(0, "12")

        self.btn_calcular = ttk.Button(
            self.financeiro_frame,
            text="🧮 CALCULAR FINANCIAMENTO",
            command=self.calcular_wrapper,
            bootstyle="danger",
            width=40
        )
        self.btn_calcular.pack(pady=15)

        # Resultado da simulação (texto inicial)
        self.resultado_frame = ttk.LabelFrame(
            main_frame,
            text="📊 Resultado da Simulação",
            padding=20,
            bootstyle="primary"
        )
        self.resultado_frame.pack(fill=BOTH, expand=YES, pady=10)

        self.lbl_resultado = ttk.Label(
            self.resultado_frame,
            text="Clique em 'CALCULAR FINANCIAMENTO' para ver o resultado em uma janela pop-up detalhada.",
            font=("Arial", 12),
            bootstyle="secondary",
            wraplength=900
        )
        self.lbl_resultado.pack(expand=YES)

        self.carregar_marcas()

    def mudar_tipo_veiculo(self):
        self.tipo_veiculo = self.radio_var.get()
        self.carregar_marcas()

    def carregar_marcas(self):
        self.lbl_status.config(text="⏳ Carregando marcas...")

        def carregar():
            self.marcas = buscar_marcas(self.tipo_veiculo)
            self.root.after(0, self.atualizar_combo_marcas)

        threading.Thread(target=carregar, daemon=True).start()

    def atualizar_combo_marcas(self):
        if self.marcas:
            nomes = [m['nome'] for m in self.marcas]
            self.combo_marca['values'] = nomes
            self.combo_marca.set('')
            try:
                self.combo_modelo.set('')
                self.combo_ano.set('')
            except Exception:
                pass
            self.combo_modelo['values'] = []
            self.combo_ano['values'] = []
            self.lbl_status.config(text=f"✅ {len(self.marcas)} marcas carregadas! Selecione uma marca.")
        else:
            self.lbl_status.config(text="❌ Erro ao carregar marcas")

    def ao_selecionar_marca(self, event):
        indice = self.combo_marca.current()
        if indice >= 0:
            codigo_marca = self.marcas[indice]['codigo']
            self.lbl_status.config(text="⏳ Carregando modelos...")

            def carregar():
                self.modelos = buscar_modelos(self.tipo_veiculo, codigo_marca)
                self.root.after(0, self.atualizar_combo_modelos)

            threading.Thread(target=carregar, daemon=True).start()

    def atualizar_combo_modelos(self):
        if self.modelos:
            nomes = [m['nome'] for m in self.modelos]
            self.combo_modelo['values'] = nomes
            self.combo_modelo.set('')
            try:
                self.combo_ano.set('')
            except Exception:
                pass
            self.combo_ano['values'] = []
            self.lbl_status.config(text=f"✅ {len(self.modelos)} modelos encontrados! Selecione um modelo.")
        else:
            self.lbl_status.config(text="❌ Erro ao carregar modelos")

    def ao_selecionar_modelo(self, event):
        indice_marca = self.combo_marca.current()
        indice_modelo = self.combo_modelo.current()

        if indice_marca >= 0 and indice_modelo >= 0:
            codigo_marca = self.marcas[indice_marca]['codigo']
            codigo_modelo = self.modelos[indice_modelo]['codigo']
            self.lbl_status.config(text="⏳ Carregando anos disponíveis...")

            def carregar():
                self.anos = buscar_anos(self.tipo_veiculo, codigo_marca, codigo_modelo)
                self.root.after(0, self.atualizar_combo_anos)

            threading.Thread(target=carregar, daemon=True).start()

    def atualizar_combo_anos(self):
        if self.anos:
            nomes = [a['nome'] for a in self.anos]
            self.combo_ano['values'] = nomes
            self.combo_ano.set(nomes[0] if nomes else '')
            self.lbl_status.config(text=f"✅ {len(self.anos)} anos disponíveis! Clique em 'Buscar Preço'.")
        else:
            self.lbl_status.config(text="❌ Erro ao carregar anos")

    def buscar_preco_veiculo(self):
        indice_marca = self.combo_marca.current()
        indice_modelo = self.combo_modelo.current()
        indice_ano = self.combo_ano.current()

        if indice_marca < 0 or indice_modelo < 0 or indice_ano < 0:
            messagebox.showwarning("Aviso", "Selecione marca, modelo e ano!")
            return

        codigo_marca = self.marcas[indice_marca]['codigo']
        codigo_modelo = self.modelos[indice_modelo]['codigo']
        codigo_ano = self.anos[indice_ano]['codigo']

        self.lbl_status.config(text="⏳ Buscando preço FIPE...")
        self.btn_buscar.config(state="disabled")

        def buscar():
            veiculo = buscar_preco(self.tipo_veiculo, codigo_marca, codigo_modelo, codigo_ano)
            self.root.after(0, lambda: self.exibir_veiculo(veiculo))

        threading.Thread(target=buscar, daemon=True).start()

    def exibir_veiculo(self, veiculo):
        self.btn_buscar.config(state="normal")

        if not veiculo:
            self.lbl_status.config(text="❌ Erro ao buscar preço")
            messagebox.showerror("Erro", "Não foi possível obter o preço do veículo")
            return

        self.veiculo_selecionado = veiculo

        self.text_info.config(state='normal')
        self.text_info.delete(1.0, tk.END)

        info = f"""
╔══════════════════════════════════════════════════════════════════╗
 🚗 {veiculo.get('Marca', '')} {veiculo.get('Modelo', '')}
╚══════════════════════════════════════════════════════════════════╝

📅 Ano Modelo: {veiculo.get('AnoModelo', '')}
⛽ Combustível: {veiculo.get('Combustivel', '')}
🏷️  Código FIPE: {veiculo.get('CodigoFipe', '')}
💰 Preço Médio: {veiculo.get('Valor', '')}
📆 Referência: {veiculo.get('MesReferencia', '')}
        """
        self.text_info.insert(1.0, info)
        self.text_info.config(state='disabled')

        self.lbl_status.config(text="✅ Veículo encontrado! Agora insira seu salário e calcule.")

    def calcular_wrapper(self):
        try:
            self.calcular()
        except Exception as e:
            print(f"Erro no calcular_wrapper: {e}")
            traceback.print_exc()
            messagebox.showerror("Erro Fatal", f"Erro crítico:\n{str(e)}")

    def calcular(self):
        if not self.veiculo_selecionado:
            messagebox.showwarning("Aviso", "Busque um veículo primeiro!")
            return

        try:
            # Ajusta a entrada dos valores financeiros para float
            def formatar_valor(s):
                s = s.strip()
                # Remove pontos de milhar e substitui vírgula decimal por ponto
                if ',' in s and '.' in s:
                    s = s.replace('.', '').replace(',', '.')
                elif ',' in s:
                    s = s.replace(',', '.')
                return s

            salario_str = formatar_valor(self.entry_salario.get())
            entrada_str = formatar_valor(self.entry_entrada.get())
            juros_str = formatar_valor(self.entry_juros.get())

            salario = float(salario_str)
            entrada = float(entrada_str)
            juros = float(juros_str)

            valor_veiculo_str = self.veiculo_selecionado.get('Valor', '')
            valor_veiculo_str = valor_veiculo_str.replace('R$', '').replace('.', '').replace(',', '.')

            valor_veiculo = float(valor_veiculo_str)

            resultado = calcular_financiamento(valor_veiculo, salario, entrada, juros)

            if not resultado:
                messagebox.showerror("Erro", "Não foi possível calcular o financiamento. Verifique os valores.")
                return

            JanelaResultado(
                self.root,
                resultado,
                valor_veiculo,
                salario,
                self.veiculo_selecionado,
                entrada
            )

            self.lbl_resultado.config(
                text=f"✅ Simulação concluída! Parcela de R$ {resultado['parcela']:,.2f} em {resultado['meses']} meses.",
                bootstyle="success"
            )

        except ValueError as e:
            print(f"Erro de conversão: {e}")
            traceback.print_exc()
            messagebox.showerror("Erro", f"Digite valores numéricos válidos!\n\nDetalhes: {str(e)}")
        except Exception as e:
            print(f"Erro ao calcular financiamento: {e}")
            traceback.print_exc()
            messagebox.showerror("Erro", f"Erro ao calcular financiamento:\n{str(e)}")


if __name__ == "__main__":
    root = ttk.Window(themename="darkly")
    app = SimuladorFinanciamento(root)
    root.mainloop()